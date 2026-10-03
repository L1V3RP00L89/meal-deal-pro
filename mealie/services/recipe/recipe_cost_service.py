from mealie.schema.recipe.recipe import Recipe
from mealie.schema.recipe.recipe_cost import RecipeCostSummary, RecipeIngredientCost
from mealie.schema.recipe.recipe_ingredient import IngredientFood, IngredientUnit, RecipeIngredient
from mealie.services.parser_services.parser_utils import UnitConverter


def _convert_quantity(quantity: float, from_unit: IngredientUnit, to_unit: IngredientUnit) -> float | None:
    """
    Converts `quantity` of `from_unit` into the equivalent quantity of `to_unit`, or None if the
    two units aren't both standardized (see IngredientUnit.standard_quantity/standard_unit) or
    aren't dimensionally compatible (e.g. converting a volume into a mass).

    Mirrors mealie.services.parser_services.parser_utils.merge_quantity_and_unit's approach of
    defining each unit as a private pint unit ("1 of this unit = standard_quantity standard_unit"),
    which lets pint convert between arbitrary user-defined units, not just ones it already knows.
    """

    if from_unit.id == to_unit.id:
        return quantity

    if not (from_unit.standard_quantity and from_unit.standard_unit):
        return None
    if not (to_unit.standard_quantity and to_unit.standard_unit):
        return None

    uc = UnitConverter(private_registry=True)

    try:
        from_standard = uc.parse(from_unit.standard_unit, strict=True)
        to_standard = uc.parse(to_unit.standard_unit, strict=True)
        from_standard, to_standard = uc._resolve_ounce(from_standard, to_standard)  # noqa: SLF001

        uc.ureg.define(f"_mealie_from_unit = {from_unit.standard_quantity} * {from_standard}")
        uc.ureg.define(f"_mealie_to_unit = {to_unit.standard_quantity} * {to_standard}")

        converted_qty, _ = uc.convert(quantity, uc.parse("_mealie_from_unit"), uc.parse("_mealie_to_unit"))
    except Exception:
        return None

    return converted_qty


def calculate_cost_pence(
    quantity: float | None, unit: IngredientUnit | None, food: IngredientFood | None
) -> float | None:
    """
    The estimated cost, in pence, of `quantity` `unit` of `food` - or None if it can't be priced.

    Shared by recipe ingredients and shopping list items, which have the same (quantity, unit,
    food) shape but aren't the same Pydantic type.
    """

    if not isinstance(food, IngredientFood):
        return None
    if food.price_pence is None or not food.price_unit_quantity or not isinstance(food.price_unit, IngredientUnit):
        return None

    quantity = quantity or 0

    if unit is None or not isinstance(unit, IngredientUnit) or unit.id == food.price_unit.id:
        # no unit (a bare count, e.g. "2 eggs"), or already the food's price unit
        converted_qty = quantity
    else:
        converted_qty = _convert_quantity(quantity, unit, food.price_unit)
        if converted_qty is None:
            return None

    return food.price_pence * (converted_qty / food.price_unit_quantity)


def calculate_ingredient_cost_pence(ingredient: RecipeIngredient) -> float | None:
    """The estimated cost, in pence, of a recipe ingredient - or None if it can't be priced."""

    food = ingredient.food
    unit = ingredient.unit
    return calculate_cost_pence(
        ingredient.quantity,
        unit if isinstance(unit, IngredientUnit) else None,
        food if isinstance(food, IngredientFood) else None,
    )


def calculate_recipe_cost(recipe: Recipe) -> RecipeCostSummary:
    """Estimates a recipe's total cost and cost per serving from its ingredients' food prices."""

    total_cost_pence = 0.0
    priced_count = 0
    unpriced_count = 0
    ingredient_costs: list[RecipeIngredientCost] = []

    for ingredient in recipe.recipe_ingredient:
        cost_pence = calculate_ingredient_cost_pence(ingredient)
        ingredient_costs.append(RecipeIngredientCost(reference_id=str(ingredient.reference_id), cost_pence=cost_pence))

        if cost_pence is None:
            unpriced_count += 1
        else:
            total_cost_pence += cost_pence
            priced_count += 1

    servings = recipe.recipe_servings or 0
    cost_per_serving_pence = (total_cost_pence / servings) if servings > 0 else None

    return RecipeCostSummary(
        total_cost_pence=total_cost_pence,
        cost_per_serving_pence=cost_per_serving_pence,
        priced_ingredient_count=priced_count,
        unpriced_ingredient_count=unpriced_count,
        ingredient_costs=ingredient_costs,
    )
