from uuid import uuid4

from mealie.schema.recipe.recipe_ingredient import (
    CreateIngredientFood,
    CreateIngredientUnit,
    IngredientFood,
    IngredientUnit,
    ParsedIngredient,
    RecipeIngredient,
)
from mealie.services.recipe.import_workflow.steps.link_ingredients import link_ingredient


def _parsed(food=None, unit=None, quantity=2.0, note="") -> ParsedIngredient:
    return ParsedIngredient(
        input="2 cups flour, sifted",
        ingredient=RecipeIngredient(quantity=quantity, unit=unit, food=food, note=note),
    )


def _original() -> RecipeIngredient:
    return RecipeIngredient(title="Dough", note="2 cups flour, sifted")


def test_matched_food_and_unit_are_linked():
    food = IngredientFood(id=uuid4(), name="flour")
    unit = IngredientUnit(id=uuid4(), name="cup")

    result = link_ingredient(_original(), _parsed(food=food, unit=unit, note="sifted"))

    assert result is not None
    assert result.food == food
    assert result.unit == unit
    assert result.quantity == 2.0
    assert result.note == "sifted"
    assert result.original_text == "2 cups flour, sifted"
    assert result.title == "Dough"


def test_food_without_a_unit_is_linked():
    food = IngredientFood(id=uuid4(), name="egg")

    result = link_ingredient(_original(), _parsed(food=food, quantity=3))

    assert result is not None
    assert result.food == food
    assert result.unit is None


def test_unknown_food_stays_as_text():
    result = link_ingredient(_original(), _parsed(food=CreateIngredientFood(name="flour")))

    assert result is None


def test_unknown_unit_stays_as_text():
    food = IngredientFood(id=uuid4(), name="flour")

    result = link_ingredient(_original(), _parsed(food=food, unit=CreateIngredientUnit(name="scoop")))

    assert result is None


def test_no_food_stays_as_text():
    assert link_ingredient(_original(), _parsed(food=None)) is None
