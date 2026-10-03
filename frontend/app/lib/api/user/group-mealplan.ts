import { BaseCRUDAPI } from "../base/base-clients";
import { route } from "../base";
import type {
  CreatePlanEntry,
  CreateRandomEntry,
  MealPlanCostSummary,
  ReadPlanEntry,
  UpdatePlanEntry,
} from "~/lib/api/types/meal-plan";

const prefix = "/api";

const routes = {
  mealplan: `${prefix}/households/mealplans`,
  random: `${prefix}/households/mealplans/random`,
  cost: `${prefix}/households/mealplans/cost`,
  mealplanId: (id: string | number) => `${prefix}/households/mealplans/${id}`,
};

export class MealPlanAPI extends BaseCRUDAPI<CreatePlanEntry, ReadPlanEntry, UpdatePlanEntry> {
  baseRoute = routes.mealplan;
  itemRoute = routes.mealplanId;

  async setRandom(payload: CreateRandomEntry) {
    return await this.requests.post<ReadPlanEntry>(routes.random, payload);
  }

  async getCost(startDate: string, endDate: string) {
    return await this.requests.get<MealPlanCostSummary>(
      route(routes.cost, { start_date: startDate, end_date: endDate }),
    );
  }
}
