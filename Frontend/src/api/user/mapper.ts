import { getFullUserData } from "./userData";

export type FullUser = {
    first_name: string;
    last_name: string;
    address: string;
    phonenumber: string;
    leave: {
        total: number,
        used: number
    }
}

export async function getUser(): Promise<FullUser> {
    const tmpuser = await getFullUserData();
    const u = tmpuser.user[0];

    return {
        first_name: u.first_name,
        last_name: u.last_name,
        address: u.address ?? u.adress ?? "",
        phonenumber: u.phone_number,
        leave: {
            total: tmpuser.leave[0].total_balance,
            used: tmpuser.leave[0].used_balance
        }
    };
}