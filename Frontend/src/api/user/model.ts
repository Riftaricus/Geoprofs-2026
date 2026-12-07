type TeamPresence = {
  label: string;
  value: number;
  color: string;
}

export type LeaveType = {
  total_balance: number;
  used_balance: number;
};

type MessageType = {
  reason_sm: string;
  subject: string;
  status?: string | null;
}

export interface UserData {
  first_name: string;
  last_name: string;
  adress: string;
  phone_number: string;
  leave: LeaveType[];
  messages: MessageType[];
}

interface Employee extends UserData {
}

interface Manager extends UserData {
  team_presence: TeamPresence[],
}

interface OfficeManager extends UserData {
}

export type User = Employee | Manager | OfficeManager;