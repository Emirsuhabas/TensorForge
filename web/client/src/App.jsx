import React from "react";

import Navbar from "./components/Navbar.jsx";
import AdminAILogs from "./pages/AdminAILogs.jsx";
import AdminCalculations from "./pages/AdminCalculations.jsx";
import AdminDashboard from "./pages/AdminDashboard.jsx";
import AdminSystem from "./pages/AdminSystem.jsx";
import AdminUsers from "./pages/AdminUsers.jsx";
import AIAssistant from "./pages/AIAssistant.jsx";
import Calculator from "./pages/Calculator.jsx";
import Dashboard from "./pages/Dashboard.jsx";
import History from "./pages/History.jsx";
import Login from "./pages/Login.jsx";
import Register from "./pages/Register.jsx";
import ResultDetail from "./pages/ResultDetail.jsx";
import { useAuth } from "./context/AuthContext.jsx";
import { useNavigation } from "./context/NavigationContext.jsx";

export default function App() {
  const { isAuthenticated, loading, user } = useAuth();
  const { path, navigate } = useNavigation();

  if (path === "/") {
    navigate(isAuthenticated ? "/dashboard" : "/login");
    return null;
  }

  function renderAdminRoute() {
    if (!isAuthenticated) {
      navigate("/login");
      return null;
    }

    if (user?.role !== "admin") {
      return (
        <div className="panel wide">
          <h1>Erişim reddedildi</h1>
          <p>Bu sayfaya erişim yetkiniz yok.</p>
        </div>
      );
    }

    if (path === "/admin" || path === "/admin/dashboard") return <AdminDashboard />;
    if (path === "/admin/users") return <AdminUsers />;
    if (path === "/admin/calculations") return <AdminCalculations />;
    if (path === "/admin/ai-logs") return <AdminAILogs />;
    if (path === "/admin/system") return <AdminSystem />;
    return <AdminDashboard />;
  }

  let page = null;
  if (path === "/login") page = <Login />;
  else if (path === "/register") page = <Register />;
  else if (loading) page = <div className="panel">Yükleniyor...</div>;
  else if (!isAuthenticated) {
    navigate("/login");
    return null;
  } else if (path === "/admin" || path.startsWith("/admin/")) {
    page = renderAdminRoute();
  } else if (path === "/dashboard") page = <Dashboard />;
  else if (path === "/calculator") page = <Calculator />;
  else if (path === "/history") page = <History />;
  else if (path.startsWith("/results/")) page = <ResultDetail id={path.split("/").pop()} />;
  else if (path === "/ai") page = <AIAssistant />;
  else page = <Dashboard />;

  return (
    <div className="app-shell">
      <Navbar />
      <main className="page">{page}</main>
    </div>
  );
}
