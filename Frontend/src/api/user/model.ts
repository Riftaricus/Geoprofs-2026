export type LeaveType = {
  total_balance: number;
  used_balance: number;
};

type TeamPresence = {
  label: string;
  value: number;
  color: string;
};

type MessageType = {
  reason_sm: string;
  subject: string;
  status?: string | null;
};

export interface UserData {
  first_name: string;
  last_name: string;
  adress?: string; //oude veldnaam behouden voor bestaande code
  address?: string;
  phone_number: string;
  leave: LeaveType[];
  messages: MessageType[];

  //nieuwe API-/rolgegevens
  id: number;
  middle_name?: string | null;
  postcode?: string;
  birth_date?: string;
  city?: string;
  province?: string | null;
  country?: string | null;
  total_leave_balance?: number;
  role_name: string;
  permissions: string[];
}

interface Employee extends UserData {}

interface Manager extends UserData {
  team_presence: TeamPresence[];
}

interface OfficeManager extends UserData {}

export type User = Employee | Manager | OfficeManager;
