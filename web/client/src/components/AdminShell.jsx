import React from "react";

import { AppLink } from "../context/NavigationContext.jsx";

const links = [
  { to: "/admin", label: "Genel" },
  { to: "/admin/users", label: "Kullanıcılar" },
  { to: "/admin/calculations", label: "Hesaplamalar" },
  { to: "/admin/ai-logs", label: "AI Logları" },
  { to: "/admin/system", label: "Sistem" },
];

export default function AdminShell({ title, subtitle, children }) {
  return (
    <div className="admin-shell">
      <header className="admin-shell-header">
        <div>
          <p className="admin-eyebrow">Yönetim Paneli</p>
          <h1>{title}</h1>
          <p>{subtitle}</p>
        </div>
        <nav className="admin-nav">
          {links.map((link) => (
            <AppLink key={link.to} to={link.to} className="admin-nav-link">
              {link.label}
            </AppLink>
          ))}
        </nav>
      </header>
      {children}
    </div>
  );
}
