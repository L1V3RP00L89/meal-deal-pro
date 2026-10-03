from mealie.schema.household.group_shopping_list import ShoppingListOut
from mealie.schema.household.shopping_list_cost import ShoppingListCostSummary
from mealie.services.recipe.recipe_cost_service import calculate_cost_pence


def calculate_shopping_list_cost(shopping_list: ShoppingListOut) -> ShoppingListCostSummary:
    """
    Estimates the cost of a shopping list's unchecked items. See ShoppingListCostSummary for why
    checked items aren't counted.
    """

    total_cost_pence = 0.0
    priced_count = 0
    unpriced_count = 0

    for item in shopping_list.list_items:
        if item.checked:
            continue

        cost_pence = calculate_cost_pence(item.quantity, item.unit, item.food)
        if cost_pence is None:
            unpriced_count += 1
        else:
            total_cost_pence += cost_pence
            priced_count += 1

    return ShoppingListCostSummary(
        total_cost_pence=total_cost_pence,
        priced_item_count=priced_count,
        unpriced_item_count=unpriced_count,
    )
