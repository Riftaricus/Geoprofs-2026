import { Navigate, Route, Routes } from "react-router";

import { ManagerPage } from "./pages/dashboard/ManagerPage";
import { WorkerPage } from "./pages/dashboard/WorkerPage";
import { ProfilePage } from "./pages/ProfilePage";
import { PlanningPage } from "./pages/planning/PlanningPage";
import { LeaveRequestPage } from "./pages/leave/LeaveRequestPage";
import { ReviewLeavePage } from "./pages/leave/ReviewLeavePage";
import Login from "./pages/LoginPage";
import ProtectedRoute from "./auth/ProtectedRoute";
import { useAuth } from "./auth/AuthContext";
import { ResetPassword } from "./pages/ResetPassword";

function App() {
  const { user } = useAuth();
  const isManager = user?.role_name?.toLowerCase() == "manager";
  console.log(isManager);
  return (
    <Routes>
      <Route path="/login" element={<Login />} />
      <Route element={<ProtectedRoute />}>
        <Route path="/dashboard" element={isManager ? <ManagerPage /> : <WorkerPage />} />
        <Route path="/profiel" element={<ProfilePage />} />
        <Route path="/projecten" element={<div>Projecten</div>} />
        <Route path="/planning" element={<PlanningPage />} />
        <Route path="/verlof/aanvragen" element={<LeaveRequestPage />} />
        {isManager && (
          <>
            <Route path="/werknemers" element={<div>Werknemers</div>} />
            <Route path="/rapporten" element={<div>Rapporten</div>} />
            <Route path="/verlof/beoordelen" element={<ReviewLeavePage />} />
          </>
        )}
      </Route>
      <Route path="/password/reset" element={<ResetPassword />} />
      <Route path="/" element={<Navigate to="/dashboard" replace />} />
      <Route path="*" element={<Navigate to="/dashboard" replace />} />
    </Routes >
  );
}

export default App;
