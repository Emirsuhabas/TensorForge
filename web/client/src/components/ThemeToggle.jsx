import React from "react";

import { useTheme } from "../context/ThemeContext.jsx";

export default function ThemeToggle() {
  const { theme, setTheme } = useTheme();

  return (
    <div className="theme-toggle" aria-label="Tema seçimi">
      <button type="button" className={theme === "dark" ? "active" : ""} onClick={() => setTheme("dark")}>Koyu</button>
      <button type="button" className={theme === "light" ? "active" : ""} onClick={() => setTheme("light")}>Açık</button>
    </div>
  );
}
