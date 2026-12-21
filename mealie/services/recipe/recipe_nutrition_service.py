from mealie.schema.recipe.recipe import Recipe
from mealie.schema.recipe.recipe_ingredient import IngredientFood, IngredientUnit, RecipeIngredient
from mealie.schema.recipe.recipe_nutrition_summary import (
    NutritionValues,
    RecipeIngredientNutrition,
    RecipeMissingNutritionIngredient,
    RecipeNutritionSummary,
)
from mealie.services.parser_services.parser_utils import UnitConverter

# One "cup" in grams_per_cup is a US customary cup, which is also what pint (and so the cup unit's
# standardization) uses.
ML_PER_CUP = 236.588
# UK labels give salt; sodium is salt / 2.5, and sodium is what trackers like Loseit ask for.
SALT_TO_SODIUM = 2.5

_MASS = "[mass]"
_VOLUME = "[length] ** 3"


def _to_mass_or_volume(quantity: float, unit: IngredientUnit) -> tuple[str, float] | None:
    """
    Converts `quantity` of `unit` into ("mass", grams) or ("volume", millilitres), or None if the
    unit is neither (e.g. "clove", "large"), in which case the caller treats it as a count.

    Uses the unit's own standardization when set, else falls back to recognising the unit's name
    (e.g. "cup", "tablespoon", "gram") so unstandardized default units still convert.
    """

    uc = UnitConverter()
    try:
        if unit.standard_quantity and unit.standard_unit:
            measured = uc.ureg.Quantity(quantity * unit.standard_quantity, uc.parse(unit.standard_unit, strict=True))
        else:
            # names only: abbreviations such as "c" or "t" can collide with physical constants
            parsed = next(
                (
                    p
                    for name in (unit.name, unit.plural_name)
                    if name
                    for p in [uc.parse(name.strip().lower())]
                    if not isinstance(p, str)
                ),
                None,
            )
            if parsed is None:
                return None
            measured = uc.ureg.Quantity(quantity, parsed)

        if measured.check(_MASS):
            return "mass", float(measured.to("gram").magnitude)
        if measured.check(_VOLUME):
            return "volume", float(measured.to("milliliter").magnitude)
    except Exception:
        return None

    return None


def calculate_grams(quantity: float | None, unit: IngredientUnit | None, food: IngredientFood) -> float | None:
    """The weight in grams of `quantity` `unit` of `food`, or None if it can't be determined."""

    quantity = quantity or 0
    converted = _to_mass_or_volume(quantity, unit) if isinstance(unit, IngredientUnit) else None

    if converted is None:
        # a count: "2 eggs", "1 large banana"
        return quantity * food.grams_per_piece if food.grams_per_piece else None

    kind, amount = converted
    if kind == "mass":
        return amount
    return amount / ML_PER_CUP * food.grams_per_cup if food.grams_per_cup else None


def _scale(food: IngredientFood, grams: float) -> NutritionValues:
    factor = grams / 100
    salt_mg = (food.salt_mg_per_100g or 0) * factor
    return NutritionValues(
        calories=(food.calories_per_100g or 0) * factor,
        protein_g=(food.protein_g_per_100g or 0) * factor,
        carbs_g=(food.carbs_g_per_100g or 0) * factor,
        fat_g=(food.fat_g_per_100g or 0) * factor,
        fiber_g=(food.fiber_g_per_100g or 0) * factor,
        sugar_g=(food.sugar_g_per_100g or 0) * factor,
        salt_mg=salt_mg,
        sodium_mg=salt_mg / SALT_TO_SODIUM,
    )


def _divide(values: NutritionValues, by: float) -> NutritionValues:
    return NutritionValues(**{field: amount / by for field, amount in values.model_dump().items()})


def _ingredient_name(ingredient: RecipeIngredient) -> str:
    food = ingredient.food
    if isinstance(food, IngredientFood):
        return food.name
    return (ingredient.original_text or ingredient.note or "").strip() or "?"


def calculate_ingredient_nutrition(
    ingredient: RecipeIngredient,
) -> tuple[RecipeIngredientNutrition, RecipeMissingNutritionIngredient | None]:
    """The nutrition of one recipe ingredient, plus why it was left out if it couldn't be calculated."""

    reference_id = str(ingredient.reference_id)
    food = ingredient.food
    unit = ingredient.unit

    def missing(reason: str) -> tuple[RecipeIngredientNutrition, RecipeMissingNutritionIngredient]:
        return (
            RecipeIngredientNutrition(reference_id=reference_id),
            RecipeMissingNutritionIngredient(
                reference_id=reference_id,
                name=_ingredient_name(ingredient),
                food_id=str(food.id) if isinstance(food, IngredientFood) else None,
                reason=reason,
            ),
        )

    if not isinstance(food, IngredientFood):
        return missing("no-food")
    if food.calories_per_100g is None:
        return missing("no-nutrition")

    grams = calculate_grams(ingredient.quantity, unit if isinstance(unit, IngredientUnit) else None, food)
    if grams is None:
        return missing("no-weight")

    return RecipeIngredientNutrition(reference_id=reference_id, grams=grams, nutrition=_scale(food, grams)), None


def calculate_recipe_nutrition(recipe: Recipe) -> RecipeNutritionSummary:
    """Estimates a recipe's total and per-serving nutrition from its ingredients' food nutrition."""

    totals = NutritionValues()
    counted = 0
    missing_ingredients: list[RecipeMissingNutritionIngredient] = []
    ingredient_nutrition: list[RecipeIngredientNutrition] = []

    for ingredient in recipe.recipe_ingredient:
        result, problem = calculate_ingredient_nutrition(ingredient)
        ingredient_nutrition.append(result)

        if result.nutrition is None:
            if problem:
                missing_ingredients.append(problem)
            continue

        counted += 1
        totals = NutritionValues(
            **{field: amount + getattr(result.nutrition, field) for field, amount in totals.model_dump().items()}
        )

    # a recipe that only sets a yield ("12 muffins") counts that as its servings
    servings = recipe.recipe_servings or recipe.recipe_yield_quantity or 0

    return RecipeNutritionSummary(
        total=totals,
        per_serving=_divide(totals, servings) if servings > 0 else None,
        servings=servings,
        counted_ingredient_count=counted,
        missing_ingredient_count=len(missing_ingredients),
        missing_ingredients=missing_ingredients,
        ingredient_nutrition=ingredient_nutrition,
    )
