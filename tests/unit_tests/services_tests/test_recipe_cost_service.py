from uuid import uuid4

from mealie.schema.recipe.recipe import Recipe
from mealie.schema.recipe.recipe_ingredient import IngredientFood, IngredientUnit, RecipeIngredient
from mealie.services.recipe.recipe_cost_service import calculate_ingredient_cost_pence, calculate_recipe_cost

GRAM = IngredientUnit(id=uuid4(), name="gram", standard_quantity=1, standard_unit="gram")
KILOGRAM = IngredientUnit(id=uuid4(), name="kilogram", standard_quantity=1000, standard_unit="gram")
CUP = IngredientUnit(id=uuid4(), name="cup", standard_quantity=236.588, standard_unit="milliliter")
EACH = IngredientUnit(id=uuid4(), name="each")  # no standardization - a plain count unit


def priced_food(price_pence: int, price_unit_quantity: float, price_unit: IngredientUnit) -> IngredientFood:
    return IngredientFood(
        id=uuid4(),
        name="test food",
        price_pence=price_pence,
        price_unit_quantity=price_unit_quantity,
        price_unit_id=price_unit.id,
        price_unit=price_unit,
    )


def test_unpriced_food_has_no_cost():
    food = IngredientFood(id=uuid4(), name="unpriced food")
    ingredient = RecipeIngredient(quantity=2, food=food)

    assert calculate_ingredient_cost_pence(ingredient) is None


def test_no_food_has_no_cost():
    ingredient = RecipeIngredient(quantity=2, note="a pinch of salt")

    assert calculate_ingredient_cost_pence(ingredient) is None


def test_same_unit_as_price_unit_scales_directly():
    # £5.00 per 500g, recipe calls for 250g -> £2.50
    food = priced_food(price_pence=500, price_unit_quantity=500, price_unit=GRAM)
    ingredient = RecipeIngredient(quantity=250, unit=GRAM, food=food)

    assert calculate_ingredient_cost_pence(ingredient) == 250


def test_convertible_unit_is_converted_before_scaling():
    # £5.00 per 500g, recipe calls for 0.25kg (=250g) -> £2.50
    food = priced_food(price_pence=500, price_unit_quantity=500, price_unit=GRAM)
    ingredient = RecipeIngredient(quantity=0.25, unit=KILOGRAM, food=food)

    assert calculate_ingredient_cost_pence(ingredient) == 250


def test_incompatible_units_are_unpriced():
    # a volume (cup) can't be converted into a mass (gram) without ingredient-specific density
    food = priced_food(price_pence=500, price_unit_quantity=500, price_unit=GRAM)
    ingredient = RecipeIngredient(quantity=1, unit=CUP, food=food)

    assert calculate_ingredient_cost_pence(ingredient) is None


def test_bare_count_matches_matching_price_unit():
    # £0.30 each, recipe calls for 2 (no unit) -> £0.60
    food = priced_food(price_pence=30, price_unit_quantity=1, price_unit=EACH)
    ingredient = RecipeIngredient(quantity=2, food=food)

    assert calculate_ingredient_cost_pence(ingredient) == 60


def test_recipe_cost_sums_priced_ingredients_and_flags_unpriced():
    priced_ingredient = RecipeIngredient(
        quantity=250, unit=GRAM, food=priced_food(price_pence=500, price_unit_quantity=500, price_unit=GRAM)
    )
    unpriced_ingredient = RecipeIngredient(quantity=1, note="salt to taste")

    recipe = Recipe(
        id=uuid4(),
        user_id=uuid4(),
        household_id=uuid4(),
        group_id=uuid4(),
        name="test recipe",
        recipe_servings=2,
        recipe_ingredient=[priced_ingredient, unpriced_ingredient],
    )

    summary = calculate_recipe_cost(recipe)

    assert summary.total_cost_pence == 250
    assert summary.cost_per_serving_pence == 125
    assert summary.priced_ingredient_count == 1
    assert summary.unpriced_ingredient_count == 1
    assert len(summary.ingredient_costs) == 2


def test_recipe_cost_per_serving_is_none_when_servings_is_zero():
    priced_ingredient = RecipeIngredient(
        quantity=250, unit=GRAM, food=priced_food(price_pence=500, price_unit_quantity=500, price_unit=GRAM)
    )

    recipe = Recipe(
        id=uuid4(),
        user_id=uuid4(),
        household_id=uuid4(),
        group_id=uuid4(),
        name="test recipe",
        recipe_servings=0,
        recipe_ingredient=[priced_ingredient],
    )

    summary = calculate_recipe_cost(recipe)

    assert summary.total_cost_pence == 250
    assert summary.cost_per_serving_pence is None
