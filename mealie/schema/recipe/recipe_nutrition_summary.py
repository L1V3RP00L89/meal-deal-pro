from mealie.schema._mealie import MealieModel


class NutritionValues(MealieModel):
    """A set of nutrition amounts. Salt and sodium are in mg, everything else in g (or kcal)."""

    calories: float = 0
    protein_g: float = 0
    carbs_g: float = 0
    fat_g: float = 0
    fiber_g: float = 0
    sugar_g: float = 0
    salt_mg: float = 0
    sodium_mg: float = 0


class RecipeIngredientNutrition(MealieModel):
    """The calculated nutrition of one recipe ingredient, or None if it can't be calculated."""

    reference_id: str
    grams: float | None = None
    nutrition: NutritionValues | None = None


class RecipeMissingNutritionIngredient(MealieModel):
    """An ingredient left out of the totals, with why, so the UI can point at what to fix."""

    reference_id: str
    name: str
    food_id: str | None = None
    # no-food: the ingredient has no linked food. no-nutrition: the food has no calories set.
    # no-weight: the quantity/unit can't be turned into grams (e.g. a cup of a food with no
    # grams-per-cup, or "1 egg" with no grams-per-piece).
    reason: str


class RecipeNutritionSummary(MealieModel):
    """
    Estimated recipe nutrition, computed on the fly from each ingredient's food nutrition (per
    100 g) - never stored, since food data changes independently of the recipe.

    An ingredient is left out of the totals (not counted as zero) when it has no food, its food has
    no calories set, or its quantity can't be converted to grams. Within a food that has calories,
    any other nutrient left blank counts as 0.
    """

    total: NutritionValues = NutritionValues()
    per_serving: NutritionValues | None = None
    servings: float = 0
    counted_ingredient_count: int = 0
    missing_ingredient_count: int = 0
    missing_ingredients: list[RecipeMissingNutritionIngredient] = []
    ingredient_nutrition: list[RecipeIngredientNutrition] = []
