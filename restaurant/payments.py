from datetime import timedelta
import stripe
from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import transaction
from django.urls import reverse
from django.utils import timezone
from .models import Order
from .operations import cancel_order


def enabled():
    return bool(settings.STRIPE_KEY and settings.STRIPE_WEBHOOK_SECRET and settings.PUBLIC_ORIGIN.startswith("https://"))


@transaction.atomic
def checkout(order_id):
    order = Order.objects.select_for_update().get(pk=order_id)
    if not enabled() or order.method != Order.Method.ONLINE or order.status != Order.Status.NEW or order.paid_at:
        raise ValidationError("Online checkout is unavailable for this order.")
    if order.checkout_id:
        session = stripe.checkout.Session.retrieve(order.checkout_id, api_key=settings.STRIPE_KEY)
        if session.status != "open" or not session.url:
            raise ValidationError("This checkout has closed. Refresh your order status.")
        return session.url
    if timezone.now() >= order.created + timedelta(minutes=29):
        raise ValidationError("The time to open a new checkout for this order has passed.")
    return_url = settings.PUBLIC_ORIGIN + reverse("order", args=[order.code])
    session = stripe.checkout.Session.create(
        api_key=settings.STRIPE_KEY, idempotency_key=str(order.code),
        mode="payment", payment_method_types=["card"], success_url=return_url, cancel_url=return_url,
        client_reference_id=str(order.code), expires_at=int(order.created.timestamp()) + 3600,
        line_items=[{"price_data": {"currency": order.currency, "unit_amount": int(line.price * 100),
                                    "product_data": {"name": line.dish_name}}, "quantity": line.quantity}
                    for line in order.lines.all()],
    )
    order.checkout_id = session.id
    order.save(update_fields=["checkout_id"])
    return session.url


@transaction.atomic
def apply_event(event):
    if event.type not in {"checkout.session.completed", "checkout.session.expired"}:
        return
    session = event.data.object
    if not session.client_reference_id:
        return
    order = Order.objects.select_for_update().filter(code=session.client_reference_id, method=Order.Method.ONLINE).first()
    if not order or order.checkout_id not in {None, session.id} or order.status == Order.Status.CANCELED or order.paid_at:
        return
    if event.type == "checkout.session.expired":
        cancel_order(order)
    elif session.payment_status == "paid" and session.currency == order.currency and session.amount_total == int(order.total * 100):
        order.checkout_id = session.id
        order.paid_at = timezone.now()
        order.save(update_fields=["checkout_id", "paid_at"])

