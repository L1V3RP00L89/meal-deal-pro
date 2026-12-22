import json
import random
from collections.abc import Callable
from datetime import date, timedelta
from uuid import UUID

from mealie.repos.repository_factory import AllRepositories
from mealie.schema.meal_plan.new_meal import PlanEntryType, ReadPlanEntry
from mealie.schema.meal_plan.plan_generation import (
    GeneratedMealDay,
    GeneratedMealEntry,
    GeneratedMealPlan,
    MealPlanCriteria,
)
from mealie.schema.meal_plan.plan_rules import PlanRulesDay
from mealie.schema.openai.meal_plan import OpenAIMealPlan
from mealie.schema.recipe.recipe import Recipe
from mealie.schema.response.pagination import PaginationQuery
from mealie.services.openai import OpenAIService
from mealie.services.query_filter.builder import QueryFilterBuilder
from mealie.services.recipe.recipe_cost_service import calculate_recipe_cost
from mealie.services.recipe.recipe_nutrition_service import calculate_recipe_nutrition

MAX_CANDIDATES = 150

SYSTEM_PROMPT = """\
You plan weekly meals for a household using ONLY the candidate recipes provided. Each candidate has a ref \
number; answer with ref numbers, never invent recipes.

Rules:
- Fill every requested slot (each day in the range x each meal type) that is listed as open. One recipe per slot.
- Respect the exclusions (check each candidate's foods and name) and, where possible, the preferences.
- Per-person calories and protein for a day are the SUM of the per-serving figures of that day's meals. Aim for \
the daily calorie target within its tolerance, and meet the minimum protein.
- The plan's total cost is the sum of each chosen recipe's cost over the whole range. Stay within the budget.
- Do not use any recipe more than the allowed number of times. Vary cuisines and main ingredients across the week.
- Prefer candidates that have nutrition and cost data; a null value means the data is missing.
- Weekday cooking time matters: favour quicker recipes (minutes) Monday to Friday unless told otherwise.
- Slots marked as already filled are fixed; take them into account in the daily totals but do not output them."""


def _pounds(pence: float) -> str:
    return f"£{pence / 100:.2f}"


class _Candidate:
    def __init__(self, ref: int, recipe: Recipe) -> None:
        self.ref = ref
        self.recipe = recipe

        per_serving = calculate_recipe_nutrition(recipe).per_serving
        self.calories = per_serving.calories if per_serving and per_serving.calories > 0 else None
        self.protein_g = per_serving.protein_g if per_serving and self.calories is not None else None

        cost = calculate_recipe_cost(recipe)
        self.cost_pence = cost.total_cost_pence if cost.priced_ingredient_count > 0 else None

    def to_row(self) -> dict:
        recipe = self.recipe
        foods = []
        for ingredient in recipe.recipe_ingredient:
            name = getattr(ingredient.food, "name", None)
            if name and name not in foods:
                foods.append(name)
        tags = [t.name for t in (recipe.tags or [])][:4] + [c.name for c in (recipe.recipe_category or [])][:2]
        minutes = round(recipe.total_time_seconds / 60) if recipe.total_time_seconds else None
        return {
            "ref": self.ref,
            "name": recipe.name,
            "kcal_per_serving": round(self.calories) if self.calories is not None else None,
            "protein_g_per_serving": round(self.protein_g) if self.protein_g is not None else None,
            "cost_gbp": round(self.cost_pence / 100, 2) if self.cost_pence is not None else None,
            "minutes": minutes,
            "tags": tags,
            "foods": foods[:14],
        }


