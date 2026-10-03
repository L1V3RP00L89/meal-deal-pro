from datetime import date

from mealie.schema._mealie import MealieModel


class MealPlanEntryCost(MealieModel):
    """The estimated cost of one planned meal, or None if it has no recipe or an unpriced one."""

    entry_id: int
    recipe_id: str | None = None
    cost_pence: float | None = None


class DailyMealPlanCost(MealieModel):
    date: date
    total_cost_pence: float = 0
    entries: list[MealPlanEntryCost] = []


class MealPlanCostSummary(MealieModel):
    """
    Estimated cost of the meal plan over a date range, computed on the fly from each planned
    recipe's ingredient prices - never stored, since food prices and the plan both change
    independently.

    A planned entry with no recipe (a freeform text meal) isn't counted either way. A planned
    entry with a recipe that has no priced ingredients counts as unpriced, not free.
    """

    start_date: date
    end_date: date
    total_cost_pence: float = 0
    priced_entry_count: int = 0
    unpriced_entry_count: int = 0
    daily_costs: list[DailyMealPlanCost] = []
