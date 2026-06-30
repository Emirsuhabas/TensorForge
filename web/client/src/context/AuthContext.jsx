import React from "react";
import { createContext, useContext, useEffect, useMemo, useState } from "react";

import api from "../api/axios.js";
import { demoLogin, demoRegister } from "../api/localDemo.js";

const AuthContext = createContext(null);

function readStoredUser() {
  try {
    const raw = localStorage.getItem("tensorforge_user");
    return raw ? JSON.parse(raw) : null;
  } catch (_error) {
    localStorage.removeItem("tensorforge_user");
    localStorage.removeItem("tensorforge_token");
    return null;
  }
}

export function AuthProvider({ children }) {
  const [user, setUser] = useState(readStoredUser);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    const token = localStorage.getItem("tensorforge_token");
    if (!token) return;
    setLoading(true);
    api.get("/auth/me")
      .then((res) => {
        setUser(res.data.user);
        localStorage.setItem("tensorforge_user", JSON.stringify(res.data.user));
      })
      .catch(() => logout())
      .finally(() => setLoading(false));
  }, []);

  async function login(email, password) {
    try {
      const res = await api.post("/auth/login", { email, password });
      localStorage.setItem("tensorforge_token", res.data.token);
      localStorage.setItem("tensorforge_user", JSON.stringify(res.data.user));
      setUser(res.data.user);
    } catch (error) {
      if (error.response) throw error;
      const data = demoLogin(email, password);
      localStorage.setItem("tensorforge_token", data.token);
      localStorage.setItem("tensorforge_user", JSON.stringify(data.user));
      setUser(data.user);
    }
  }

  async function register(name, email, password) {
    try {
      const res = await api.post("/auth/register", { name, email, password });
      localStorage.setItem("tensorforge_token", res.data.token);
      localStorage.setItem("tensorforge_user", JSON.stringify(res.data.user));
      setUser(res.data.user);
    } catch (error) {
      if (error.response) throw error;
      const data = demoRegister(name, email, password);
      localStorage.setItem("tensorforge_token", data.token);
      localStorage.setItem("tensorforge_user", JSON.stringify(data.user));
      setUser(data.user);
    }
  }

  function logout() {
    localStorage.removeItem("tensorforge_token");
    localStorage.removeItem("tensorforge_user");
    setUser(null);
  }

  const value = useMemo(() => ({ user, loading, login, register, logout, isAuthenticated: Boolean(user) }), [user, loading]);
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  return useContext(AuthContext);
}
