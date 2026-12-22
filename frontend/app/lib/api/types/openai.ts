export interface _Master_ {
  OpenAICompiledSource: OpenAICompiledSource;
  OpenAIFoodNutrition: OpenAIFoodNutrition;
  OpenAIFoodNutritionList: OpenAIFoodNutritionList;
  OpenAIFoodPrice: OpenAIFoodPrice;
  OpenAIFoodPrices: OpenAIFoodPrices;
  OpenAIIngredient: OpenAIIngredient;
  OpenAIIngredients: OpenAIIngredients;
  OpenAIMealPlan: OpenAIMealPlan;
  OpenAIMealPlanEntry: OpenAIMealPlanEntry;
  OpenAIOrganizers: OpenAIOrganizers;
  OpenAIRecipe: OpenAIRecipe;
  OpenAIRecipeIngredient: OpenAIRecipeIngredient;
  OpenAIRecipeInstruction: OpenAIRecipeInstruction;
  OpenAIRecipeNotes: OpenAIRecipeNotes;
  OpenAIRecipeNutrition: OpenAIRecipeNutrition;
  OpenAIText: OpenAIText;
  OpenAIBase: OpenAIBase;
}
/**
 * A faithful transcription of whatever source material the user supplied, produced by
 * the first step of the recipe import workflow.
 *
 * Every field must be derivable without an AI provider, since sources that already contain
 * structured data are compiled mechanically.
 */
