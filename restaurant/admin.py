from django.contrib import admin
from .models import Category, Dish, Ingredient, Recipe, Table


class RecipeInline(admin.TabularInline):
    model = Recipe
    extra = 1


@admin.register(Dish)
class DishAdmin(admin.ModelAdmin):
    list_display = ("name", "region", "category", "diet", "price", "active")
    list_filter = ("region", "category", "diet", "active")
    search_fields = ("name", "description")
    inlines = [RecipeInline]


@admin.register(Ingredient)
class IngredientAdmin(admin.ModelAdmin):
    list_display = ("name", "stock", "unit", "reorder_level")
    readonly_fields = ("stock",)


admin.site.register([Category, Table])
admin.site.site_header = "Restaurant administration"

