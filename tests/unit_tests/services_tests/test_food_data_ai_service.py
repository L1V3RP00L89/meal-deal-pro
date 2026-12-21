from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

import pytest

from mealie.schema.openai.food_data import (
    OpenAIFoodNutrition,
    OpenAIFoodNutritionList,
    OpenAIFoodPrice,
    OpenAIFoodPrices,
)
from mealie.services.household_services import food_data_ai_service
from mealie.services.household_services.food_data_ai_service import FoodDataAIService


def _make_service(monkeypatch, foods: dict, response) -> tuple[FoodDataAIService, AsyncMock]:
    repos = MagicMock()
    repos.ingredient_foods.get_one.side_effect = lambda food_id: foods.get(food_id)
    repos.ingredient_units.page_all.return_value = SimpleNamespace(items=[SimpleNamespace(name="g")])

    ai = MagicMock()
    ai.get_response_with_web_search = AsyncMock(return_value=response)
    monkeypatch.setattr(food_data_ai_service, "OpenAIService", lambda _repos: ai)
    return FoodDataAIService(repos), ai.get_response_with_web_search


@pytest.mark.asyncio
async def test_suggest_prices_matches_names_and_reports_unfound(monkeypatch):
    flour_id, sugar_id, salt_id = uuid4(), uuid4(), uuid4()
    foods = {
        flour_id: SimpleNamespace(id=flour_id, name="Plain flour"),
        sugar_id: SimpleNamespace(id=sugar_id, name="Caster sugar"),
        salt_id: SimpleNamespace(id=salt_id, name="Sea salt"),
    }
    response = OpenAIFoodPrices(
        foods=[
            OpenAIFoodPrice(name="plain  flour", found=True, price_pounds=0.7, quantity=1500, unit="g"),
            OpenAIFoodPrice(name="Caster sugar", found=False),
            OpenAIFoodPrice(name="Not asked for", found=True, price_pounds=1, quantity=1, unit="g"),
        ]
    )
    service, search = _make_service(monkeypatch, foods, response)

    result = await service.suggest_prices([flour_id, sugar_id, salt_id])

    assert [s.food_id for s in result.suggestions] == [flour_id]
    assert result.suggestions[0].price_pounds == 0.7
    assert sorted(result.not_found) == ["Caster sugar", "Sea salt"]  # unfound + never answered
    assert search.call_args.kwargs["allowed_domains"] == ["aldi.co.uk"]


@pytest.mark.asyncio
async def test_suggest_nutrition_skips_foods_without_calories(monkeypatch):
    flour_id, oil_id = uuid4(), uuid4()
    foods = {
        flour_id: SimpleNamespace(id=flour_id, name="Plain flour"),
        oil_id: SimpleNamespace(id=oil_id, name="Olive oil"),
    }
    response = OpenAIFoodNutritionList(
        foods=[
            OpenAIFoodNutrition(name="Plain flour", found=True, calories_kcal=381, protein_g=9.1, source="aldi"),
            OpenAIFoodNutrition(name="Olive oil", found=True, calories_kcal=None, source="estimate"),
        ]
    )
    service, _ = _make_service(monkeypatch, foods, response)

    result = await service.suggest_nutrition([flour_id, oil_id])

    assert len(result.suggestions) == 1
    assert result.suggestions[0].calories_kcal == 381
    assert result.suggestions[0].source == "aldi"
    assert result.not_found == ["Olive oil"]