export interface OpenAICompiledSource {
  /**
   * Whether the source contains a recipe at all. Set to false if there is nothing to transcribe.
   */
  contains_recipe: boolean;
  /**
   * The complete source content, transcribed as markdown. Include everything: the title, yield, times, every ingredient (with any section headings), every instruction step in order, notes, tips, storage advice, equipment, nutrition information, and attribution. Transcribe, do not summarize, and do not translate.
   */
  content: string;
  /**
   * The language the source content is written in, e.g., 'English' or 'French'.
   */
  language?: string | null;
  /**
   * URL of the recipe's image, but only if one appears in the source. Never guess a URL.
   */
  image_url?: string | null;
}
export interface OpenAIFoodNutrition {
  /**
   * The food name, copied exactly as given in the request
   */
  name: string;
  /**
   * False if no trustworthy values could be found
   */
  found: boolean;
  /**
   * Energy in kcal (not kJ) per 100 g
   */
  calories_kcal?: number | null;
  /**
   * Protein in grams per 100 g
   */
  protein_g?: number | null;
  /**
   * Carbohydrate in grams per 100 g
   */
  carbs_g?: number | null;
  /**
   * Fat in grams per 100 g
   */
  fat_g?: number | null;
  /**
   * Fibre in grams per 100 g
   */
  fiber_g?: number | null;
  /**
   * Sugars in grams per 100 g
   */
  sugar_g?: number | null;
  /**
   * Salt in grams per 100 g
   */
  salt_g?: number | null;
  /**
   * Typical grams in one US cup, if sensible for this food
   */
  grams_per_cup?: number | null;
  /**
   * Typical edible grams of one piece/item, if countable
   */
  grams_per_piece?: number | null;
  /**
   * aldi = the retailer's product page; reference = a published food table; estimate = other
   */
  source: "aldi" | "reference" | "estimate";
  /**
   * Short caveat, e.g. product guess or per-100ml values
   */
  note?: string | null;
}
export interface OpenAIFoodNutritionList {
  foods: OpenAIFoodNutrition[];
}
export interface OpenAIFoodPrice {
  /**
   * The food name, copied exactly as given in the request
   */
  name: string;
  /**
   * False if no suitable product could be found
   */
  found: boolean;
  /**
   * Shelf price of the product in pounds (GBP), no promotions
   */
  price_pounds?: number | null;
  /**
   * Pack size as a number, e.g. 1500 for a 1.5 kg pack
   */
  quantity?: number | null;
  /**
   * Unit of the pack size, chosen from the allowed unit names
   */
  unit?: string | null;
  /**
   * Product name and brand as listed by the shop
   */
  product?: string | null;
  /**
   * Short caveat, e.g. when the product choice was a guess
   */
  note?: string | null;
}
export interface OpenAIFoodPrices {
  foods: OpenAIFoodPrice[];
}
export interface OpenAIIngredient {
  /**
   * The numerical quantity as a whole number or float. Convert fractions to decimals.
   */
  quantity?: number | null;
  /**
   * The unit of measurement, e.g., 'cups', 'lbs', 'teaspoons'.
   */
  unit?: string | null;
  /**
   * The ingredient itself, e.g., 'onions' or 'chicken breast'.
   */
  food?: string | null;
  /**
   * Preparation details, e.g., 'chopped', 'drained', 'peeled and minced'. If there are any elements you're not sure about, put them here.
   */
  note?: string | null;
  /**
   * Alternative foods the source explicitly offers for this ingredient, e.g. '1 cup chicken stock (or broth)' -> ['broth']. Only include alternatives stated in the text. Never suggest your own.
   */
  substitutes?: string[];
}
export interface OpenAIIngredients {
  /**
   * List of parsed ingredients.
   */
  ingredients?: OpenAIIngredient[];
}
export interface OpenAIMealPlan {
  entries: OpenAIMealPlanEntry[];
  /**
   * Two or three sentences on how the plan meets the criteria
   */
  rationale: string;
}
export interface OpenAIMealPlanEntry {
  /**
   * The day, formatted YYYY-MM-DD
   */
  date: string;
  /**
   * The meal slot, exactly as listed in the request, e.g. dinner
   */
  entry_type: string;
  /**
   * The ref number of a recipe from the candidate list
   */
  recipe_ref: number;
  /**
   * Optional short note, e.g. 'leftovers from Monday'
   */
  note?: string | null;
}
export interface OpenAIOrganizers {
  /**
   * Tags describing the recipe, e.g., 'Vegetarian', 'Quick', 'Weeknight'.
   */
  tags?: string[];
  /**
   * Categories the recipe belongs to, e.g., 'Dinner', 'Dessert', 'Breakfast'.
   */
  categories?: string[];
  /**
   * Equipment needed to make the recipe, e.g., 'Dutch Oven', 'Stand Mixer'.
   */
  tools?: string[];
}
export interface OpenAIRecipe {
  /**
   * Recipe name or title. Make your best guess if not obvious.
   */
  name: string;
  /**
   * A brief description of the recipe in a few words or sentences.
   */
  description?: string | null;
  /**
   * Recipe yield, e.g., '12 cookies' or '4 servings'.
   */
  recipe_yield?: string | null;
  /**
   * Total time as an ISO 8601 duration, e.g., 'PT1H30M', or plain text if it isn't a clear duration, e.g., 'overnight'. Use if only one time is available.
   */
  total_time?: string | null;
  /**
   * Prep time as an ISO 8601 duration, e.g., 'PT30M', or plain text if it isn't a clear duration. Do not duplicate total_time.
   */
  prep_time?: string | null;
  /**
   * Cook/perform time as an ISO 8601 duration, e.g., 'PT1H', or plain text if it isn't a clear duration. Do not duplicate total_time.
   */
  perform_time?: string | null;
  /**
   * List of ingredients in order.
   */
  ingredients?: OpenAIRecipeIngredient[];
  /**
   * List of instruction steps in order.
   */
  instructions?: OpenAIRecipeInstruction[];
  /**
   * List of notes, tips, or variations.
   */
  notes?: OpenAIRecipeNotes[];
  /**
   * Nutrition information, only if the source provides it. Do not calculate or estimate it.
   */
  nutrition?: OpenAIRecipeNutrition | null;
}
export interface OpenAIRecipeIngredient {
  /**
   * Ingredient section title (e.g., 'Dry Ingredients'). Only set on the first item in each section.
   */
  title?: string | null;
  /**
   * The complete ingredient text, e.g., '1 cup of flour' or '2 cups of onions, chopped'.
   */
  text: string;
}
export interface OpenAIRecipeInstruction {
  /**
   * Instruction section title. Only set on the first step in each section.
   */
  title?: string | null;
  /**
   * One instruction step. Do not include numeric prefixes like '1.' or 'Step 1', but do include word-based prefixes like 'First' or 'Second'.
   */
  text: string;
}
export interface OpenAIRecipeNotes {
  /**
   * Note title. Ignore generic titles like 'Note' or 'Info' and leave blank.
   */
  title?: string | null;
  /**
   * The note content, such as tips, variations, or preparation advice.
   */
  text: string;
}
export interface OpenAIRecipeNutrition {
  /**
   * Calories per serving, as a number without units.
   */
  calories?: string | null;
  /**
   * Carbohydrates per serving, in grams.
   */
  carbohydrate_content?: string | null;
  /**
   * Cholesterol per serving, in milligrams.
   */
  cholesterol_content?: string | null;
  /**
   * Total fat per serving, in grams.
   */
  fat_content?: string | null;
  /**
   * Fiber per serving, in grams.
   */
  fiber_content?: string | null;
  /**
   * Protein per serving, in grams.
   */
  protein_content?: string | null;
  /**
   * Saturated fat per serving, in grams.
   */
  saturated_fat_content?: string | null;
  /**
   * Sodium per serving, in milligrams.
   */
  sodium_content?: string | null;
  /**
   * Sugar per serving, in grams.
   */
  sugar_content?: string | null;
  /**
   * Trans fat per serving, in grams.
   */
  trans_fat_content?: string | null;
  /**
   * Unsaturated fat per serving, in grams.
   */
  unsaturated_fat_content?: string | null;
}
export interface OpenAIText {
  /**
   * A simple response message
   */
  text: string;
}
export interface OpenAIBase {}
