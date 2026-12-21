import json

from pydantic import UUID4

from mealie.repos.repository_factory import AllRepositories
from mealie.schema.openai.food_data import OpenAIFoodNutritionList, OpenAIFoodPrices
from mealie.schema.recipe.food_ai import (
    FoodNutritionFillResult,
    FoodNutritionSuggestion,
    FoodPriceFillResult,
    FoodPriceSuggestion,
)
from mealie.schema.response.pagination import PaginationQuery
from mealie.services.openai import OpenAIService

SHOP_DOMAINS = ["aldi.co.uk"]

PRICE_PROMPT = """\
You price grocery ingredients for a UK household using the Aldi UK website (aldi.co.uk). Search for each food \
and pick ONE product per food.

Rules:
- Search the plain ingredient ("plain flour", "caster sugar"), not recipe wording.
- Choose the staple, cheapest-per-unit own-brand product that actually is the ingredient (not flavoured or \
prepared). Use the normal shelf price, ignoring "Save x%" promotional prices unless nothing else exists.
- Report the pack size as quantity + unit. Convert kg to g (0.5 kg -> 500 g). Keep litres as litres, millilitres \
as ml, counted items as "each". The unit MUST be one of these existing unit names: {units}.
- Never invent a price. If Aldi has no suitable product, set found to false.
- Mention in note when the product choice was a guess (ambiguous food name).
- Return one entry per requested food, with name copied exactly as given."""

NUTRITION_PROMPT = """\
You provide nutrition data per 100 g for grocery ingredients for a UK household, preferring Aldi UK product \
pages (aldi.co.uk) and falling back to a published reference table (UK McCance and Widdowson / CoFID, or USDA \
FoodData Central).

Rules:
- Search the plain ingredient and pick the own-brand staple product the same way a shopper would.
- Values are per 100 g, in grams except calories (kcal, never kJ). Salt in grams.
- source: "aldi" if read from an Aldi product page, "reference" if from a published food table, "estimate" \
otherwise (explain in note). Never invent numbers; if you have no trustworthy source, set found to false.
- Leave a value null when it is not listed (e.g. fibre missing on a label). Do not guess it.
- grams_per_cup / grams_per_piece are not on retailer pages: fill them only from a reference you trust, and only \
when the food is plausibly measured that way (flour per cup, eggs per piece). Otherwise null.
- If a liquid is only given per 100 ml, report that and say so in note.
- Return one entry per requested food, with name copied exactly as given."""


def _key(name: str) -> str:
    return " ".join(name.lower().split())


class FoodDataAIService:
    def __init__(self, repos: AllRepositories) -> None:
        self.repos = repos
        self.ai = OpenAIService(repos)

    def _load_foods(self, food_ids: list[UUID4]) -> dict[str, tuple[UUID4, str]]:
        """Returns normalised-name -> (id, name) for the requested foods."""
        foods: dict[str, tuple[UUID4, str]] = {}
        for food_id in food_ids:
            food = self.repos.ingredient_foods.get_one(food_id)
            if food:
                foods[_key(food.name)] = (food.id, food.name)
        return foods

    def _unit_names(self) -> list[str]:
        units = self.repos.ingredient_units.page_all(PaginationQuery(page=1, per_page=-1)).items
        return sorted({unit.name for unit in units})

    async def suggest_prices(self, food_ids: list[UUID4]) -> FoodPriceFillResult:
        foods = self._load_foods(food_ids)
        if not foods:
            return FoodPriceFillResult()

        message = "Foods to price:\n" + json.dumps([name for _, name in foods.values()])
        response = await self.ai.get_response_with_web_search(
            PRICE_PROMPT.format(units=", ".join(self._unit_names())),
            message,
            response_schema=OpenAIFoodPrices,
            allowed_domains=SHOP_DOMAINS,
            max_searches=2 * len(foods),
        )

        result = FoodPriceFillResult()
        answered: set[str] = set()
        for item in response.foods if response else []:
            match = foods.get(_key(item.name))
            if not match or _key(item.name) in answered:
                continue
            answered.add(_key(item.name))
            food_id, food_name = match
            if not (item.found and item.price_pounds and item.quantity and item.unit):
                result.not_found.append(food_name)
                continue
            result.suggestions.append(
                FoodPriceSuggestion(
                    food_id=food_id,
                    food_name=food_name,
                    price_pounds=item.price_pounds,
                    quantity=item.quantity,
                    unit=item.unit,
                    product=item.product,
                    note=item.note,
                )
            )

        result.not_found.extend(name for key, (_, name) in foods.items() if key not in answered)
        return result

    async def suggest_nutrition(self, food_ids: list[UUID4]) -> FoodNutritionFillResult:
        foods = self._load_foods(food_ids)
        if not foods:
            return FoodNutritionFillResult()

        message = "Foods to look up:\n" + json.dumps([name for _, name in foods.values()])
        response = await self.ai.get_response_with_web_search(
            NUTRITION_PROMPT,
            message,
            response_schema=OpenAIFoodNutritionList,
            allowed_domains=None,  # reference tables fall outside the shop's domain
            max_searches=3 * len(foods),
        )

        result = FoodNutritionFillResult()
        answered: set[str] = set()
        for item in response.foods if response else []:
            match = foods.get(_key(item.name))
            if not match or _key(item.name) in answered:
                continue
            answered.add(_key(item.name))
            food_id, food_name = match
            if not item.found or item.calories_kcal is None:
                result.not_found.append(food_name)
                continue
            result.suggestions.append(
                FoodNutritionSuggestion(
                    food_id=food_id,
                    food_name=food_name,
                    **item.model_dump(exclude={"name", "found"}),
                )
            )

        result.not_found.extend(name for key, (_, name) in foods.items() if key not in answered)
        return result
