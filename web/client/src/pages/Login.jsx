import React from "react";
import { useState } from "react";

import { useAuth } from "../context/AuthContext.jsx";
import { AppLink, useNavigation } from "../context/NavigationContext.jsx";

export default function Login() {
  const { login } = useAuth();
  const { navigate } = useNavigation();
  const [form, setForm] = useState({ email: "", password: "" });
  const [error, setError] = useState("");

  async function submit(event) {
    event.preventDefault();
    setError("");
    if (!form.email.includes("@") || !form.password) {
      setError("Geçerli e-posta ve şifre girin.");
      return;
    }
    try {
      await login(form.email, form.password);
      navigate("/dashboard");
    } catch (err) {
      setError(err.response?.data?.message || "Giriş yapılamadı.");
    }
  }

  return (
    <section className="auth-card">
      <div className="auth-brand">TensorForge</div>
      <h1>Giriş Yap</h1>
      <p>Tensör ve eğrilik analiz platformuna giriş yap.</p>
      <form onSubmit={submit} className="form-stack">
        <input placeholder="E-posta" value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} />
        <input placeholder="Şifre" type="password" value={form.password} onChange={(e) => setForm({ ...form, password: e.target.value })} />
        {error && <div className="error">{error}</div>}
        <button className="primary-button">Giriş</button>
      </form>
      <AppLink to="/register">Hesabın yok mu? Kayıt ol</AppLink>
    </section>
  );
}
