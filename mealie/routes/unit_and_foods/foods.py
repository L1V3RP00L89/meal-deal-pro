from functools import cached_property

from fastapi import APIRouter, Depends, HTTPException
from pydantic import UUID4

from mealie.routes._base.base_controllers import BaseUserController
from mealie.routes._base.controller import controller
from mealie.routes._base.mixins import HttpRepo
from mealie.routes._base.routers import MealieCrudRoute
from mealie.schema import mapper
from mealie.schema.recipe.food_ai import (
    FoodAIFillRequest,
    FoodNutritionFillResult,
    FoodPriceFillResult,
)
from mealie.schema.recipe.recipe_ingredient import (
    CreateIngredientFood,
    IngredientFood,
    IngredientFoodPagination,
    MergeFood,
    SaveIngredientFood,
)
from mealie.schema.response.pagination import PaginationQuery
from mealie.schema.response.responses import ErrorResponse, SuccessResponse
from mealie.services.household_services.food_data_ai_service import FoodDataAIService
from mealie.services.openai.openai import OpenAINotEnabledException

router = APIRouter(prefix="/foods", tags=["Recipes: Foods"], route_class=MealieCrudRoute)


@controller(router)
class IngredientFoodsController(BaseUserController):
    @cached_property
    def repo(self):
        return self.repos.ingredient_foods

    @cached_property
    def mixins(self):
        return HttpRepo[SaveIngredientFood, IngredientFood, CreateIngredientFood](
            self.repo,
            self.logger,
            self.registered_exceptions,
        )

    @router.get("", response_model=IngredientFoodPagination)
    def get_all(self, q: PaginationQuery = Depends(PaginationQuery), search: str | None = None):
        response = self.repo.page_all(
            pagination=q,
            override=IngredientFood,
            search=search,
        )

        response.set_pagination_guides(router.url_path_for("get_all"), q.model_dump())
        return response

    @router.post("", response_model=IngredientFood, status_code=201)
    def create_one(self, data: CreateIngredientFood):
        self.checks.can_organize()
        save_data = mapper.cast(data, SaveIngredientFood, group_id=self.group_id)
        return self.mixins.create_one(save_data)

    @router.put("/merge", response_model=SuccessResponse)
    def merge_one(self, data: MergeFood):
        self.checks.can_organize()
        try:
            self.repo.merge(data.from_food, data.to_food)
            return SuccessResponse.respond("Successfully merged foods")
        except Exception as e:
            self.logger.error(e)
            raise HTTPException(500, "Failed to merge foods") from e

    def _ai_fill_service(self) -> FoodDataAIService:
        self.checks.can_organize()
        settings = self.repos.group_ai_provider_settings.get_one(self.group_id)
        if not (settings and settings.ai_enabled):
            raise HTTPException(400, ErrorResponse.respond(message="No AI provider is configured for this group"))
        return FoodDataAIService(self.repos)

    @router.post("/ai-fill/prices", response_model=FoodPriceFillResult)
    async def ai_fill_prices(self, data: FoodAIFillRequest):
        """Suggest Aldi UK prices for foods using Claude. Returns suggestions only; nothing is saved."""
        service = self._ai_fill_service()
        try:
            return await service.suggest_prices(data.food_ids)
        except OpenAINotEnabledException as e:
            raise HTTPException(400, ErrorResponse.respond(message=e.message)) from e

    @router.post("/ai-fill/nutrition", response_model=FoodNutritionFillResult)
    async def ai_fill_nutrition(self, data: FoodAIFillRequest):
        """Suggest per-100g nutrition for foods using Claude. Returns suggestions only; nothing is saved."""
        service = self._ai_fill_service()
        try:
            return await service.suggest_nutrition(data.food_ids)
        except OpenAINotEnabledException as e:
            raise HTTPException(400, ErrorResponse.respond(message=e.message)) from e

    @router.get("/{item_id}", response_model=IngredientFood)
    def get_one(self, item_id: UUID4):
        return self.mixins.get_one(item_id)

    @router.put("/{item_id}", response_model=IngredientFood)
    def update_one(self, item_id: UUID4, data: CreateIngredientFood):
        self.checks.can_organize()
        data = mapper.cast(data, SaveIngredientFood, group_id=self.group_id)
        return self.mixins.update_one(data, item_id)

    @router.delete("/{item_id}", response_model=IngredientFood)
    def delete_one(self, item_id: UUID4):
        self.checks.can_organize()
        return self.mixins.delete_one(item_id)
