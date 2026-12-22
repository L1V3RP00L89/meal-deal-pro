from datetime import date
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

import pytest

from mealie.schema.meal_plan.new_meal import PlanEntryType
from mealie.schema.meal_plan.plan_generation import MealPlanCriteria
from mealie.schema.openai.meal_plan import OpenAIMealPlan, OpenAIMealPlanEntry
from mealie.services.household_services.mealplan_ai_service import MealPlanAIService

MON, TUE = date(2026, 12, 21), date(2026, 12, 22)


def _candidate(ref: int, name: str, calories: float | None, protein: float | None, cost: float | None):
    recipe = SimpleNamespace(id=uuid4(), slug=name.lower().replace(" ", "-"), name=name)
    return SimpleNamespace(
        ref=ref,
        recipe=recipe,
        calories=calories,
        protein_g=protein,
        cost_pence=cost,
        to_row=lambda: {"ref": ref, "name": name},
    )


def _plan(*entries: tuple[date, int]) -> OpenAIMealPlan:
    return OpenAIMealPlan(
        entries=[OpenAIMealPlanEntry(date=d.isoformat(), entry_type="dinner", recipe_ref=r) for d, r in entries],
        rationale="because",
    )


def _service(monkeypatch, candidates: list, answers: list[OpenAIMealPlan]) -> tuple[MealPlanAIService, AsyncMock]:
    ai = MagicMock()
    ai.get_response = AsyncMock(side_effect=answers)
    service = MealPlanAIService(MagicMock(), lambda _id: None, ai=ai)  # type: ignore[arg-type]
    monkeypatch.setattr(service, "_load_candidates", lambda warnings: {c.ref: c for c in candidates})
    monkeypatch.setattr(service, "_allowed_ids", lambda day, entry_type: None)
    return service, ai.get_response


def _criteria(**kwargs) -> MealPlanCriteria:
    return MealPlanCriteria(start_date=MON, end_date=TUE, **kwargs)


@pytest.mark.asyncio
async def test_valid_plan_has_recomputed_totals_and_no_violations(monkeypatch):
    candidates = [_candidate(1, "Chilli", 700, 40, 500), _candidate(2, "Curry", 800, 45, 600)]
    service, _ = _service(monkeypatch, candidates, [_plan((MON, 1), (TUE, 2))])

    plan = await service.generate(_criteria(daily_calories_target=750, budget_pounds=15), [])

    assert plan.violations == []
    assert [e.recipe_name for e in plan.entries] == ["Chilli", "Curry"]
    assert plan.total_cost_pence == 1100
    assert [d.calories for d in plan.days] == [700, 800]


@pytest.mark.asyncio
async def test_violations_trigger_one_retry_with_feedback(monkeypatch):
    candidates = [_candidate(1, "Chilli", 700, 40, 500), _candidate(2, "Salad", 200, 5, 100)]
    bad = _plan((MON, 2), (TUE, 1))  # Monday salad is 200 kcal, far from the 700 target
    good = _plan((MON, 1), (TUE, 1))
    service, get_response = _service(monkeypatch, candidates, [bad, good])

    plan = await service.generate(_criteria(daily_calories_target=700, max_repeats=2), [])

    assert get_response.await_count == 2
    assert "Monday is 200 kcal" in get_response.await_args_list[1].args[1]
    assert plan.violations == []
    assert [e.recipe_name for e in plan.entries] == ["Chilli", "Chilli"]


@pytest.mark.asyncio
async def test_bad_ref_repeat_and_missing_slot_are_reported(monkeypatch):
    candidates = [_candidate(1, "Chilli", 700, 40, 500)]
    answer = _plan((MON, 99))  # unknown ref, and Tuesday is never filled
    service, _ = _service(monkeypatch, candidates, [answer, answer])

    plan = await service.generate(_criteria(), [])

    assert any("ref 99" in v for v in plan.violations)
    assert any("has no meal" in v for v in plan.violations)


@pytest.mark.asyncio
async def test_repeat_limit_and_budget_are_enforced(monkeypatch):
    candidates = [_candidate(1, "Chilli", 700, 40, 900)]
    answer = _plan((MON, 1), (TUE, 1))
    service, _ = _service(monkeypatch, candidates, [answer, answer])

    plan = await service.generate(_criteria(max_repeats=1, budget_pounds=10), [])

    assert any("used 2 times" in v for v in plan.violations)
    assert any("budget" in v for v in plan.violations)


@pytest.mark.asyncio
async def test_filled_slots_are_skipped(monkeypatch):
    candidates = [_candidate(1, "Chilli", 700, 40, 500)]
    existing = [SimpleNamespace(date=MON, entry_type=PlanEntryType.dinner, recipe_id=None, recipe=None, title="out")]
    service, get_response = _service(monkeypatch, candidates, [_plan((TUE, 1))])

    plan = await service.generate(_criteria(), existing)  # type: ignore[arg-type]

    assert plan.skipped_slots == 1
    assert plan.violations == []
    assert [e.date for e in plan.entries] == [TUE]
    assert '"2026-12-21"' in get_response.await_args.args[1]  # listed as already filled, not open


@pytest.mark.asyncio
async def test_recipes_without_nutrition_are_dropped_when_goals_are_set(monkeypatch):
    candidates = [_candidate(1, "Chilli", 700, 40, 500), _candidate(2, "Mystery", None, None, None)]
    service, _ = _service(monkeypatch, candidates, [_plan((MON, 1), (TUE, 1))])

    plan = await service.generate(_criteria(daily_calories_target=700, max_repeats=2), [])

    assert any("without nutrition data" in w for w in plan.warnings)
    assert plan.violations == []
