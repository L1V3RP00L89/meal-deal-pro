from uuid import uuid4

import pytest

from mealie.schema.recipe.recipe import Recipe
from mealie.schema.recipe.recipe_ingredient import IngredientFood, IngredientUnit, RecipeIngredient
from mealie.services.recipe.recipe_nutrition_service import (
    calculate_grams,
    calculate_ingredient_nutrition,
    calculate_recipe_nutrition,
)

GRAM = IngredientUnit(id=uuid4(), name="gram", standard_quantity=1, standard_unit="gram")
KILOGRAM = IngredientUnit(id=uuid4(), name="kilogram", standard_quantity=1000, standard_unit="gram")
CUP = IngredientUnit(id=uuid4(), name="cup", standard_quantity=236.588, standard_unit="milliliter")
# a seeded default unit: no standardization, recognised by name
UNSTANDARDIZED_CUP = IngredientUnit(id=uuid4(), name="cup", plural_name="cups")
UNSTANDARDIZED_TBSP = IngredientUnit(id=uuid4(), name="tablespoon", plural_name="tablespoons", abbreviation="tbsp")
LARGE = IngredientUnit(id=uuid4(), name="large")  # not a measure: treated as a count


def food(name: str = "food", **kwargs) -> IngredientFood:
    return IngredientFood(id=uuid4(), name=name, **kwargs)


FLOUR = {
    "calories_per_100g": 364,
    "protein_g_per_100g": 10,
    "carbs_g_per_100g": 76,
    "fat_g_per_100g": 1,
    "fiber_g_per_100g": 2.7,
    "sugar_g_per_100g": 0.3,
    "salt_mg_per_100g": 10,
    "grams_per_cup": 125,
}


def make_recipe(ingredients: list[RecipeIngredient], servings: float = 1) -> Recipe:
    return Recipe(
        id=uuid4(),
        user_id=uuid4(),
        household_id=uuid4(),
        group_id=uuid4(),
        name="test recipe",
        recipe_servings=servings,
        recipe_ingredient=ingredients,
    )


def test_mass_units_convert_directly():
    assert calculate_grams(250, GRAM, food()) == pytest.approx(250)
    assert calculate_grams(0.25, KILOGRAM, food()) == pytest.approx(250)


def test_cup_uses_grams_per_cup():
    assert calculate_grams(1.5, CUP, food(grams_per_cup=125)) == pytest.approx(187.5)


def test_unstandardized_default_units_are_recognised_by_name():
    assert calculate_grams(1, UNSTANDARDIZED_CUP, food(grams_per_cup=125)) == pytest.approx(125)
    # 1 US tablespoon = 1/16 US cup
    assert calculate_grams(1, UNSTANDARDIZED_TBSP, food(grams_per_cup=160)) == pytest.approx(10, rel=0.01)


def test_volume_without_grams_per_cup_is_unknown():
    assert calculate_grams(1, CUP, food()) is None


def test_bare_count_and_non_measure_units_use_grams_per_piece():
    egg = food(grams_per_piece=50)
    assert calculate_grams(2, None, egg) == 100
    assert calculate_grams(1, LARGE, egg) == 50


def test_count_without_grams_per_piece_is_unknown():
    assert calculate_grams(2, None, food()) is None


def test_ingredient_nutrition_scales_per_100g():
    ingredient = RecipeIngredient(quantity=200, unit=GRAM, food=food(**FLOUR))
    result, problem = calculate_ingredient_nutrition(ingredient)

    assert problem is None
    assert result.grams == 200
    assert result.nutrition is not None
    assert result.nutrition.calories == pytest.approx(728)
    assert result.nutrition.protein_g == pytest.approx(20)
    assert result.nutrition.salt_mg == pytest.approx(20)
    assert result.nutrition.sodium_mg == pytest.approx(8)  # salt / 2.5


def test_missing_reasons():
    no_food, problem = calculate_ingredient_nutrition(RecipeIngredient(quantity=1, note="salt to taste"))
    assert no_food.nutrition is None and problem and problem.reason == "no-food"

    _, problem = calculate_ingredient_nutrition(RecipeIngredient(quantity=1, unit=GRAM, food=food("mystery")))
    assert problem and problem.reason == "no-nutrition" and problem.name == "mystery"

    _, problem = calculate_ingredient_nutrition(RecipeIngredient(quantity=1, unit=CUP, food=food(calories_per_100g=10)))
    assert problem and problem.reason == "no-weight"


def test_blank_secondary_nutrients_count_as_zero_when_calories_are_set():
    ingredient = RecipeIngredient(quantity=100, unit=GRAM, food=food(calories_per_100g=50))
    result, problem = calculate_ingredient_nutrition(ingredient)

    assert problem is None
    assert result.nutrition is not None
    assert result.nutrition.calories == 50
    assert result.nutrition.protein_g == 0


def test_recipe_totals_per_serving_and_missing_list():
    flour = RecipeIngredient(quantity=1, unit=CUP, food=food("flour", **FLOUR))  # 125 g
    egg = RecipeIngredient(
        quantity=2, food=food("egg", calories_per_100g=143, protein_g_per_100g=12.6, grams_per_piece=50)
    )
    vanilla = RecipeIngredient(quantity=1, unit=GRAM, food=food("vanilla"))
    note = RecipeIngredient(quantity=1, note="a pinch of cinnamon")

    summary = calculate_recipe_nutrition(make_recipe([flour, egg, vanilla, note], servings=4))

    assert summary.counted_ingredient_count == 2
    assert summary.missing_ingredient_count == 2
    assert {m.reason for m in summary.missing_ingredients} == {"no-nutrition", "no-food"}
    assert len(summary.ingredient_nutrition) == 4

    # flour: 125 g * 3.64 = 455 kcal; eggs: 100 g * 1.43 = 143 kcal
    assert summary.total.calories == pytest.approx(598)
    assert summary.total.protein_g == pytest.approx(12.5 + 12.6)
    assert summary.per_serving is not None
    assert summary.per_serving.calories == pytest.approx(598 / 4)
    assert summary.servings == 4


def test_per_serving_is_none_without_servings():
    ingredient = RecipeIngredient(quantity=100, unit=GRAM, food=food(calories_per_100g=50))
    summary = calculate_recipe_nutrition(make_recipe([ingredient], servings=0))

    assert summary.total.calories == 50
    assert summary.per_serving is None


def test_yield_quantity_is_used_when_servings_is_unset():
    ingredient = RecipeIngredient(quantity=1200, unit=GRAM, food=food(calories_per_100g=50))
    recipe = make_recipe([ingredient], servings=0)
    recipe.recipe_yield_quantity = 12
    summary = calculate_recipe_nutrition(recipe)

    assert summary.servings == 12
    assert summary.per_serving is not None
    assert summary.per_serving.calories == pytest.approx(50)