class MealPlanAIService:
    def __init__(
        self,
        repos: AllRepositories,
        get_recipe: Callable[[UUID], Recipe],
        ai: OpenAIService | None = None,
    ) -> None:
        self.repos = repos
        self.get_recipe = get_recipe
        self.ai = ai or OpenAIService(repos)
        self._allowed_cache: dict[tuple[PlanRulesDay, PlanEntryType], set[UUID] | None] = {}

    # ------------------------------------------------------------------ candidates / rules

    def _load_candidates(self, warnings: list[str]) -> dict[int, _Candidate]:
        summaries = self.repos.recipes.page_all(PaginationQuery(page=1, per_page=-1)).items
        ids = [s.id for s in summaries if s.id]
        if len(ids) > MAX_CANDIDATES:
            warnings.append(f"Only a random {MAX_CANDIDATES} of your {len(ids)} recipes were considered.")
            ids = random.sample(ids, MAX_CANDIDATES)  # noqa: S311

        candidates: dict[int, _Candidate] = {}
        for ref, recipe_id in enumerate(ids, start=1):
            candidates[ref] = _Candidate(ref, self.get_recipe(recipe_id))
        return candidates

    def _allowed_ids(self, day: date, entry_type: PlanEntryType) -> set[UUID] | None:
        """Recipe ids allowed by the household's meal plan rules for this slot, or None if unrestricted."""
        key = (PlanRulesDay.from_date(day), entry_type)
        if key not in self._allowed_cache:
            rules = self.repos.group_meal_plan_rules.get_rules(key[0], entry_type.value)  # type: ignore[arg-type]
            qf = QueryFilterBuilder.combine_filters(*[r.query_filter_string for r in rules])
            if not qf:
                self._allowed_cache[key] = None
            else:
                page = self.repos.recipes.page_all(PaginationQuery(page=1, per_page=-1, query_filter=qf))
                self._allowed_cache[key] = {s.id for s in page.items if s.id}
        return self._allowed_cache[key]

    # ------------------------------------------------------------------ message / verification

    @staticmethod
    def _slots(
        criteria: MealPlanCriteria, existing: list[ReadPlanEntry]
    ) -> tuple[list[tuple[date, PlanEntryType]], int]:
        filled = {(e.date, e.entry_type) for e in existing}
        open_slots: list[tuple[date, PlanEntryType]] = []
        skipped = 0
        day = criteria.start_date
        while day <= criteria.end_date:
            for entry_type in criteria.entry_types:
                if (day, entry_type) in filled:
                    skipped += 1
                else:
                    open_slots.append((day, entry_type))
            day += timedelta(days=1)
        return open_slots, skipped

    def _build_message(
        self,
        criteria: MealPlanCriteria,
        candidates: dict[int, _Candidate],
        open_slots: list[tuple[date, PlanEntryType]],
        existing: list[ReadPlanEntry],
    ) -> str:
        fixed = [
            {
                "date": e.date.isoformat(),
                "entry_type": e.entry_type.value,
                "recipe": e.recipe.name if e.recipe else e.title,
            }
            for e in existing
        ]
        brief = {
            "open_slots": [
                {"date": d.isoformat(), "weekday": d.strftime("%A"), "entry_type": t.value} for d, t in open_slots
            ],
            "already_filled_slots": fixed,
            "daily_calories_target": criteria.daily_calories_target,
            "calories_tolerance_pct": criteria.calories_tolerance_pct,
            "daily_protein_min_g": criteria.daily_protein_min_g,
            "total_budget_gbp": criteria.budget_pounds,
            "max_uses_per_recipe": criteria.max_repeats,
            "exclusions": criteria.exclusions or None,
            "preferences": criteria.preferences or None,
        }
        return (
            "Plan request:\n"
            + json.dumps(brief, separators=(",", ":"))
            + "\n\nCandidate recipes:\n"
            + json.dumps([c.to_row() for c in candidates.values()], separators=(",", ":"))
        )

    def _assemble(
        self,
        criteria: MealPlanCriteria,
        answer: OpenAIMealPlan,
        candidates: dict[int, _Candidate],
        open_slots: list[tuple[date, PlanEntryType]],
        existing: list[ReadPlanEntry],
    ) -> tuple[GeneratedMealPlan, list[str]]:
        """Turns the model's answer into a plan with recomputed numbers, plus the hard-criteria violations."""
        violations: list[str] = []
        plan = GeneratedMealPlan(rationale=answer.rationale)
        slots = set(open_slots)
        seen: set[tuple[date, PlanEntryType]] = set()
        uses: dict[int, int] = {}

        for item in answer.entries:
            try:
                day = date.fromisoformat(item.date)
                entry_type = PlanEntryType(item.entry_type)
            except ValueError:
                violations.append(f"Entry '{item.date} {item.entry_type}' is not a valid date or meal type.")
                continue
            candidate = candidates.get(item.recipe_ref)
            if candidate is None:
                violations.append(f"Recipe ref {item.recipe_ref} does not exist.")
                continue
            if (day, entry_type) not in slots:
                violations.append(f"{day} {entry_type.value} is not an open slot.")
                continue
            if (day, entry_type) in seen:
                violations.append(f"{day} {entry_type.value} was filled more than once.")
                continue
            allowed = self._allowed_ids(day, entry_type)
            if allowed is not None and candidate.recipe.id not in allowed:
                violations.append(f"'{candidate.recipe.name}' breaks a meal plan rule for {day:%A} {entry_type.value}.")
                continue

            seen.add((day, entry_type))
            uses[item.recipe_ref] = uses.get(item.recipe_ref, 0) + 1
            assert candidate.recipe.id and candidate.recipe.slug  # noqa: S101
            plan.entries.append(
                GeneratedMealEntry(
                    date=day,
                    entry_type=entry_type,
                    recipe_id=candidate.recipe.id,
                    recipe_name=candidate.recipe.name or "",
                    recipe_slug=candidate.recipe.slug,
                    note=item.note,
                    calories=candidate.calories,
                    protein_g=candidate.protein_g,
                    cost_pence=candidate.cost_pence,
                )
            )

        for ref, count in uses.items():
            if count > criteria.max_repeats:
                violations.append(
                    f"'{candidates[ref].recipe.name}' is used {count} times (max {criteria.max_repeats})."
                )
        for day, entry_type in sorted(slots - seen):
            violations.append(f"{day} {entry_type.value} has no meal.")

        plan.entries.sort(key=lambda e: (e.date, e.entry_type.value))
        self._add_totals(plan, criteria, existing, violations)
        return plan, violations

    def _add_totals(
        self, plan: GeneratedMealPlan, criteria: MealPlanCriteria, existing: list[ReadPlanEntry], violations: list[str]
    ) -> None:
        days: dict[date, GeneratedMealDay] = {}

        def day_for(d: date) -> GeneratedMealDay:
            return days.setdefault(d, GeneratedMealDay(date=d))

        for entry in plan.entries:
            day = day_for(entry.date)
            if entry.calories is None:
                day.nutrition_incomplete = True
            day.calories += entry.calories or 0
            day.protein_g += entry.protein_g or 0
            day.cost_pence += entry.cost_pence or 0

        for entry in existing:
            if not entry.recipe_id:
                continue
            candidate = _Candidate(0, self.get_recipe(entry.recipe_id))
            day = day_for(entry.date)
            if candidate.calories is None:
                day.nutrition_incomplete = True
            day.calories += candidate.calories or 0
            day.protein_g += candidate.protein_g or 0
            day.cost_pence += candidate.cost_pence or 0

        plan.days = sorted(days.values(), key=lambda d: d.date)
        plan.total_cost_pence = sum(d.cost_pence for d in plan.days)

        unpriced = [e.recipe_name for e in plan.entries if e.cost_pence is None]
        if unpriced:
            plan.warnings.append(f"No price data for: {', '.join(sorted(set(unpriced)))}. The cost is understated.")

        # Per-day nutrition checks only count days the plan actually filled
        filled_days = {e.date for e in plan.entries}
        for day in plan.days:
            if day.date not in filled_days:
                continue
            if day.nutrition_incomplete:
                plan.warnings.append(f"{day.date:%A}: some recipes have no nutrition data, so totals are understated.")
                continue
            if criteria.daily_calories_target:
                low = criteria.daily_calories_target * (1 - criteria.calories_tolerance_pct / 100)
                high = criteria.daily_calories_target * (1 + criteria.calories_tolerance_pct / 100)
                if not low <= day.calories <= high:
                    violations.append(
                        f"{day.date:%A} is {day.calories:.0f} kcal; the target is {low:.0f}-{high:.0f} kcal."
                    )
            if criteria.daily_protein_min_g and day.protein_g < criteria.daily_protein_min_g:
                violations.append(
                    f"{day.date:%A} has {day.protein_g:.0f} g protein; "
                    f"the minimum is {criteria.daily_protein_min_g:.0f} g."
                )

        if criteria.budget_pounds and plan.total_cost_pence > criteria.budget_pounds * 100:
            violations.append(
                f"The plan costs {_pounds(plan.total_cost_pence)}; the budget is £{criteria.budget_pounds:.2f}."
            )

    # ------------------------------------------------------------------ entry point

    async def generate(self, criteria: MealPlanCriteria, existing: list[ReadPlanEntry]) -> GeneratedMealPlan:
        warnings: list[str] = []
        candidates = self._load_candidates(warnings)

        needs_nutrition = bool(criteria.daily_calories_target or criteria.daily_protein_min_g)
        if needs_nutrition:
            before = len(candidates)
            candidates = {r: c for r, c in candidates.items() if c.calories is not None}
            if before != len(candidates):
                warnings.append(f"{before - len(candidates)} recipe(s) without nutrition data were left out.")

        open_slots, skipped = self._slots(criteria, existing)
        if not open_slots:
            return GeneratedMealPlan(skipped_slots=skipped, warnings=["Every requested slot already has a meal."])
        if not candidates:
            return GeneratedMealPlan(
                skipped_slots=skipped,
                warnings=warnings,
                violations=[
                    "No usable recipes. Add recipes (with nutrition data if you set calorie or protein goals)."
                ],
            )

        message = self._build_message(criteria, candidates, open_slots, existing)

        plan, violations = GeneratedMealPlan(), []
        for attempt in range(2):
            answer = await self.ai.get_response(SYSTEM_PROMPT, message, response_schema=OpenAIMealPlan)
            if answer is None:
                violations = ["Claude returned no plan."]
                break
            plan, violations = self._assemble(criteria, answer, candidates, open_slots, existing)
            if not violations:
                break
            if attempt == 0:
                message += (
                    "\n\nYour previous plan had these problems:\n- "
                    + "\n- ".join(violations)
                    + "\nPrevious plan:\n"
                    + answer.model_dump_json()
                    + "\nReturn a corrected, complete plan that fixes all of them."
                )

        plan.violations = violations
        plan.warnings = warnings + plan.warnings
        plan.skipped_slots = skipped
        return plan
