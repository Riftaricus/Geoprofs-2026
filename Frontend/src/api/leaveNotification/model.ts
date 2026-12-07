export type leaveNotificationType = {
    id:number;
    leave_type: "Vakantie" | "Persoonlijk verlof" | "Bijzonder verlof"| "Studieverlof";
    start_date:string;
    end_date:string;
    comment: string;
    status: "pending" | "accepted" | "denied";
    workdays:number;
}