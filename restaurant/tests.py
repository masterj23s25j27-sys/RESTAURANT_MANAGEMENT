from datetime import timedelta
from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import patch
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from .models import Booking, Category, Dish, Ingredient, Order, Recipe, ServiceRequest, StockMovement, Table
from .operations import update_booking
from .payments import apply_event


class RestaurantFlowTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.table = Table.objects.create(name="Table 01", seats=4)
        cls.category = Category.objects.create(name="Mains")
        cls.dish = Dish.objects.create(category=cls.category, name="Rice bowl", price=250)
        cls.ingredient = Ingredient.objects.create(name="Rice", unit="kg", stock=1, reorder_level=0.2)
        Recipe.objects.create(dish=cls.dish, ingredient=cls.ingredient, quantity=Decimal("0.25"))
        cls.staff = get_user_model().objects.create_user("manager", is_staff=True)

    def submit(self, quantity, **overrides):
        url = reverse("table", args=[self.table.code])
        page = self.client.get(url)
        data = {"submission": page.context["submission"], f"dish_{self.dish.pk}": quantity, "method": "counter", **overrides}
        return url, data, self.client.post(url, data)

    def test_stock_receipt_and_duplicate_submission(self):
        url, data, response = self.submit(2)
        order = Order.objects.get()
        self.assertRedirects(response, reverse("order", args=[order.code]))
        self.assertRedirects(self.client.post(url, data), response.url)
        self.assertEqual(Order.objects.count(), 1)
        self.ingredient.refresh_from_db()
        self.assertEqual(self.ingredient.stock, Decimal("0.50"))
        self.assertEqual(StockMovement.objects.count(), 1)
        self.assertContains(self.client.get(reverse("receipt", args=[order.code])), "Rice bowl")

    def test_stock_shortage_rolls_back(self):
        _, _, response = self.submit(5)
        self.assertContains(response, "Insufficient stock")
        self.assertFalse(Order.objects.exists())

    def test_cancellation_and_revenue(self):
        self.submit(1)
        order = Order.objects.get()
        action = reverse("order_action", args=[order.pk])
        self.assertEqual(self.client.post(action, {"action": "paid"}).status_code, 302)
        order.refresh_from_db()
        self.assertIsNone(order.paid_at)
        self.client.force_login(self.staff)
        self.client.post(action, {"action": "cancel"})
        self.ingredient.refresh_from_db()
        self.assertEqual(self.ingredient.stock, 1)
        self.submit(1)
        order = Order.objects.latest("pk")
        self.client.post(reverse("order_action", args=[order.pk]), {"action": "paid"})
        self.assertEqual(self.client.get(reverse("dashboard")).context["revenue"], Decimal(250))

    def test_service_is_deduplicated_and_qr_renders(self):
        url = reverse("service", args=[self.table.code])
        for _ in range(2):
            self.client.post(url, {"kind": "server"})
        self.assertEqual(ServiceRequest.objects.count(), 1)
        self.client.force_login(self.staff)
        self.assertContains(self.client.get(reverse("table_qr", args=[self.table.code])), "<svg")

    def test_booking_conflict(self):
        starts = timezone.now() + timedelta(days=1)
        first, second = [Booking.objects.create(name=name, phone="555", starts=starts, guests=2)
                         for name in ("One", "Two")]
        update_booking(first.pk, "confirm", self.table.pk)
        with self.assertRaises(ValidationError):
            update_booking(second.pk, "confirm", self.table.pk)

    def test_games_and_staff_pages(self):
        self.assertContains(self.client.get(reverse("games")), "Memory match")
        self.client.force_login(self.staff)
        for page in ("dashboard", "inventory", "orders", "bookings", "tables"):
            self.assertEqual(self.client.get(reverse(page)).status_code, 200)

    def test_checkout_webhook_calls_verified_handler(self):
        with self.settings(STRIPE_WEBHOOK_SECRET="whsec_test"):
            with patch("restaurant.views.stripe.Webhook.construct_event") as verify, patch("restaurant.views.payments.apply_event") as apply:
                response = self.client.post(reverse("webhook"), b"{}", content_type="application/json",
                                            HTTP_STRIPE_SIGNATURE="fixture")
        self.assertEqual(response.status_code, 204)
        verify.assert_called_once_with(b"{}", "fixture", "whsec_test")
        apply.assert_called_once_with(verify.return_value)

    def test_online_payment_requires_matching_amount_and_is_idempotent(self):
        with self.settings(STRIPE_KEY="sk_test", STRIPE_WEBHOOK_SECRET="whsec_test",
                           PUBLIC_ORIGIN="https://restaurant.example"):
            with patch("restaurant.views.payments.checkout", return_value="https://checkout.example/order"):
                self.submit(1, method="online")
        order = Order.objects.get()
        session = SimpleNamespace(id="cs_example", client_reference_id=str(order.code), payment_status="paid",
                                  currency=order.currency, amount_total=1)
        event = SimpleNamespace(type="checkout.session.completed", data=SimpleNamespace(object=session))
        apply_event(event)
        order.refresh_from_db()
        self.assertIsNone(order.paid_at)
        session.amount_total = 25000
        apply_event(event)
        order.refresh_from_db()
        paid_at = order.paid_at
        self.assertIsNotNone(paid_at)
        apply_event(event)
        order.refresh_from_db()
        self.assertEqual(order.paid_at, paid_at)

    def test_replaying_kitchen_action_does_not_skip_a_status(self):
        self.submit(1)
        order = Order.objects.get()
        self.client.force_login(self.staff)
        action = reverse("order_action", args=[order.pk])
        for _ in range(2):
            self.client.post(action, {"action": "advance", "status": "new"})
        order.refresh_from_db()
        self.assertEqual(order.status, Order.Status.COOKING)

