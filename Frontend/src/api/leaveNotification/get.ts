import { apiFetch } from "../client";
import type { leaveNotificationType } from "./model";

export async function getLeaveRequests(){
    const leaves = await apiFetch<leaveNotificationType[]>("/leaves");

    return leaves;
}