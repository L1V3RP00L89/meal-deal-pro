export type ReportCategory = "backup" | "restore" | "migration" | "bulk_import";
export type ReportSummaryStatus = "in-progress" | "success" | "failure" | "partial";

export interface _Master_ {
  ReportCreate: ReportCreate;
  ReportEntryCreate: ReportEntryCreate;
  ReportEntryOut: ReportEntryOut;
  ReportOut: ReportOut;
  ReportSummary: ReportSummary;
}
export interface ReportCreate {
  timestamp?: string;
  category: ReportCategory;
  groupId: string;
  name: string;
  status?: ReportSummaryStatus;
}
export interface ReportEntryCreate {
  reportId: string;
  timestamp?: string;
  success?: boolean;
  message: string;
  exception?: string;
}
export interface ReportEntryOut {
  reportId: string;
  timestamp?: string;
  success?: boolean;
  message: string;
  exception?: string;
  id: string;
}
export interface ReportOut {
  timestamp?: string;
  category: ReportCategory;
  groupId: string;
  name: string;
  status?: ReportSummaryStatus;
  id: string;
  entries?: ReportEntryOut[];
}
export interface ReportSummary {
  timestamp?: string;
  category: ReportCategory;
  groupId: string;
  name: string;
  status?: ReportSummaryStatus;
  id: string;
}
