export type OrderByNullPosition = "first" | "last";
export type OrderDirection = "asc" | "desc";

export interface _Master_ {
  ErrorResponse: ErrorResponse;
  FileTokenResponse: FileTokenResponse;
  PaginationQuery: PaginationQuery;
  RecipeSearchQuery: RecipeSearchQuery;
  RequestQuery: RequestQuery;
  SSEDataEventBase: SSEDataEventBase;
  SSEDataEventDone: SSEDataEventDone;
  SSEDataEventMessage: SSEDataEventMessage;
  SuccessResponse: SuccessResponse;
  ValidationResponse: ValidationResponse;
}
export interface ErrorResponse {
  message: string;
  error?: boolean;
  exception?: string | null;
}
export interface FileTokenResponse {
  fileToken: string;
}
export interface PaginationQuery {
  orderBy?: string | null;
  orderByNullPosition?: OrderByNullPosition | null;
  orderDirection?: OrderDirection;
  queryFilter?: string | null;
  paginationSeed?: string | null;
  page?: number;
  perPage?: number;
}
export interface RecipeSearchQuery {
  cookbook?: string | null;
  requireAllCategories?: boolean;
  requireAllTags?: boolean;
  requireAllTools?: boolean;
  requireAllFoods?: boolean;
  search?: string | null;
}
export interface RequestQuery {
  orderBy?: string | null;
  orderByNullPosition?: OrderByNullPosition | null;
  orderDirection?: OrderDirection;
  queryFilter?: string | null;
  paginationSeed?: string | null;
}
export interface SSEDataEventBase {}
export interface SSEDataEventDone {
  slug: string;
}
export interface SSEDataEventMessage {
  message: string;
}
export interface SuccessResponse {
  message: string;
  error?: boolean;
}
export interface ValidationResponse {
  valid: boolean;
}
