import React from "react";
import { createContext, useContext, useEffect, useMemo, useState } from "react";

const NavigationContext = createContext(null);

function currentPath() {
  return window.location.pathname || "/";
}

export function NavigationProvider({ children }) {
  const [path, setPath] = useState(currentPath);

  useEffect(() => {
    const onPopState = () => setPath(currentPath());
    window.addEventListener("popstate", onPopState);
    return () => window.removeEventListener("popstate", onPopState);
  }, []);

  function navigate(to) {
    window.history.pushState({}, "", to);
    setPath(currentPath());
  }

  const value = useMemo(() => ({ path, navigate }), [path]);
  return <NavigationContext.Provider value={value}>{children}</NavigationContext.Provider>;
}

export function useNavigation() {
  return useContext(NavigationContext);
}

export function AppLink({ to, className = "", activeClassName = "active", children }) {
  const { path, navigate } = useNavigation();
  const active = path === to;

  return (
    <a
      href={to}
      className={`${className} ${active ? activeClassName : ""}`.trim()}
      onClick={(event) => {
        event.preventDefault();
        navigate(to);
      }}
    >
      {children}
    </a>
  );
}
