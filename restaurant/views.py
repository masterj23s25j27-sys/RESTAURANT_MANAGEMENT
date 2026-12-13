import uuid
from datetime import timedelta
from decimal import Decimal
from django.conf import settings
from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.core.exceptions import ValidationError
from django.db.models import F, Sum, Q
from django.db.models.functions import TruncDate
from django.http import HttpResponse, HttpResponseBadRequest, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
import qrcode
from qrcode.image.svg import SvgPathImage
import stripe
from . import payments
from .forms import BookingForm, OrderDetails, StockForm
from .gameplay import GAMES
from .models import Booking, Dish, Ingredient, Order, ServiceRequest, StockMovement, Table
from .operations import adjust_stock, place_order, update_booking, update_order


KERALA_PHOTOS = {
    "Appam and Vegetable Stew": "appam",
    "Malabar Chicken Biryani": "biryani",
    "Karimeen Pollichathu": "karimeen",
    "Pazham Pori": "pazham-pori",
    "Kerala Sulaimani": "sulaimani",
    "Puttu and Kadala Curry": "puttu",
    "Kerala Sadya": "sadya",
    "Kerala Parotta and Beef Fry": "parotta",
    "Unniyappam": "unniyappam",
}


def brand(request):
    return {"restaurant_name": settings.RESTAURANT_NAME, "social_links": settings.SOCIAL_LINKS,
            "currency": settings.CURRENCY.upper()}


def menu(request, code=None):
    table = get_object_or_404(Table, code=code, active=True) if code else None
    dishes = list(Dish.objects.filter(active=True).select_related("category").order_by("category__name", "name"))
    form = OrderDetails(request.POST or None)
    scope = str(code or "pickup")
    submissions = request.session.get("submissions", {})
    submission = submissions.get(scope) or str(uuid.uuid4())
    quantities = {}
    if request.method == "POST":
        submitted = request.POST.get("submission")
        previous = Order.objects.filter(submission=submitted).first() if submitted in (submission, *request.session.get("used_submissions", [])) else None
        if previous and previous.table_id == (table.pk if table else None):
            return redirect("order", code=previous.code)
        try:
            if submitted != submission:
                raise ValidationError("Refresh the menu and submit again.")
            for dish in dishes:
                quantity = int(request.POST.get(f"dish_{dish.pk}") or 0)
                if not 0 <= quantity <= 20:
                    raise ValidationError("Choose up to 20 portions of each dish.")
                if quantity:
                    quantities[dish.pk] = quantity
            if not form.is_valid():
                raise ValidationError("Review your contact details.")
            if not table and not (form.cleaned_data["name"] and form.cleaned_data["phone"]):
                raise ValidationError("Enter a name and phone number for pickup.")
            method = request.POST.get("method")
            if method not in Order.Method.values or (method == Order.Method.ONLINE and not payments.enabled()):
                raise ValidationError("Choose an available payment method.")
            order = place_order(table, quantities, form.cleaned_data, method, submission)
        except (ValidationError, ValueError) as error:
            messages.error(request, error.messages[0] if isinstance(error, ValidationError) else "Enter a whole-number quantity.")
        else:
            submissions.pop(scope, None)
            request.session["submissions"] = submissions
            request.session["used_submissions"] = (request.session.get("used_submissions", []) + [submission])[-30:]
            if order.method == Order.Method.ONLINE:
                return start_checkout(request, order)
            return redirect("order", code=order.code)
    submissions[scope] = submission
    request.session["submissions"] = dict(list(submissions.items())[-20:])
    for dish in dishes:
        dish.selected = quantities.get(dish.pk, 0)
        dish.photo = KERALA_PHOTOS.get(dish.name) if dish.region == "Kerala" else None
    return render(request, "restaurant/menu.html", {"table": table, "dishes": dishes, "form": form,
                  "submission": submission, "payment_enabled": payments.enabled(),
                  "regions": sorted({dish.region for dish in dishes if dish.region}),
                  "categories": sorted({dish.category.name for dish in dishes}),
                  "diet_choices": Dish.Diet.choices})


def start_checkout(request, order):
    try:
        return redirect(payments.checkout(order.pk))
    except (stripe.StripeError, ValidationError):
        messages.error(request, "Checkout could not open. Try again from your order page.")
        return redirect("order", code=order.code)


@require_POST
def pay(request, code):
    return start_checkout(request, get_object_or_404(Order, code=code))


@csrf_exempt
@require_POST
def webhook(request):
    if not settings.STRIPE_WEBHOOK_SECRET:
        return HttpResponse(status=404)
    try:
        event = stripe.Webhook.construct_event(request.body, request.headers.get("Stripe-Signature", ""),
                                               settings.STRIPE_WEBHOOK_SECRET)
    except (ValueError, stripe.SignatureVerificationError):
        return HttpResponseBadRequest()
    payments.apply_event(event)
    return HttpResponse(status=204)


def order_detail(request, code):
    order = get_object_or_404(Order.objects.select_related("table").prefetch_related("lines"), code=code)
    return render(request, "restaurant/order.html", {"order": order, "payment_enabled": payments.enabled(),
                  "service_kinds": ServiceRequest.Kind.choices})


def order_status(request, code):
    order = get_object_or_404(Order, code=code)
    response = JsonResponse({"status": order.get_status_display(), "paid": bool(order.paid_at)})
    response["Cache-Control"] = "no-store"
    return response


