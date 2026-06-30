import React from "react";

import SystemStatusBadge from "./SystemStatusBadge.jsx";
import ThemeToggle from "./ThemeToggle.jsx";
import { useAuth } from "../context/AuthContext.jsx";
import { AppLink, useNavigation } from "../context/NavigationContext.jsx";

export default function Navbar() {
  const { isAuthenticated, logout, user } = useAuth();
  const { navigate } = useNavigation();

  function handleLogout() {
    logout();
    navigate("/login");
  }

  return (
    <header className="navbar">
      <AppLink className="brand" to="/dashboard">
        <span className="tf-mark" aria-hidden="true">TF</span>
        <span>TensorForge</span>
      </AppLink>
      <nav>
        {isAuthenticated ? (
          <>
            <AppLink to="/dashboard">Dashboard</AppLink>
            <AppLink to="/calculator">Hesaplayıcı</AppLink>
            <AppLink to="/history">Geçmiş</AppLink>
            <AppLink to="/ai">Asistan</AppLink>
            {user?.role === "admin" && <AppLink to="/admin">Admin</AppLink>}
            <SystemStatusBadge />
            <ThemeToggle />
            <span className="user-chip">{user?.name}</span>
            <button className="ghost-button" onClick={handleLogout}>Çıkış</button>
          </>
        ) : (
          <>
            <AppLink to="/login">Giriş</AppLink>
            <AppLink to="/register">Kayıt</AppLink>
          </>
        )}
      </nav>
    </header>
  );
}
