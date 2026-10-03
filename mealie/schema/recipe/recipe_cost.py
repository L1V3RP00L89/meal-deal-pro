from mealie.schema._mealie import MealieModel


class RecipeIngredientCost(MealieModel):
    """The estimated cost of a single recipe ingredient, or None if it can't be priced."""

    reference_id: str
    cost_pence: float | None = None


class RecipeCostSummary(MealieModel):
    """
    Estimated recipe cost, computed on the fly from each ingredient's food price - never stored,
    since food prices change independently of the recipe.

    An ingredient is "unpriced" (excluded from the total, not counted as free) when its food has
    no price, or when its recipe unit can't be converted into the food's price unit.
    """

    total_cost_pence: float = 0
    cost_per_serving_pence: float | None = None
    priced_ingredient_count: int = 0
    unpriced_ingredient_count: int = 0
    ingredient_costs: list[RecipeIngredientCost] = []
