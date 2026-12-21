from typing import Literal

from pydantic import UUID4, Field

from mealie.schema._mealie import MealieModel


class FoodAIFillRequest(MealieModel):
    food_ids: list[UUID4] = Field(..., min_length=1, max_length=12)


class FoodPriceSuggestion(MealieModel):
    food_id: UUID4
    food_name: str
    price_pounds: float | None = None
    quantity: float | None = None
    unit: str | None = None
    product: str | None = None
    note: str | None = None


class FoodNutritionSuggestion(MealieModel):
    food_id: UUID4
    food_name: str
    calories_kcal: float | None = None
    protein_g: float | None = None
    carbs_g: float | None = None
    fat_g: float | None = None
    fiber_g: float | None = None
    sugar_g: float | None = None
    salt_g: float | None = None
    grams_per_cup: float | None = None
    grams_per_piece: float | None = None
    source: Literal["aldi", "reference", "estimate"] = "estimate"
    note: str | None = None


class FoodPriceFillResult(MealieModel):
    suggestions: list[FoodPriceSuggestion] = []
    not_found: list[str] = []


class FoodNutritionFillResult(MealieModel):
    suggestions: list[FoodNutritionSuggestion] = []
    not_found: list[str] = []
