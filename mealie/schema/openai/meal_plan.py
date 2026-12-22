from pydantic import Field

from ._base import OpenAIBase


class OpenAIMealPlanEntry(OpenAIBase):
    date: str = Field(..., description="The day, formatted YYYY-MM-DD")
    entry_type: str = Field(..., description="The meal slot, exactly as listed in the request, e.g. dinner")
    recipe_ref: int = Field(..., description="The ref number of a recipe from the candidate list")
    note: str | None = Field(None, description="Optional short note, e.g. 'leftovers from Monday'")


class OpenAIMealPlan(OpenAIBase):
    entries: list[OpenAIMealPlanEntry]
    rationale: str = Field(..., description="Two or three sentences on how the plan meets the criteria")
