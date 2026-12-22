export type PlanEntryType = "breakfast" | "lunch" | "dinner" | "side" | "snack" | "drink" | "dessert";
export type PlanRulesDay = "monday" | "tuesday" | "wednesday" | "thursday" | "friday" | "saturday" | "sunday" | "unset";
export type PlanRulesType = "breakfast" | "lunch" | "dinner" | "side" | "snack" | "drink" | "dessert" | "unset";
export type LogicalOperator = "AND" | "OR";
export type RelationalKeyword = "IS" | "IS NOT" | "IN" | "NOT IN" | "CONTAINS ALL" | "LIKE" | "NOT LIKE";
export type RelationalOperator = "=" | "<>" | ">" | "<" | ">=" | "<=";

export interface _Master_ {
  CreatePlanEntry: CreatePlanEntry;
  CreateRandomEntry: CreateRandomEntry;
  DailyMealPlanCost: DailyMealPlanCost;
  GeneratedMealDay: GeneratedMealDay;
  GeneratedMealEntry: GeneratedMealEntry;
  GeneratedMealPlan: GeneratedMealPlan;
  ListItem: ListItem;
  MealPlanCostSummary: MealPlanCostSummary;
  MealPlanCriteria: MealPlanCriteria;
  MealPlanEntryCost: MealPlanEntryCost;
  PlanRulesCreate: PlanRulesCreate;
  PlanRulesOut: PlanRulesOut;
  PlanRulesSave: PlanRulesSave;
  ReadPlanEntry: ReadPlanEntry;
  SavePlanEntry: SavePlanEntry;
  ShoppingListIn: ShoppingListIn;
  ShoppingListOut: ShoppingListOut;
  UpdatePlanEntry: UpdatePlanEntry;
  RecipeSummary: RecipeSummary;
  QueryFilterJSON: QueryFilterJSON;
}
export interface CreatePlanEntry {
  date: string;
  entryType?: PlanEntryType;
  title?: string;
  text?: string;
  recipeId?: string | null;
}
export interface CreateRandomEntry {
  date: string;
  entryType?: PlanEntryType;
}
export interface DailyMealPlanCost {
  date: string;
  totalCostPence?: number;
  entries?: MealPlanEntryCost[];
}
export interface MealPlanEntryCost {
  entryId: number;
  recipeId?: string | null;
  costPence?: number | null;
}
export interface GeneratedMealDay {
  date: string;
  calories?: number;
  proteinG?: number;
  costPence?: number;
  nutritionIncomplete?: boolean;
}
export interface GeneratedMealEntry {
  date: string;
  entryType: PlanEntryType;
  recipeId: string;
  recipeName: string;
  recipeSlug: string;
  note?: string | null;
  calories?: number | null;
  proteinG?: number | null;
  costPence?: number | null;
}
export interface GeneratedMealPlan {
  entries?: GeneratedMealEntry[];
  days?: GeneratedMealDay[];
  totalCostPence?: number;
  rationale?: string;
  violations?: string[];
  warnings?: string[];
  skippedSlots?: number;
}
export interface ListItem {
  title?: string | null;
  text?: string;
  quantity?: number;
  checked?: boolean;
}
export interface MealPlanCostSummary {
  startDate: string;
  endDate: string;
  totalCostPence?: number;
  pricedEntryCount?: number;
  unpricedEntryCount?: number;
  dailyCosts?: DailyMealPlanCost[];
}
export interface MealPlanCriteria {
  startDate: string;
  endDate: string;
  entryTypes?: [PlanEntryType2, ...PlanEntryType2[]];
  dailyCaloriesTarget?: number | null;
  caloriesTolerancePct?: number;
  dailyProteinMinG?: number | null;
  budgetPounds?: number | null;
  maxRepeats?: number;
  exclusions?: string;
  preferences?: string;
}
export interface PlanRulesCreate {
  day?: PlanRulesDay;
  entryType?: PlanRulesType;
  queryFilterString?: string;
}
export interface PlanRulesOut {
  day?: PlanRulesDay;
  entryType?: PlanRulesType;
  queryFilterString?: string;
  groupId: string;
  householdId: string;
  id: string;
  queryFilter?: QueryFilterJSON;
}
export interface QueryFilterJSON {
  parts?: QueryFilterJSONPart[];
}
export interface QueryFilterJSONPart {
  leftParenthesis?: string | null;
  rightParenthesis?: string | null;
  logicalOperator?: LogicalOperator | null;
  attributeName?: string | null;
  relationalOperator?: RelationalKeyword | RelationalOperator | null;
  value?: string | string[] | null;
  [k: string]: unknown;
}
export interface PlanRulesSave {
  day?: PlanRulesDay;
  entryType?: PlanRulesType;
  queryFilterString?: string;
  groupId: string;
  householdId: string;
}
export interface ReadPlanEntry {
  date: string;
  entryType?: PlanEntryType;
  title?: string;
  text?: string;
  recipeId?: string | null;
  id: number;
  groupId: string;
  userId: string;
  householdId: string;
  recipe?: RecipeSummary | null;
}
export interface RecipeSummary {
  id?: string | null;
  userId?: string;
  householdId?: string;
  groupId?: string;
  name?: string | null;
  slug?: string;
  image?: unknown;
  recipeServings?: number;
  recipeYieldQuantity?: number;
  recipeYield?: string | null;
  totalTime?: string | null;
  prepTime?: string | null;
  cookTime?: string | null;
  performTime?: string | null;
  totalTimeSeconds?: number | null;
  prepTimeSeconds?: number | null;
  performTimeSeconds?: number | null;
  description?: string | null;
  recipeCategory?: RecipeCategory[] | null;
  tags?: RecipeTag[] | null;
  tools?: RecipeTool[];
  rating?: number | null;
  orgURL?: string | null;
  dateAdded?: string | null;
  dateUpdated?: string | null;
  createdAt?: string | null;
  updatedAt?: string | null;
  lastMade?: string | null;
}
export interface RecipeCategory {
  id?: string | null;
  groupId?: string | null;
  name: string;
  slug: string;
  recipeCount?: number;
}
export interface RecipeTag {
  id?: string | null;
  groupId?: string | null;
  name: string;
  slug: string;
  recipeCount?: number;
}
export interface RecipeTool {
  id: string;
  groupId?: string | null;
  name: string;
  slug: string;
  recipeCount?: number;
  householdsWithTool?: string[];
}
export interface SavePlanEntry {
  date: string;
  entryType?: PlanEntryType;
  title?: string;
  text?: string;
  recipeId?: string | null;
  groupId: string;
  userId: string;
}
export interface ShoppingListIn {
  name: string;
  group?: string | null;
  items: ListItem[];
}
export interface ShoppingListOut {
  name: string;
  group?: string | null;
  items: ListItem[];
  id: number;
}
export interface UpdatePlanEntry {
  date: string;
  entryType?: PlanEntryType;
  title?: string;
  text?: string;
  recipeId?: string | null;
  id: number;
  groupId: string;
  userId: string;
}
