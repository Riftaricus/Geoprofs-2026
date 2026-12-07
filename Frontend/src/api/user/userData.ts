import { apiFetch } from "../client";
import type { UserData, LeaveType } from "./model";

async function getUserData() {
    const user = await apiFetch<UserData[]>("/user");
    
    return user;
}

async function getUserLeaveBalance() {
    const leaveBalance = await apiFetch<LeaveType[]>("/leave_balances");

    return leaveBalance;
}

export async function getFullUserData(){
    return {
        user:await getUserData(),
        leave:await getUserLeaveBalance()
    }
}
