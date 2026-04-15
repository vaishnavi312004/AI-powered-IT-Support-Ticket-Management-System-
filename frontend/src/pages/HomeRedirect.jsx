import { Navigate } from "react-router-dom";

import { useAuth } from "../context/AuthContext";

export default function HomeRedirect() {
  const { user, loading } = useAuth();
  if (loading) return <div className="center-panel">Loading...</div>;
  if (!user) return <Navigate to="/login" replace />;
  if (user.role === "user") return <Navigate to="/user" replace />;
  if (user.role === "agent") return <Navigate to="/agent" replace />;
  return <Navigate to="/admin" replace />;
}
