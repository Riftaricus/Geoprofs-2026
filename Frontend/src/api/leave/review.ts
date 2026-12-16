import { apiFetch } from "../client";

//wat de backend teruggeeft 
export type LeaveReviewItem = {
  id: number;
  employee_name: string;
  leave_type: string;
  start_date: string;
  end_date: string;
  workdays: number;
  comment: string | null;
  status: "pending" | "accepted" | "rejected";
};

export function getReviewLeaves(): Promise<LeaveReviewItem[]> {
  return apiFetch<LeaveReviewItem[]>("/leaves/review/");
}

export function reviewLeave(
  id: number,
  status: "accepted" | "rejected",
): Promise<LeaveReviewItem> {
  return apiFetch<LeaveReviewItem>(`/leaves/${id}/review/`, {
    method: "PATCH",
    body: JSON.stringify({ status }),
  });
}
