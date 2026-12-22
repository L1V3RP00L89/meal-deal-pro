import { BaseCRUDAPI } from "../base/base-clients";
import { route } from "../base";
import type {
  CreatePlanEntry,
  CreateRandomEntry,
  GeneratedMealPlan,
  MealPlanCriteria,
  MealPlanCostSummary,
  ReadPlanEntry,
  UpdatePlanEntry,
} from "~/lib/api/types/meal-plan";

const prefix = "/api";

const routes = {
  mealplan: `${prefix}/households/mealplans`,
  random: `${prefix}/households/mealplans/random`,
  cost: `${prefix}/households/mealplans/cost`,
  generate: `${prefix}/households/mealplans/generate`,
  mealplanId: (id: string | number) => `${prefix}/households/mealplans/${id}`,
};

export class MealPlanAPI extends BaseCRUDAPI<CreatePlanEntry, ReadPlanEntry, UpdatePlanEntry> {
  baseRoute = routes.mealplan;
  itemRoute = routes.mealplanId;

  async setRandom(payload: CreateRandomEntry) {
    return await this.requests.post<ReadPlanEntry>(routes.random, payload);
  }

  // Preview only: nothing is saved until the entries are created through createOne
  async generate(criteria: MealPlanCriteria) {
    return await this.requests.post<GeneratedMealPlan>(routes.generate, criteria);
  }

  async getCost(startDate: string, endDate: string) {
    return await this.requests.get<MealPlanCostSummary>(
      route(routes.cost, { start_date: startDate, end_date: endDate }),
    );
  }
}
