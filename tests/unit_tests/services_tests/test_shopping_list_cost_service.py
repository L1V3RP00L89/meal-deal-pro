from uuid import uuid4

from mealie.schema.household.group_shopping_list import ShoppingListItemOut, ShoppingListOut
from mealie.schema.recipe.recipe_ingredient import IngredientFood, IngredientUnit
from mealie.services.household_services.shopping_list_cost_service import calculate_shopping_list_cost

GRAM = IngredientUnit(id=uuid4(), name="gram", standard_quantity=1, standard_unit="gram")


def priced_food(price_pence: int) -> IngredientFood:
    return IngredientFood(
        id=uuid4(),
        name="test food",
        price_pence=price_pence,
        price_unit_quantity=1,
        price_unit_id=GRAM.id,
        price_unit=GRAM,
    )


def list_item(quantity: float, food: IngredientFood | None = None, checked: bool = False) -> ShoppingListItemOut:
    return ShoppingListItemOut(
        id=uuid4(),
        shopping_list_id=uuid4(),
        group_id=uuid4(),
        household_id=uuid4(),
        quantity=quantity,
        unit=GRAM if food else None,
        food=food,
        checked=checked,
    )


def shopping_list(items: list[ShoppingListItemOut]) -> ShoppingListOut:
    return ShoppingListOut(
        id=uuid4(),
        group_id=uuid4(),
        user_id=uuid4(),
        household_id=uuid4(),
        list_items=items,
    )


def test_sums_unchecked_priced_items():
    food = priced_food(price_pence=100)
    items = [
        list_item(250, food),  # 250 * 100 / 1 = 25000
        list_item(1, food),  # 100
    ]

    summary = calculate_shopping_list_cost(shopping_list(items))

    assert summary.total_cost_pence == 25100
    assert summary.priced_item_count == 2
    assert summary.unpriced_item_count == 0


def test_checked_items_are_excluded_entirely():
    food = priced_food(price_pence=100)
    items = [
        list_item(250, food, checked=False),
        list_item(999, food, checked=True),  # should not count toward total or counts
    ]

    summary = calculate_shopping_list_cost(shopping_list(items))

    assert summary.total_cost_pence == 25000
    assert summary.priced_item_count == 1
    assert summary.unpriced_item_count == 0


def test_items_without_food_are_unpriced():
    items = [list_item(1, food=None)]

    summary = calculate_shopping_list_cost(shopping_list(items))

    assert summary.total_cost_pence == 0
    assert summary.priced_item_count == 0
    assert summary.unpriced_item_count == 1
