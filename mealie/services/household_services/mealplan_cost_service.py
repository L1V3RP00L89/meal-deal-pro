from datetime import date

from mealie.schema.meal_plan.meal_plan_cost import DailyMealPlanCost, MealPlanCostSummary, MealPlanEntryCost
from mealie.schema.meal_plan.new_meal import ReadPlanEntry
from mealie.services.recipe.recipe_cost_service import calculate_recipe_cost
from mealie.services.recipe.recipe_service import RecipeService


def calculate_mealplan_cost(
    entries: list[ReadPlanEntry], recipe_service: RecipeService, start_date: date, end_date: date
) -> MealPlanCostSummary:
    """
    Estimates the cost of a meal plan over a date range, by looking up each planned recipe's
    own cost (see recipe_cost_service.calculate_recipe_cost) and summing by day and in total.

    A planned entry with no recipe (a freeform text meal) isn't counted either way. A planned
    entry whose recipe has no priced ingredients counts as unpriced, not free.
    """

    daily_by_date: dict[date, DailyMealPlanCost] = {}
    total_cost_pence = 0.0
    priced_entry_count = 0
    unpriced_entry_count = 0

    # the same recipe may be planned more than once in a date range, so its cost is only computed once
    cost_cache: dict[str, float | None] = {}

    for entry in entries:
        day = daily_by_date.setdefault(entry.date, DailyMealPlanCost(date=entry.date))

        cost_pence: float | None = None
        if entry.recipe_id:
            recipe_id_str = str(entry.recipe_id)
            if recipe_id_str not in cost_cache:
                recipe = recipe_service.get_one(entry.recipe_id)
                recipe_cost = calculate_recipe_cost(recipe)
                cost_cache[recipe_id_str] = (
                    recipe_cost.total_cost_pence if recipe_cost.priced_ingredient_count > 0 else None
                )

            cost_pence = cost_cache[recipe_id_str]

            if cost_pence is None:
                unpriced_entry_count += 1
            else:
                priced_entry_count += 1
                total_cost_pence += cost_pence
                day.total_cost_pence += cost_pence

        day.entries.append(
            MealPlanEntryCost(
                entry_id=entry.id,
                recipe_id=str(entry.recipe_id) if entry.recipe_id else None,
                cost_pence=cost_pence,
            )
        )

    return MealPlanCostSummary(
        start_date=start_date,
        end_date=end_date,
        total_cost_pence=total_cost_pence,
        priced_entry_count=priced_entry_count,
        unpriced_entry_count=unpriced_entry_count,
        daily_costs=sorted(daily_by_date.values(), key=lambda d: d.date),
    )
