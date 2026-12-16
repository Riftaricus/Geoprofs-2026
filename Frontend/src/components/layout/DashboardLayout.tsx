import type { ReactNode } from "react";
import { Sidebar } from "./Sidebar";
import { useAuth } from "../../auth/AuthContext";

type DashboardLayoutProps = {
  role?: "manager" | "worker";
  children: ReactNode;
};

export function DashboardLayout({ children }: DashboardLayoutProps) {
  const { user } = useAuth();
  const role = user?.role_name?.toLowerCase() == "manager" ? "manager" : "worker";

  return (
    <div className="min-h-dvh bg-canvas text-slate-900">
      <div className="flex min-h-dvh max-h-dvh">
        <Sidebar role={role} />
        <main className="max-h-dvh flex-1 p-6">{children}</main>
      </div>
    </div>
  );
}
