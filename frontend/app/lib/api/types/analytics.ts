export interface _Master_ {
  MealieAnalytics: MealieAnalytics;
}
export interface MealieAnalytics {
  installationId: string;
  version: string;
  databaseType: string;
  usingEmail: boolean;
  usingLdap: boolean;
  apiTokens: number;
  users: number;
  groups: number;
  recipes: number;
  shoppingLists: number;
  cookbooks: number;
}
