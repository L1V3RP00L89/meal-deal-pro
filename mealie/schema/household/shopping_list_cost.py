from mealie.schema._mealie import MealieModel


class ShoppingListCostSummary(MealieModel):
    """
    Estimated cost of a shopping list's unchecked items, from each item's food price -
    computed on the fly rather than stored, since food prices change independently of the list.

    Reflects what's still left to buy: a checked-off item no longer counts toward the total. An
    item with no food (a freeform note), or whose food has no price, counts as unpriced rather
    than free.
    """

    total_cost_pence: float = 0
    priced_item_count: int = 0
    unpriced_item_count: int = 0
