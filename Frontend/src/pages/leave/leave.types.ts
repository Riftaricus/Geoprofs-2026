export type LeaveFormValues = {
  leaveType: string;
  startDate: string;
  endDate: string;
  comment: string;
};

//verlofsaldo in dagen
export type LeaveSummary = {
  totalBalance: number;
  usedBalance: number;
  remaining: number;
  reserved: number;
  available: number;
};

//value moet overeenkomen met Leave.LeaveType in de backend, label is wat de
//gebruiker ziet. 'sick' staat er bewust niet in: ziekmelden gaat via het dashboard
export const LEAVE_TYPES = [
  { value: "holiday", label: "Vakantie" },
  { value: "personal", label: "Persoonlijk verlof" },
  { value: "special", label: "Bijzonder verlof" },
  { value: "study", label: "Studieverlof" },
];

//leesbare naam voor een type uit de backend (ook 'sick'), anders de ruwe waarde
const LEAVE_TYPE_LABELS: Record<string, string> = {
  ...Object.fromEntries(LEAVE_TYPES.map((t) => [t.value, t.label])),
  sick: "Ziek",
};

export function getLeaveTypeLabel(value: string) {
  return LEAVE_TYPE_LABELS[value] ?? value;
}

//Leave.comment is in de backend maximaal 100 tekens
export const MAX_COMMENT_LENGTH = 100;

//moet overeenkomen met MAX_FILES, MAX_FILE_SIZE en CONTENT_TYPES in de backend
export const ATTACHMENT_EXTENSIONS = [".pdf", ".jpg", ".jpeg", ".png"];
export const MAX_ATTACHMENTS = 3;
export const MAX_ATTACHMENT_MB = 10;
