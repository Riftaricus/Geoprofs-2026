import type { leaveNotificationType } from "../../api/leaveNotification/model";

type MotificationProps = {
    message: leaveNotificationType
}

const colors: Record<string, string> = {
    "denied": "bg-red-400",
    "pending": "bg-orange-400",
    "accepted": "bg-green-400",
};

export function Notification({ message }: MotificationProps) {
    return (
        <div className="h-fit w-full p-2 grid grid-cols-3 rounded-2xl text-center text-xl bg-[#d4d0d078]">
            <p>{message.leave_type}</p>

            {
                message.comment ?? <p>{message.comment}</p>
            }
            
            <p>
                <span className={`w-fit px-3 py-0.5 text-md rounded-full ${colors[message.status]}`}>
                    <b>{message.status}</b>
                </span>
            </p>
        </div>
    );
}