from decimal import Decimal

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from restaurant.indian_menu import REGIONS, entries
from restaurant.models import Category, Dish, Ingredient, Recipe
from restaurant.operations import move_stock


class Command(BaseCommand):
    help = "Add the regional Indian catalog with sample INR prices and opening portion stock."

    @transaction.atomic
    def handle(self, *args, **options):
        if settings.CURRENCY != "inr":
            raise CommandError("Set RESTAURANT_CURRENCY=inr before loading the INR catalog.")
        created_count = 0
        regions = set()
        for region, name, category_name, diet, price, description in entries():
            if region not in REGIONS or diet not in Dish.Diet.values:
                raise CommandError(f"Invalid region or diet for {name}.")
            regions.add(region)
            category, _ = Category.objects.get_or_create(name=category_name)
            dish, created = Dish.objects.get_or_create(
                category=category, region=region, name=name,
                defaults={"diet": diet, "price": Decimal(price), "description": description},
            )
            if not created:
                continue
            portion = Ingredient.objects.create(name=f"{name[:60]} (#{dish.pk})", unit="portions", reorder_level=5)
            move_stock(portion, Decimal(20), "Opening regional menu stock")
            Recipe.objects.create(dish=dish, ingredient=portion, quantity=1)
            created_count += 1
        if regions != set(REGIONS):
            raise CommandError("The menu is missing regions.")
        self.stdout.write(self.style.SUCCESS(
            f"Added {created_count} dishes across {len(regions) - 1} states and territories, plus Across India.",
        ))

