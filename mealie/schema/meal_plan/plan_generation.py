from datetime import date

from pydantic import UUID4, Field, model_validator

from mealie.schema._mealie import MealieModel
from mealie.schema.meal_plan.new_meal import PlanEntryType


class MealPlanCriteria(MealieModel):
    start_date: date
    end_date: date
    entry_types: list[PlanEntryType] = Field(default_factory=lambda: [PlanEntryType.dinner], min_length=1)

    # Per person, summed across the day's planned meals. Recipes use per-serving nutrition (one serving each).
    daily_calories_target: float | None = Field(None, gt=0)
    calories_tolerance_pct: float = Field(10, ge=0, le=100)
    daily_protein_min_g: float | None = Field(None, ge=0)

    # Over the whole date range, using each planned recipe's full cost (as the planner's cost chip does).
    budget_pounds: float | None = Field(None, gt=0)

    max_repeats: int = Field(1, ge=1, le=14)
    exclusions: str = Field("", max_length=1000)
    preferences: str = Field("", max_length=1000)

    @model_validator(mode="after")
    def validate_range(self):
        if self.end_date < self.start_date:
            raise ValueError("end_date must not be before start_date")
        if (self.end_date - self.start_date).days >= 14:
            raise ValueError("a plan can cover at most 14 days")
        return self


class GeneratedMealEntry(MealieModel):
    date: date
    entry_type: PlanEntryType
    recipe_id: UUID4
    recipe_name: str
    recipe_slug: str
    note: str | None = None
    calories: float | None = None
    protein_g: float | None = None
    cost_pence: float | None = None


class GeneratedMealDay(MealieModel):
    date: date
    calories: float = 0
    protein_g: float = 0
    cost_pence: float = 0
    # True when a planned recipe that day has no nutrition data, so the totals are understated
    nutrition_incomplete: bool = False


class GeneratedMealPlan(MealieModel):
    """A preview only. Nothing is saved until the client creates the entries through the planner API."""

    entries: list[GeneratedMealEntry] = []
    days: list[GeneratedMealDay] = []
    total_cost_pence: float = 0
    rationale: str = ""
    # Hard criteria the plan still fails after the automatic retry
    violations: list[str] = []
    warnings: list[str] = []
    skipped_slots: int = 0
