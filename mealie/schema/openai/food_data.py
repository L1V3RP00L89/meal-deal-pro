from typing import Literal

from pydantic import Field

from ._base import OpenAIBase


class OpenAIFoodPrice(OpenAIBase):
    name: str = Field(..., description="The food name, copied exactly as given in the request")
    found: bool = Field(..., description="False if no suitable product could be found")
    price_pounds: float | None = Field(None, description="Shelf price of the product in pounds (GBP), no promotions")
    quantity: float | None = Field(None, description="Pack size as a number, e.g. 1500 for a 1.5 kg pack")
    unit: str | None = Field(None, description="Unit of the pack size, chosen from the allowed unit names")
    product: str | None = Field(None, description="Product name and brand as listed by the shop")
    note: str | None = Field(None, description="Short caveat, e.g. when the product choice was a guess")


class OpenAIFoodPrices(OpenAIBase):
    foods: list[OpenAIFoodPrice]


class OpenAIFoodNutrition(OpenAIBase):
    name: str = Field(..., description="The food name, copied exactly as given in the request")
    found: bool = Field(..., description="False if no trustworthy values could be found")
    calories_kcal: float | None = Field(None, description="Energy in kcal (not kJ) per 100 g")
    protein_g: float | None = Field(None, description="Protein in grams per 100 g")
    carbs_g: float | None = Field(None, description="Carbohydrate in grams per 100 g")
    fat_g: float | None = Field(None, description="Fat in grams per 100 g")
    fiber_g: float | None = Field(None, description="Fibre in grams per 100 g")
    sugar_g: float | None = Field(None, description="Sugars in grams per 100 g")
    salt_g: float | None = Field(None, description="Salt in grams per 100 g")
    grams_per_cup: float | None = Field(None, description="Typical grams in one US cup, if sensible for this food")
    grams_per_piece: float | None = Field(None, description="Typical edible grams of one piece/item, if countable")
    source: Literal["aldi", "reference", "estimate"] = Field(
        ..., description="aldi = the retailer's product page; reference = a published food table; estimate = other"
    )
    note: str | None = Field(None, description="Short caveat, e.g. product guess or per-100ml values")


class OpenAIFoodNutritionList(OpenAIBase):
    foods: list[OpenAIFoodNutrition]
