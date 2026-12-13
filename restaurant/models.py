import uuid
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models
from .indian_menu import REGIONS


class Table(models.Model):
    name = models.CharField(max_length=40, unique=True)
    seats = models.PositiveSmallIntegerField(validators=[MinValueValidator(1)])
    code = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    active = models.BooleanField(default=True)

    def __str__(self):
        return self.name


class Category(models.Model):
    name = models.CharField(max_length=60, unique=True)

    def __str__(self):
        return self.name


class Ingredient(models.Model):
    name = models.CharField(max_length=80, unique=True)
    unit = models.CharField(max_length=16)
    stock = models.DecimalField(max_digits=12, decimal_places=3, default=0)
    reorder_level = models.DecimalField(max_digits=12, decimal_places=3, default=0, validators=[MinValueValidator(0)])

    class Meta:
        constraints = [models.CheckConstraint(condition=models.Q(stock__gte=0), name="nonnegative_inventory")]

    def __str__(self):
        return self.name


class Dish(models.Model):
    class Diet(models.TextChoices):
        VEGETARIAN = "veg", "Vegetarian"
        MEAT = "nonveg", "Meat and poultry"
        SEAFOOD = "seafood", "Seafood"
        EGG = "egg", "Contains egg"

    category = models.ForeignKey(Category, on_delete=models.PROTECT)
    name = models.CharField(max_length=100)
    region = models.CharField(max_length=60, blank=True, choices=[(region, region) for region in REGIONS])
    diet = models.CharField(max_length=8, choices=Diet.choices, blank=True)
    description = models.CharField(max_length=240, blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(1)])
    active = models.BooleanField(default=True)

    def __str__(self):
        return self.name


class Recipe(models.Model):
    dish = models.ForeignKey(Dish, on_delete=models.CASCADE, related_name="recipe")
    ingredient = models.ForeignKey(Ingredient, on_delete=models.PROTECT)
    quantity = models.DecimalField(max_digits=10, decimal_places=3, validators=[MinValueValidator(0.001)])

    class Meta:
        constraints = [models.UniqueConstraint(fields=["dish", "ingredient"], name="unique_recipe_ingredient")]


class Order(models.Model):
    class Status(models.TextChoices):
        NEW = "new", "Received"
        COOKING = "cooking", "Preparing"
        READY = "ready", "Ready"
        SERVED = "served", "Completed"
        CANCELED = "canceled", "Canceled"

    class Method(models.TextChoices):
        COUNTER = "counter", "Pay at restaurant"
        ONLINE = "online", "Pay online"

    code = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    submission = models.UUIDField(unique=True, editable=False)
    table = models.ForeignKey(Table, null=True, blank=True, on_delete=models.PROTECT)
    name = models.CharField(max_length=100, blank=True)
    phone = models.CharField(max_length=35, blank=True)
    notes = models.CharField(max_length=250, blank=True)
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.NEW)
    method = models.CharField(max_length=12, choices=Method.choices)
    total = models.DecimalField(max_digits=12, decimal_places=2)
    currency = models.CharField(max_length=3)
    created = models.DateTimeField(auto_now_add=True)
    paid_at = models.DateTimeField(null=True, blank=True, db_index=True)
    checkout_id = models.CharField(max_length=255, unique=True, null=True, blank=True)

    @property
    def number(self):
        return f"{self.pk:05d}"


class OrderLine(models.Model):
    order = models.ForeignKey(Order, on_delete=models.PROTECT, related_name="lines")
    dish_name = models.CharField(max_length=100)
    quantity = models.PositiveSmallIntegerField()
    price = models.DecimalField(max_digits=10, decimal_places=2)

    @property
    def amount(self):
        return self.quantity * self.price


class StockMovement(models.Model):
    ingredient = models.ForeignKey(Ingredient, on_delete=models.PROTECT)
    order = models.ForeignKey(Order, null=True, blank=True, on_delete=models.PROTECT)
    staff = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL)
    delta = models.DecimalField(max_digits=12, decimal_places=3)
    reason = models.CharField(max_length=100)
    created = models.DateTimeField(auto_now_add=True)


class Booking(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Awaiting confirmation"
        CONFIRMED = "confirmed", "Confirmed"
        COMPLETED = "completed", "Completed"
        CANCELED = "canceled", "Canceled"

    code = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    name = models.CharField(max_length=100)
    phone = models.CharField(max_length=35)
    guests = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(100)])
    starts = models.DateTimeField(db_index=True)
    table = models.ForeignKey(Table, null=True, blank=True, on_delete=models.PROTECT)
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.PENDING)


class ServiceRequest(models.Model):
    class Kind(models.TextChoices):
        SERVER = "server", "Call a server"
        WATER = "water", "Water"
        BILL = "bill", "Request the bill"

    table = models.ForeignKey(Table, on_delete=models.PROTECT)
    kind = models.CharField(max_length=12, choices=Kind.choices)
    created = models.DateTimeField(auto_now_add=True)
    resolved = models.DateTimeField(null=True, blank=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["table", "kind"], condition=models.Q(resolved__isnull=True),
                                               name="one_open_request_per_kind")]


class GameRoom(models.Model):
    code = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    kind = models.CharField(max_length=24)
    host = models.CharField(max_length=36)
    guest = models.CharField(max_length=36, blank=True)
    board = models.JSONField()
    turn = models.PositiveSmallIntegerField(default=1)
    result = models.PositiveSmallIntegerField(default=0)
    version = models.PositiveIntegerField(default=0)
    created = models.DateTimeField(auto_now_add=True, db_index=True)

