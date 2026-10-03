from datetime import date
from uuid import uuid4

from mealie.schema.meal_plan.new_meal import PlanEntryType, ReadPlanEntry
from mealie.schema.recipe.recipe import Recipe
from mealie.schema.recipe.recipe_ingredient import IngredientFood, IngredientUnit, RecipeIngredient
from mealie.services.household_services.mealplan_cost_service import calculate_mealplan_cost

GRAM = IngredientUnit(id=uuid4(), name="gram", standard_quantity=1, standard_unit="gram")


class FakeRecipeService:
    """A test double standing in for RecipeService: returns recipes from an in-memory map."""

    def __init__(self, recipes: dict[str, Recipe]):
        self.recipes = recipes
        self.call_count = 0

    def get_one(self, recipe_id) -> Recipe:
        self.call_count += 1
        return self.recipes[str(recipe_id)]


def priced_recipe(price_pence: int, servings: float = 1) -> Recipe:
    food = IngredientFood(
        id=uuid4(),
        name="test food",
        price_pence=price_pence,
        price_unit_quantity=1,
        price_unit_id=GRAM.id,
        price_unit=GRAM,
    )
    ingredient = RecipeIngredient(quantity=1, unit=GRAM, food=food)
    return Recipe(
        id=uuid4(),
        user_id=uuid4(),
        household_id=uuid4(),
        group_id=uuid4(),
        name="priced recipe",
        recipe_servings=servings,
        recipe_ingredient=[ingredient],
    )


def unpriced_recipe() -> Recipe:
    return Recipe(
        id=uuid4(),
        user_id=uuid4(),
        household_id=uuid4(),
        group_id=uuid4(),
        name="unpriced recipe",
        recipe_ingredient=[RecipeIngredient(quantity=1, note="salt")],
    )


def plan_entry(entry_id: int, entry_date: date, recipe_id=None) -> ReadPlanEntry:
    return ReadPlanEntry(
        id=entry_id,
        group_id=uuid4(),
        user_id=uuid4(),
        household_id=uuid4(),
        date=entry_date,
        entry_type=PlanEntryType.dinner,
        recipe_id=recipe_id,
        title="Leftovers" if recipe_id is None else "",
    )


def test_sums_priced_entries_by_day_and_total():
    recipe = priced_recipe(price_pence=500)
    recipe_service = FakeRecipeService({str(recipe.id): recipe})

    entries = [
        plan_entry(1, date(2026, 1, 5), recipe_id=recipe.id),
        plan_entry(2, date(2026, 1, 5), recipe_id=recipe.id),
        plan_entry(3, date(2026, 1, 6), recipe_id=recipe.id),
    ]

    summary = calculate_mealplan_cost(entries, recipe_service, date(2026, 1, 5), date(2026, 1, 6))

    assert summary.total_cost_pence == 1500
    assert summary.priced_entry_count == 3
    assert summary.unpriced_entry_count == 0
    assert len(summary.daily_costs) == 2
    assert summary.daily_costs[0].date == date(2026, 1, 5)
    assert summary.daily_costs[0].total_cost_pence == 1000
    assert summary.daily_costs[1].total_cost_pence == 500


def test_same_recipe_only_priced_once_per_lookup():
    """Planning the same recipe twice should hit the recipe service once, not twice."""
    recipe = priced_recipe(price_pence=500)
    recipe_service = FakeRecipeService({str(recipe.id): recipe})

    entries = [
        plan_entry(1, date(2026, 1, 5), recipe_id=recipe.id),
        plan_entry(2, date(2026, 1, 6), recipe_id=recipe.id),
    ]

    calculate_mealplan_cost(entries, recipe_service, date(2026, 1, 5), date(2026, 1, 6))

    assert recipe_service.call_count == 1


def test_unpriced_recipe_counts_separately_from_freeform_entry():
    recipe = unpriced_recipe()
    recipe_service = FakeRecipeService({str(recipe.id): recipe})

    entries = [
        plan_entry(1, date(2026, 1, 5), recipe_id=recipe.id),  # has a recipe, but it's unpriced
        plan_entry(2, date(2026, 1, 5), recipe_id=None),  # freeform text meal, no recipe at all
    ]

    summary = calculate_mealplan_cost(entries, recipe_service, date(2026, 1, 5), date(2026, 1, 5))

    assert summary.total_cost_pence == 0
    assert summary.priced_entry_count == 0
    assert summary.unpriced_entry_count == 1

    entry_costs = {e.entry_id: e.cost_pence for e in summary.daily_costs[0].entries}
    assert entry_costs[1] is None
    assert entry_costs[2] is None