def receipt(request, code):
    order = get_object_or_404(Order.objects.select_related("table").prefetch_related("lines"), code=code)
    return render(request, "restaurant/receipt.html", {"order": order})


@require_POST
def service(request, code):
    table = get_object_or_404(Table, code=code, active=True)
    kind = request.POST.get("kind")
    if kind not in ServiceRequest.Kind.values:
        return HttpResponseBadRequest()
    ServiceRequest.objects.get_or_create(table=table, kind=kind, resolved__isnull=True)
    messages.success(request, "Your request has reached the restaurant team.")
    try:
        order_code = uuid.UUID(request.POST.get("order", ""))
    except ValueError:
        return redirect("table", code=table.code)
    order = Order.objects.filter(table=table, code=order_code).first()
    return redirect("order", code=order.code) if order else redirect("table", code=table.code)


def booking(request, code=None):
    if code:
        return render(request, "restaurant/booking.html", {"booking": get_object_or_404(Booking, code=code)})
    form = BookingForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        return redirect("booking_detail", code=form.save().code)
    return render(request, "restaurant/booking.html", {"form": form})


def games(request):
    return render(request, "restaurant/games.html", {"games": GAMES})


@staff_member_required
def dashboard(request):
    today = timezone.localdate()
    paid = Order.objects.filter(paid_at__isnull=False, currency=settings.CURRENCY)
    active = Order.objects.filter(~Q(status__in=[Order.Status.SERVED, Order.Status.CANCELED]),
                                  Q(method=Order.Method.COUNTER) | Q(paid_at__isnull=False))
    daily = {row["day"]: row["amount"] for row in paid.filter(paid_at__date__gte=today - timedelta(days=6))
             .annotate(day=TruncDate("paid_at")).values("day").annotate(amount=Sum("total"))}
    days = [today - timedelta(days=offset) for offset in range(6, -1, -1)]
    peak = max(daily.values(), default=Decimal(1)) or Decimal(1)
    return render(request, "restaurant/dashboard.html", {
        "revenue": paid.filter(paid_at__date=today).aggregate(total=Sum("total"))["total"] or 0,
        "all_revenue": paid.aggregate(total=Sum("total"))["total"] or 0,
        "active_count": active.count(), "low_count": Ingredient.objects.filter(stock__lte=F("reorder_level")).count(),
        "booking_count": Booking.objects.filter(status=Booking.Status.PENDING).count(),
        "orders": active.select_related("table").prefetch_related("lines").order_by("created")[:8],
        "chart": [(day, daily.get(day, 0), int(daily.get(day, 0) * 100 / peak)) for day in days],
        "services": ServiceRequest.objects.filter(resolved__isnull=True).select_related("table").order_by("created"),
    })


@staff_member_required
def orders(request):
    return render(request, "restaurant/orders.html", {"orders": Order.objects.select_related("table")
                  .prefetch_related("lines").order_by("-created")[:150]})


@staff_member_required
@require_POST
def order_action(request, pk):
    get_object_or_404(Order, pk=pk)
    try:
        update_order(pk, request.POST.get("action"), request.POST.get("status"))
    except ValidationError as error:
        messages.error(request, error.messages[0])
    return redirect("orders" if request.POST.get("from") == "orders" else "dashboard")


@staff_member_required
@require_POST
def resolve(request, pk):
    ServiceRequest.objects.filter(pk=pk, resolved__isnull=True).update(resolved=timezone.now())
    return redirect("dashboard")


@staff_member_required
def inventory(request, pk=None):
    ingredient = get_object_or_404(Ingredient, pk=pk) if pk else None
    form = StockForm(request.POST or None)
    if ingredient and request.method == "POST" and form.is_valid():
        try:
            adjust_stock(ingredient.pk, staff=request.user, **form.cleaned_data)
        except ValidationError as error:
            form.add_error("delta", error.messages[0])
        else:
            messages.success(request, f"Updated {ingredient.name}.")
            return redirect("inventory")
    return render(request, "restaurant/inventory.html", {"ingredients": Ingredient.objects.order_by("name"),
                  "movements": StockMovement.objects.select_related("ingredient", "staff").order_by("-created")[:75],
                  "ingredient": ingredient, "form": form})


@staff_member_required
def bookings(request):
    return render(request, "restaurant/bookings.html", {
        "bookings": Booking.objects.select_related("table").order_by("-starts")[:100],
        "tables": Table.objects.filter(active=True).order_by("name"),
    })


@staff_member_required
@require_POST
def booking_action(request, pk):
    get_object_or_404(Booking, pk=pk)
    try:
        update_booking(pk, request.POST.get("action"), int(request.POST.get("table") or 0))
    except (ValidationError, ValueError) as error:
        messages.error(request, error.messages[0] if isinstance(error, ValidationError) else "Choose a table.")
    return redirect("bookings")


@staff_member_required
def tables(request):
    return render(request, "restaurant/tables.html", {"tables": Table.objects.order_by("name")})


@staff_member_required
def table_qr(request, code):
    table = get_object_or_404(Table, active=True, code=code)
    path = reverse("table", args=[table.code])
    target = settings.PUBLIC_ORIGIN + path if settings.PUBLIC_ORIGIN else request.build_absolute_uri(path)
    qr = qrcode.make(target, image_factory=SvgPathImage)
    return render(request, "restaurant/qr.html", {"table": table, "target": target, "svg": qr.to_string(encoding="unicode")})

