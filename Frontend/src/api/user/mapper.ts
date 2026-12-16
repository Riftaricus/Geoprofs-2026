import { getFullUserData } from "./userData";

export type FullUser = {
    first_name: string;
    last_name: string;
    adress: string;
    phonenumber: string;
    leave: {
        total: number,
        used: number
    }
}

export async function getUser() {
    const tmpuser = await getFullUserData();

    return {
        first_name: tmpuser.user[0].first_name,
        last_name: tmpuser.user[0].last_name,
        adress: tmpuser.user[0].adress,
        phonenumber: tmpuser.user[0].phone_number,
        leave: {
            total: tmpuser.leave[0].total_balance,
            used: tmpuser.leave[0].used_balance
        }
    }
}