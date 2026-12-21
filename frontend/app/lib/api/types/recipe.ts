export type ExportTypes = "json";
export type RegisteredParser = "nlp" | "brute" | "openai";
export type OrderByNullPosition = "first" | "last";
export type OrderDirection = "asc" | "desc";
export type TimelineEventType = "system" | "info" | "comment";
export type TimelineEventImage = "has image" | "does not have image";

export interface _Master_ {
  AssignCategories: AssignCategories;
  AssignSettings: AssignSettings;
  AssignTags: AssignTags;
  CategoryBase: CategoryBase;
  CategoryIn: CategoryIn;
  CategoryMerge: CategoryMerge;
  CategoryOut: CategoryOut;
  CategorySave: CategorySave;
  CreateIngredientFood: CreateIngredientFood;
  CreateIngredientFoodAlias: CreateIngredientFoodAlias;
  CreateIngredientFoodSubstitution: CreateIngredientFoodSubstitution;
  CreateIngredientUnit: CreateIngredientUnit;
  CreateIngredientUnitAlias: CreateIngredientUnitAlias;
  CreateRecipe: CreateRecipe;
  CreateRecipeBulk: CreateRecipeBulk;
  CreateRecipeByUrlBulk: CreateRecipeByUrlBulk;
  CreateRecipeIngredientSubstitution: CreateRecipeIngredientSubstitution;
  DeleteRecipes: DeleteRecipes;
  ExportBase: ExportBase;
  ExportRecipes: ExportRecipes;
  FoodAIFillRequest: FoodAIFillRequest;
  FoodNutritionFillResult: FoodNutritionFillResult;
  FoodNutritionSuggestion: FoodNutritionSuggestion;
  FoodPriceFillResult: FoodPriceFillResult;
  FoodPriceSuggestion: FoodPriceSuggestion;
  IngredientConfidence: IngredientConfidence;
  IngredientFood: IngredientFood;
  IngredientFoodAlias: IngredientFoodAlias;
  IngredientFoodSubstitution: IngredientFoodSubstitution;
  IngredientFoodSummary: IngredientFoodSummary;
  IngredientReferences: IngredientReferences;
  IngredientRequest: IngredientRequest;
  IngredientUnit: IngredientUnit;
  IngredientUnitAlias: IngredientUnitAlias;
  IngredientsRequest: IngredientsRequest;
  MergeFood: MergeFood;
  MergeUnit: MergeUnit;
  NoteReference: NoteReference;
  Nutrition: Nutrition;
  NutritionValues: NutritionValues;
  ParsedIngredient: ParsedIngredient;
  Recipe: Recipe;
  RecipeAsset: RecipeAsset;
  RecipeCategory: RecipeCategory;
  RecipeCategoryIn: RecipeCategoryIn;
  RecipeCategoryResponse: RecipeCategoryResponse;
  RecipeCommentCreate: RecipeCommentCreate;
  RecipeCommentOut: RecipeCommentOut;
  RecipeCommentSave: RecipeCommentSave;
  RecipeCommentUpdate: RecipeCommentUpdate;
  RecipeCostSummary: RecipeCostSummary;
  RecipeDuplicate: RecipeDuplicate;
  RecipeIn: RecipeIn;
  RecipeIngredient: RecipeIngredient;
  RecipeIngredientBase: RecipeIngredientBase;
  RecipeIngredientCost: RecipeIngredientCost;
  RecipeIngredientNutrition: RecipeIngredientNutrition;
  RecipeIngredientSubstitution: RecipeIngredientSubstitution;
  RecipeLastMade: RecipeLastMade;
  RecipeMissingNutritionIngredient: RecipeMissingNutritionIngredient;
  RecipeNote: RecipeNote;
  RecipeNutritionSummary: RecipeNutritionSummary;
  RecipeSettings: RecipeSettings;
  RecipeShareToken: RecipeShareToken;
  RecipeShareTokenCreate: RecipeShareTokenCreate;
  RecipeShareTokenSave: RecipeShareTokenSave;
  RecipeShareTokenSummary: RecipeShareTokenSummary;
  RecipeSlug: RecipeSlug;
  RecipeStep: RecipeStep;
  RecipeSuggestionQuery: RecipeSuggestionQuery;
  RecipeSuggestionResponse: RecipeSuggestionResponse;
  RecipeSuggestionResponseItem: RecipeSuggestionResponseItem;
  RecipeSuggestionSubstitutedFood: RecipeSuggestionSubstitutedFood;
  RecipeSummary: RecipeSummary;
  RecipeTag: RecipeTag;
  RecipeTagIn: RecipeTagIn;
  RecipeTagResponse: RecipeTagResponse;
  RecipeTimelineEventCreate: RecipeTimelineEventCreate;
  RecipeTimelineEventIn: RecipeTimelineEventIn;
  RecipeTimelineEventOut: RecipeTimelineEventOut;
  RecipeTimelineEventUpdate: RecipeTimelineEventUpdate;
  RecipeTool: RecipeTool;
  RecipeToolCreate: RecipeToolCreate;
  RecipeToolIn: RecipeToolIn;
  RecipeToolOut: RecipeToolOut;
  RecipeToolResponse: RecipeToolResponse;
  RecipeToolSave: RecipeToolSave;
  SaveIngredientFood: SaveIngredientFood;
  SaveIngredientUnit: SaveIngredientUnit;
  ScrapeRecipe: ScrapeRecipe;
  ScrapeRecipeAI: ScrapeRecipeAI;
  ScrapeRecipeBase: ScrapeRecipeBase;
  ScrapeRecipeData: ScrapeRecipeData;
  ScrapeRecipeTest: ScrapeRecipeTest;
  SlugResponse: SlugResponse;
  SubstitutionBase: SubstitutionBase;
  TagBase: TagBase;
  TagIn: TagIn;
  TagMerge: TagMerge;
  TagOut: TagOut;
  TagSave: TagSave;
  UnitFoodBase: UnitFoodBase;
  UpdateImageResponse: UpdateImageResponse;
  UserBase: UserBase;
  MultiPurposeLabelSummary: MultiPurposeLabelSummary;
  RequestQuery: RequestQuery;
}
export interface AssignCategories {
  recipes: string[];
  categories: CategoryBase[];
}
export interface CategoryBase {
  name: string;
  id: string;
  groupId?: string | null;
  slug: string;
}
export interface AssignSettings {
  recipes: string[];
  settings: RecipeSettings;
}
export interface RecipeSettings {
  public?: boolean;
  showNutrition?: boolean;
  showAssets?: boolean;
  landscapeView?: boolean;
  disableComments?: boolean;
  locked?: boolean;
}
export interface AssignTags {
  recipes: string[];
  tags: TagBase[];
}
export interface TagBase {
  name: string;
  id: string;
  groupId?: string | null;
  slug: string;
}
export interface CategoryIn {
  name: string;
}
export interface CategoryMerge {
  fromId: string;
  toId: string;
}
export interface CategoryOut {
  name: string;
  id: string;
  groupId: string;
  slug: string;
  recipeCount?: number;
}
export interface CategorySave {
  name: string;
  groupId: string;
}
export interface CreateIngredientFood {
  id?: string | null;
  name: string;
  pluralName?: string | null;
  description?: string;
  extras?: {
    [k: string]: unknown;
  } | null;
  labelId?: string | null;
  aliases?: CreateIngredientFoodAlias[];
  substitutions?: CreateIngredientFoodSubstitution[];
  householdsWithIngredientFood?: string[];
  pricePence?: number | null;
  priceUnitQuantity?: number | null;
  priceUnitId?: string | null;
  caloriesPer100g?: number | null;
  proteinGPer100g?: number | null;
  carbsGPer100g?: number | null;
  fatGPer100g?: number | null;
  fiberGPer100g?: number | null;
  sugarGPer100g?: number | null;
  saltMgPer100g?: number | null;
  gramsPerCup?: number | null;
  gramsPerPiece?: number | null;
}
export interface CreateIngredientFoodAlias {
  name: string;
}
export interface CreateIngredientFoodSubstitution {
  substituteFoodId?: string | null;
  note?: string | null;
}
export interface CreateIngredientUnit {
  id?: string | null;
  name: string;
  pluralName?: string | null;
  description?: string;
  extras?: {
    [k: string]: unknown;
  } | null;
  fraction?: boolean;
  abbreviation?: string;
  pluralAbbreviation?: string | null;
  useAbbreviation?: boolean;
  aliases?: CreateIngredientUnitAlias[];
  standardQuantity?: number | null;
  standardUnit?: string | null;
}
export interface CreateIngredientUnitAlias {
  name: string;
}
export interface CreateRecipe {
  name: string;
}
export interface CreateRecipeBulk {
  url: string;
  categories?: RecipeCategory[] | null;
  tags?: RecipeTag[] | null;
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
export interface CreateRecipeByUrlBulk {
  imports: CreateRecipeBulk[];
}
export interface CreateRecipeIngredientSubstitution {
  substituteFoodId?: string | null;
  note?: string | null;
}
export interface DeleteRecipes {
  recipes: string[];
}
export interface ExportBase {
  recipes: string[];
}
export interface ExportRecipes {
  recipes: string[];
  exportType?: ExportTypes;
}
export interface FoodAIFillRequest {
  foodIds:
    | [string]
    | [string, string]
    | [string, string, string]
    | [string, string, string, string]
    | [string, string, string, string, string]
    | [string, string, string, string, string, string]
    | [string, string, string, string, string, string, string]
    | [string, string, string, string, string, string, string, string]
    | [string, string, string, string, string, string, string, string, string]
    | [string, string, string, string, string, string, string, string, string, string]
    | [string, string, string, string, string, string, string, string, string, string, string]
    | [string, string, string, string, string, string, string, string, string, string, string, string];
}
export interface FoodNutritionFillResult {
  suggestions?: FoodNutritionSuggestion[];
  notFound?: string[];
}
export interface FoodNutritionSuggestion {
  foodId: string;
  foodName: string;
  caloriesKcal?: number | null;
  proteinG?: number | null;
  carbsG?: number | null;
  fatG?: number | null;
  fiberG?: number | null;
  sugarG?: number | null;
  saltG?: number | null;
  gramsPerCup?: number | null;
  gramsPerPiece?: number | null;
  source?: "aldi" | "reference" | "estimate";
  note?: string | null;
}
export interface FoodPriceFillResult {
  suggestions?: FoodPriceSuggestion[];
  notFound?: string[];
}
export interface FoodPriceSuggestion {
  foodId: string;
  foodName: string;
  pricePounds?: number | null;
  quantity?: number | null;
  unit?: string | null;
  product?: string | null;
  note?: string | null;
}
export interface IngredientConfidence {
  average?: number | null;
  comment?: number | null;
  name?: number | null;
  unit?: number | null;
  quantity?: number | null;
  food?: number | null;
}
export interface IngredientFood {
  id: string;
  name: string;
  pluralName?: string | null;
  description?: string;
  extras?: {
    [k: string]: unknown;
  } | null;
  labelId?: string | null;
  aliases?: IngredientFoodAlias[];
  substitutions?: IngredientFoodSubstitution[];
  householdsWithIngredientFood?: string[];
  pricePence?: number | null;
  priceUnitQuantity?: number | null;
  priceUnitId?: string | null;
  caloriesPer100g?: number | null;
  proteinGPer100g?: number | null;
  carbsGPer100g?: number | null;
  fatGPer100g?: number | null;
  fiberGPer100g?: number | null;
  sugarGPer100g?: number | null;
  saltMgPer100g?: number | null;
  gramsPerCup?: number | null;
  gramsPerPiece?: number | null;
  label?: MultiPurposeLabelSummary | null;
  priceUnit?: IngredientUnit | null;
  createdAt?: string | null;
  updatedAt?: string | null;
}
export interface IngredientFoodAlias {
  name: string;
}
export interface IngredientFoodSubstitution {
  substituteFoodId?: string | null;
  note?: string | null;
  substituteFood?: IngredientFoodSummary | null;
}
export interface IngredientFoodSummary {
  id: string;
  name: string;
  pluralName?: string | null;
}
export interface MultiPurposeLabelSummary {
  name: string;
  color?: string;
  groupId: string;
  id: string;
}
export interface IngredientUnit {
  id: string;
  name: string;
  pluralName?: string | null;
  description?: string;
  extras?: {
    [k: string]: unknown;
  } | null;
  fraction?: boolean;
  abbreviation?: string;
  pluralAbbreviation?: string | null;
  useAbbreviation?: boolean;
  aliases?: IngredientUnitAlias[];
  standardQuantity?: number | null;
  standardUnit?: string | null;
  createdAt?: string | null;
  updatedAt?: string | null;
}
export interface IngredientUnitAlias {
  name: string;
}
export interface IngredientReferences {
  referenceId?: string | null;
}
export interface IngredientRequest {
  parser?: RegisteredParser;
  ingredient: string;
}
export interface IngredientsRequest {
  parser?: RegisteredParser;
  ingredients: string[];
}
export interface MergeFood {
  fromFood: string;
  toFood: string;
}
export interface MergeUnit {
  fromUnit: string;
  toUnit: string;
}
export interface NoteReference {
  referenceId?: string | null;
}
export interface Nutrition {
  calories?: string | null;
  carbohydrateContent?: string | null;
  cholesterolContent?: string | null;
  fatContent?: string | null;
  fiberContent?: string | null;
  proteinContent?: string | null;
  saturatedFatContent?: string | null;
  sodiumContent?: string | null;
  sugarContent?: string | null;
  transFatContent?: string | null;
  unsaturatedFatContent?: string | null;
}
export interface NutritionValues {
  calories?: number;
  proteinG?: number;
  carbsG?: number;
  fatG?: number;
  fiberG?: number;
  sugarG?: number;
  saltMg?: number;
  sodiumMg?: number;
}
export interface ParsedIngredient {
  input?: string | null;
  confidence?: IngredientConfidence;
  ingredient: RecipeIngredient;
}
export interface RecipeIngredient {
  quantity?: number | null;
  unit?: IngredientUnit | CreateIngredientUnit | null;
  food?: IngredientFood | CreateIngredientFood | null;
  referencedRecipe?: Recipe | null;
  note?: string | null;
  display?: string;
  title?: string | null;
  originalText?: string | null;
  substitutions?: RecipeIngredientSubstitution[];
  referenceId?: string;
}
export interface Recipe {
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
  recipeIngredient?: RecipeIngredient[];
  recipeInstructions?: RecipeStep[] | null;
  nutrition?: Nutrition | null;
  settings?: RecipeSettings | null;
  assets?: RecipeAsset[] | null;
  notes?: RecipeNote[] | null;
  extras?: {
    [k: string]: unknown;
  } | null;
  comments?: RecipeCommentOut[] | null;
}
export interface RecipeTool {
  id: string;
  groupId?: string | null;
  name: string;
  slug: string;
  recipeCount?: number;
  householdsWithTool?: string[];
}
export interface RecipeStep {
  id?: string | null;
  title?: string | null;
  summary?: string | null;
  text: string;
  ingredientReferences?: IngredientReferences[];
  noteReferences?: NoteReference[];
}
export interface RecipeAsset {
  name: string;
  icon: string;
  fileName?: string | null;
}
export interface RecipeNote {
  title: string;
  text: string;
  referenceId?: string;
}
export interface RecipeCommentOut {
  id: string;
  recipeId: string;
  text: string;
  createdAt: string;
  updatedAt: string;
  userId: string;
  user: UserBase;
}
export interface UserBase {
  id: string;
  username?: string | null;
  admin: boolean;
  fullName?: string | null;
}
export interface RecipeIngredientSubstitution {
  substituteFoodId?: string | null;
  note?: string | null;
  substituteFood?: IngredientFoodSummary | null;
}
export interface RecipeCategoryIn {
  id?: string | null;
  groupId?: string | null;
  name: string;
  slug?: string | null;
  recipeCount?: number;
}
export interface RecipeCategoryResponse {
  name: string;
  id: string;
  groupId?: string | null;
  slug: string;
  recipes?: RecipeSummary[];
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
export interface RecipeCommentCreate {
  recipeId: string;
  text: string;
}
export interface RecipeCommentSave {
  recipeId: string;
  text: string;
  userId: string;
}
export interface RecipeCommentUpdate {
  id: string;
  text: string;
}
export interface RecipeCostSummary {
  totalCostPence?: number;
  costPerServingPence?: number | null;
  pricedIngredientCount?: number;
  unpricedIngredientCount?: number;
  ingredientCosts?: RecipeIngredientCost[];
}
export interface RecipeIngredientCost {
  referenceId: string;
  costPence?: number | null;
}
export interface RecipeDuplicate {
  name?: string | null;
}
export interface RecipeIn {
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
  recipeCategory?: RecipeCategoryIn[] | null;
  tags?: RecipeTagIn[] | null;
  tools?: RecipeToolIn[];
  rating?: number | null;
  orgURL?: string | null;
  dateAdded?: string | null;
  dateUpdated?: string | null;
  createdAt?: string | null;
  updatedAt?: string | null;
  lastMade?: string | null;
  recipeIngredient?: RecipeIngredient[];
  recipeInstructions?: RecipeStep[] | null;
  nutrition?: Nutrition | null;
  settings?: RecipeSettings | null;
  assets?: RecipeAsset[] | null;
  notes?: RecipeNote[] | null;
  extras?: {
    [k: string]: unknown;
  } | null;
  comments?: RecipeCommentOut[] | null;
}
export interface RecipeTagIn {
  id?: string | null;
  groupId?: string | null;
  name: string;
  slug?: string | null;
  recipeCount?: number;
}
export interface RecipeToolIn {
  id?: string | null;
  groupId?: string | null;
  name: string;
  slug?: string | null;
  recipeCount?: number;
  householdsWithTool?: string[];
}
export interface RecipeIngredientBase {
  quantity?: number | null;
  unit?: IngredientUnit | CreateIngredientUnit | null;
  food?: IngredientFood | CreateIngredientFood | null;
  referencedRecipe?: Recipe | null;
  note?: string | null;
  display?: string;
}
export interface RecipeIngredientNutrition {
  referenceId: string;
  grams?: number | null;
  nutrition?: NutritionValues | null;
}
export interface RecipeLastMade {
  timestamp: string;
}
export interface RecipeMissingNutritionIngredient {
  referenceId: string;
  name: string;
  foodId?: string | null;
  reason: string;
}
export interface RecipeNutritionSummary {
  total?: NutritionValues;
  perServing?: NutritionValues | null;
  servings?: number;
  countedIngredientCount?: number;
  missingIngredientCount?: number;
  missingIngredients?: RecipeMissingNutritionIngredient[];
  ingredientNutrition?: RecipeIngredientNutrition[];
}
export interface RecipeShareToken {
  recipeId: string;
  expiresAt?: string;
  groupId: string;
  id: string;
  createdAt: string;
  recipe: Recipe;
}
export interface RecipeShareTokenCreate {
  recipeId: string;
  expiresAt?: string;
}
export interface RecipeShareTokenSave {
  recipeId: string;
  expiresAt?: string;
  groupId: string;
}
export interface RecipeShareTokenSummary {
  recipeId: string;
  expiresAt?: string;
  groupId: string;
  id: string;
  createdAt: string;
}
export interface RecipeSlug {
  slug: string;
}
export interface RecipeSuggestionQuery {
  orderBy?: string | null;
  orderByNullPosition?: OrderByNullPosition | null;
  orderDirection?: OrderDirection;
  queryFilter?: string | null;
  paginationSeed?: string | null;
  limit?: number;
  maxMissingFoods?: number;
  maxMissingTools?: number;
  includeFoodsOnHand?: boolean;
  includeToolsOnHand?: boolean;
  includeSubstitutions?: boolean;
}
export interface RecipeSuggestionResponse {
  items: RecipeSuggestionResponseItem[];
}
export interface RecipeSuggestionResponseItem {
  recipe: RecipeSummary;
  missingFoods: IngredientFood[];
  substitutedFoods: RecipeSuggestionSubstitutedFood[];
  missingTools: RecipeTool[];
}
export interface RecipeSuggestionSubstitutedFood {
  food: IngredientFood;
  substituteFood: IngredientFoodSummary;
}
export interface RecipeTagResponse {
  name: string;
  id: string;
  groupId?: string | null;
  slug: string;
  recipes?: RecipeSummary[];
}
export interface RecipeTimelineEventCreate {
  recipeId: string;
  userId: string;
  subject: string;
  eventType: TimelineEventType;
  eventMessage?: string | null;
  image?: TimelineEventImage | null;
  timestamp?: string;
}
export interface RecipeTimelineEventIn {
  recipeId: string;
  userId?: string | null;
  subject: string;
  eventType: TimelineEventType;
  eventMessage?: string | null;
  image?: TimelineEventImage | null;
  timestamp?: string;
}
export interface RecipeTimelineEventOut {
  recipeId: string;
  userId: string;
  subject: string;
  eventType: TimelineEventType;
  eventMessage?: string | null;
  image?: TimelineEventImage | null;
  timestamp?: string;
  id: string;
  groupId: string;
  householdId: string;
  createdAt: string;
  updatedAt: string;
}
export interface RecipeTimelineEventUpdate {
  subject: string;
  eventMessage?: string | null;
  image?: TimelineEventImage | null;
}
export interface RecipeToolCreate {
  name: string;
  householdsWithTool?: string[];
}
export interface RecipeToolOut {
  name: string;
  householdsWithTool?: string[];
  id: string;
  groupId: string;
  slug: string;
}
export interface RecipeToolResponse {
  name: string;
  householdsWithTool?: string[];
  id: string;
  groupId: string;
  slug: string;
  recipes?: RecipeSummary[];
}
export interface RecipeToolSave {
  name: string;
  householdsWithTool?: string[];
  groupId: string;
}
export interface SaveIngredientFood {
  id?: string | null;
  name: string;
  pluralName?: string | null;
  description?: string;
  extras?: {
    [k: string]: unknown;
  } | null;
  labelId?: string | null;
  aliases?: CreateIngredientFoodAlias[];
  substitutions?: CreateIngredientFoodSubstitution[];
  householdsWithIngredientFood?: string[];
  pricePence?: number | null;
  priceUnitQuantity?: number | null;
  priceUnitId?: string | null;
  caloriesPer100g?: number | null;
  proteinGPer100g?: number | null;
  carbsGPer100g?: number | null;
  fatGPer100g?: number | null;
  fiberGPer100g?: number | null;
  sugarGPer100g?: number | null;
  saltMgPer100g?: number | null;
  gramsPerCup?: number | null;
  gramsPerPiece?: number | null;
  groupId: string;
}
export interface SaveIngredientUnit {
  id?: string | null;
  name: string;
  pluralName?: string | null;
  description?: string;
  extras?: {
    [k: string]: unknown;
  } | null;
  fraction?: boolean;
  abbreviation?: string;
  pluralAbbreviation?: string | null;
  useAbbreviation?: boolean;
  aliases?: CreateIngredientUnitAlias[];
  standardQuantity?: number | null;
  standardUnit?: string | null;
  groupId: string;
}
export interface ScrapeRecipe {
  includeTags?: boolean;
  includeCategories?: boolean;
  url: string;
}
export interface ScrapeRecipeAI {
  content?: string | null;
  url?: string | null;
  translateLanguage?: string | null;
  createNewOrganizers?: boolean;
}
export interface ScrapeRecipeBase {
  includeTags?: boolean;
  includeCategories?: boolean;
}
export interface ScrapeRecipeData {
  includeTags?: boolean;
  includeCategories?: boolean;
  data: string;
  url?: string | null;
}
export interface ScrapeRecipeTest {
  url: string;
  useOpenAI?: boolean;
}
export interface SlugResponse {}
export interface SubstitutionBase {
  substituteFoodId?: string | null;
  note?: string | null;
}
export interface TagIn {
  name: string;
}
export interface TagMerge {
  fromId: string;
  toId: string;
}
export interface TagOut {
  name: string;
  groupId: string;
  id: string;
  slug: string;
  recipeCount?: number;
}
export interface TagSave {
  name: string;
  groupId: string;
}
export interface UnitFoodBase {
  id?: string | null;
  name: string;
  pluralName?: string | null;
  description?: string;
  extras?: {
    [k: string]: unknown;
  } | null;
}
export interface UpdateImageResponse {
  image: string;
}
export interface RequestQuery {
  orderBy?: string | null;
  orderByNullPosition?: OrderByNullPosition | null;
  orderDirection?: OrderDirection;
  queryFilter?: string | null;
  paginationSeed?: string | null;
}
