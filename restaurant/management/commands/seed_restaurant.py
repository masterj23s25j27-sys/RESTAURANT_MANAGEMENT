from decimal import Decimal
from django.core.management.base import BaseCommand
from django.db import transaction
from restaurant.models import Category, Dish, Ingredient, Recipe, Table
from restaurant.operations import move_stock


class Command(BaseCommand):
    help = "Add sample tables, menu dishes and recipe stock to a local database."

    @transaction.atomic
    def handle(self, *args, **options):
        for number, seats in enumerate((2, 2, 4, 4, 6, 8), 1):
            Table.objects.get_or_create(name=f"Table {number:02}", defaults={"seats": seats})
        for category_name, dish_name, description, price, stock_name in [
            ("Small plates", "Chilli lime potatoes", "Crisp potatoes, lime and spiced yogurt.", "180", "Potatoes"),
            ("Small plates", "Charred corn toast", "Grilled corn, soft cheese and herbs on toast.", "220", "Corn"),
            ("Mains", "Smoky paneer bowl", "Charred paneer, saffron rice and cucumber salad.", "340", "Paneer"),
            ("Mains", "Tomato butter pasta", "Slow-cooked tomato, basil and parmesan.", "320", "Pasta"),
            ("Drinks", "Ginger lime spritz", "Fresh lime, ginger and soda over ice.", "140", "Limes"),
            ("Desserts", "Chocolate skillet", "Warm chocolate cake with vanilla cream.", "230", "Chocolate"),
        ]:
            category, _ = Category.objects.get_or_create(name=category_name)
            dish, _ = Dish.objects.get_or_create(category=category, name=dish_name,
                                                 defaults={"description": description, "price": Decimal(price)})
            ingredient, created = Ingredient.objects.get_or_create(name=stock_name,
                                                                   defaults={"unit": "portions", "reorder_level": 8})
            if created:
                move_stock(ingredient, Decimal(40), "Opening sample stock")
            Recipe.objects.get_or_create(dish=dish, ingredient=ingredient, defaults={"quantity": 1})
        self.stdout.write(self.style.SUCCESS("Sample menu and six tables are ready."))

