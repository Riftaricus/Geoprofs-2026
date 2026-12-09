export type leaveNotificationType = {
    id:number;
    leave_type: "Vakantie" | "Ziek" | "Persoonlijk verlof" | "Bijzonder verlof"| "Studieverlof";
    start_date:string;
    end_date:string;
    comment: string;
    status: "In behandeling" | "Geaccepteerd" | "Afgewezen";
    workdays:number;
}