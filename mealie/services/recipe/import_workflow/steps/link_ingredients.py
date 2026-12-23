from uuid import UUID

from mealie.core.root_logger import get_logger
from mealie.schema.recipe.recipe_ingredient import ParsedIngredient, RecipeIngredient
from mealie.services.parser_services.openai.parser import OpenAIParser

from ..base import WorkflowStep
from ..context import WorkflowContext

logger = get_logger()


def link_ingredient(original: RecipeIngredient, parsed: ParsedIngredient) -> RecipeIngredient | None:
    """
    Returns a structured version of `original`, or None if it should stay as plain text.

    Only ingredients whose food already exists in the group are linked, because a food is what
    nutrition and cost hang off. Nothing is created here: an unknown food or unit leaves the
    line exactly as written so the user can review it in the parser, instead of the import
    quietly filling their food database with the model's guesses.
    """

    parsed_ingredient = parsed.ingredient
    food = parsed_ingredient.food
    unit = parsed_ingredient.unit

    if not (food and getattr(food, "id", None)):
        return None

    # a unit the group doesn't have would be dropped on save, taking part of the line with it
    if unit and not getattr(unit, "id", None):
        return None

    return RecipeIngredient(
        title=original.title,
        original_text=original.note,
        quantity=parsed_ingredient.quantity,
        unit=unit,
        food=food,
        note=parsed_ingredient.note,
        substitutions=parsed_ingredient.substitutions,
    )


class LinkIngredientsStep(WorkflowStep):
    """
    Turns the draft recipe's plain-text ingredients into structured ones linked to the group's
    existing foods and units, so nutrition and cost work on an imported recipe straight away.

    Optional: if it fails, or an ingredient can't be matched, the ingredient stays as text.
    """

    name = "link-ingredients"
    progress_key = "recipe.create-progress.linking-ingredients"
    required = False

    def should_run(self, ctx: WorkflowContext) -> bool:
        recipe = ctx.draft_recipe
        return bool(recipe and any(i.note for i in recipe.recipe_ingredient)) and isinstance(ctx.repos.group_id, UUID)

    async def run(self, ctx: WorkflowContext) -> None:
        recipe = ctx.draft_recipe
        group_id = ctx.repos.group_id
        if not recipe or not isinstance(group_id, UUID):
            return

        lines = [(index, ingredient) for index, ingredient in enumerate(recipe.recipe_ingredient) if ingredient.note]
        parser = OpenAIParser(group_id, ctx.repos.session, ctx.translator)
        parsed = await parser.parse([ingredient.note or "" for _, ingredient in lines])

        linked = 0
        for (index, original), result in zip(lines, parsed, strict=True):
            structured = link_ingredient(original, result)
            if structured:
                structured.reference_id = original.reference_id
                recipe.recipe_ingredient[index] = structured
                linked += 1

        logger.debug(f"Linked {linked} of {len(lines)} imported ingredients to existing foods")
