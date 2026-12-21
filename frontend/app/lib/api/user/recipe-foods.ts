import { BaseCRUDAPI } from "../base/base-clients";
import type {
  CreateIngredientFood,
  FoodNutritionFillResult,
  FoodPriceFillResult,
  IngredientFood,
} from "~/lib/api/types/recipe";

const prefix = "/api";

const routes = {
  food: `${prefix}/foods`,
  foodsFood: (tag: string) => `${prefix}/foods/${tag}`,
  merge: `${prefix}/foods/merge`,
  aiFillPrices: `${prefix}/foods/ai-fill/prices`,
  aiFillNutrition: `${prefix}/foods/ai-fill/nutrition`,
};

export class FoodAPI extends BaseCRUDAPI<CreateIngredientFood, IngredientFood> {
  baseRoute: string = routes.food;
  itemRoute = routes.foodsFood;

  merge(fromId: string, toId: string) {
    return this.requests.put<IngredientFood>(routes.merge, { fromFood: fromId, toFood: toId });
  }

  // Suggestions only: nothing is saved until the user reviews and saves in the bulk editors
  aiFillPrices(foodIds: string[]) {
    return this.requests.post<FoodPriceFillResult>(routes.aiFillPrices, { foodIds });
  }

  aiFillNutrition(foodIds: string[]) {
    return this.requests.post<FoodNutritionFillResult>(routes.aiFillNutrition, { foodIds });
  }
}
