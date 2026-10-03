export interface _Master_ {
  MultiPurposeLabelCreate: MultiPurposeLabelCreate;
  MultiPurposeLabelOut: MultiPurposeLabelOut;
  MultiPurposeLabelSave: MultiPurposeLabelSave;
  MultiPurposeLabelSummary: MultiPurposeLabelSummary;
  MultiPurposeLabelUpdate: MultiPurposeLabelUpdate;
}
export interface MultiPurposeLabelCreate {
  name: string;
  color?: string;
}
export interface MultiPurposeLabelOut {
  name: string;
  color?: string;
  groupId: string;
  id: string;
}
export interface MultiPurposeLabelSave {
  name: string;
  color?: string;
  groupId: string;
}
export interface MultiPurposeLabelSummary {
  name: string;
  color?: string;
  groupId: string;
  id: string;
}
export interface MultiPurposeLabelUpdate {
  name: string;
  color?: string;
  groupId: string;
  id: string;
}
