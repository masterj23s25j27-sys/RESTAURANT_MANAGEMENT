from collections import defaultdict
from datetime import timedelta
from decimal import Decimal
from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone
from .models import Booking, Dish, Ingredient, Order, OrderLine, StockMovement, Table


def move_stock(ingredient, delta, reason, *, order=None, staff=None):
    ingredient.stock += delta
    if ingredient.stock < 0:
        raise ValidationError(f"Insufficient stock for {ingredient.name}.")
    ingredient.save(update_fields=["stock"])
    StockMovement.objects.create(ingredient=ingredient, delta=delta, reason=reason, order=order, staff=staff)


@transaction.atomic
def adjust_stock(ingredient_id, delta, reason, staff):
    move_stock(Ingredient.objects.select_for_update().get(pk=ingredient_id), delta, reason, staff=staff)


@transaction.atomic
def place_order(table, quantities, details, method, submission):
    # Lock menu rows consistently before checking for a repeated submission.
    items = list(Dish.objects.select_for_update().filter(pk__in=quantities, active=True).order_by("pk").prefetch_related("recipe"))
    previous = Order.objects.filter(submission=submission).first()
    if previous:
        return previous
    if not items or len(items) != len(quantities):
        raise ValidationError("One or more dishes are unavailable. Review your order.")
    needed = defaultdict(Decimal)
    total = Decimal(0)
    lines = []
    for dish in items:
        count = quantities[dish.pk]
        total += count * dish.price
        lines.append(OrderLine(dish_name=dish.name, quantity=count, price=dish.price))
        for recipe in dish.recipe.all():
            needed[recipe.ingredient_id] += recipe.quantity * count
    order = Order.objects.create(table=table, method=method, submission=submission, total=total,
                                 currency=settings.CURRENCY, **details)
    for ingredient in Ingredient.objects.select_for_update().filter(pk__in=needed).order_by("pk"):
        move_stock(ingredient, -needed[ingredient.pk], "Order allocation", order=order)
    for line in lines:
        line.order = order
    OrderLine.objects.bulk_create(lines)
    return order


def cancel_order(order):
    if order.status != Order.Status.NEW or order.paid_at:
        raise ValidationError("Only unpaid orders that are still received can be canceled.")
    allocations = {movement.ingredient_id: movement.delta for movement in
                   order.stockmovement_set.filter(reason="Order allocation")}
    for ingredient in Ingredient.objects.select_for_update().filter(pk__in=allocations).order_by("pk"):
        move_stock(ingredient, -allocations[ingredient.pk], "Order cancellation", order=order)
    order.status = Order.Status.CANCELED
    order.save(update_fields=["status"])


@transaction.atomic
def update_order(order_id, action, expected_status=None):
    order = Order.objects.select_for_update().get(pk=order_id)
    if action == "cancel" and order.method == Order.Method.COUNTER:
        cancel_order(order)
        return
    if action == "paid" and order.method == Order.Method.COUNTER and not order.paid_at and order.status != Order.Status.CANCELED:
        order.paid_at = timezone.now()
        order.save(update_fields=["paid_at"])
        return
    next_states = {Order.Status.NEW: Order.Status.COOKING, Order.Status.COOKING: Order.Status.READY,
                   Order.Status.READY: Order.Status.SERVED}
    if (action == "advance" and order.status == expected_status and order.status in next_states
            and (order.paid_at or order.method == Order.Method.COUNTER)):
        order.status = next_states[order.status]
        order.save(update_fields=["status"])
        return
    raise ValidationError("That action is unavailable for this order.")


@transaction.atomic
def update_booking(booking_id, action, table_id):
    booking = Booking.objects.select_for_update().get(pk=booking_id)
    if action == "confirm" and booking.status == Booking.Status.PENDING:
        table = Table.objects.select_for_update().filter(pk=table_id, active=True, seats__gte=booking.guests).first()
        if not table or booking.starts <= timezone.now():
            raise ValidationError("Choose an active table with enough seats for a future booking.")
        window = timedelta(minutes=90)
        if Booking.objects.filter(table=table, status=Booking.Status.CONFIRMED,
                                  starts__gt=booking.starts - window, starts__lt=booking.starts + window).exists():
            raise ValidationError("This table already has a booking in that 90-minute window.")
        booking.table = table
        booking.status = Booking.Status.CONFIRMED
    elif action == "complete" and booking.status == Booking.Status.CONFIRMED:
        booking.status = Booking.Status.COMPLETED
    elif action == "cancel" and booking.status in {Booking.Status.PENDING, Booking.Status.CONFIRMED}:
        booking.status = Booking.Status.CANCELED
    else:
        raise ValidationError("That action is unavailable for this booking.")
    booking.save(update_fields=["status", "table"])

