import React from "react";
import { useState } from "react";

import { useAuth } from "../context/AuthContext.jsx";
import { AppLink, useNavigation } from "../context/NavigationContext.jsx";

export default function Register() {
  const { register } = useAuth();
  const { navigate } = useNavigation();
  const [form, setForm] = useState({ name: "", email: "", password: "" });
  const [error, setError] = useState("");

  async function submit(event) {
    event.preventDefault();
    setError("");
    if (form.name.trim().length < 2) return setError("Ad en az 2 karakter olmalı.");
    if (!form.email.includes("@")) return setError("Geçerli e-posta girin.");
    if (form.password.length < 6) return setError("Şifre en az 6 karakter olmalı.");
    try {
      await register(form.name, form.email, form.password);
      navigate("/dashboard");
    } catch (err) {
      setError(err.response?.data?.message || "Kayıt başarısız.");
    }
  }

  return (
    <section className="auth-card">
      <div className="auth-brand">TensorForge</div>
      <h1>Kayıt Ol</h1>
      <p>Tensör ve eğrilik analiz platformu için hesap oluştur.</p>
      <form onSubmit={submit} className="form-stack">
        <input placeholder="Ad Soyad" value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} />
        <input placeholder="E-posta" value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} />
        <input placeholder="Şifre" type="password" value={form.password} onChange={(e) => setForm({ ...form, password: e.target.value })} />
        {error && <div className="error">{error}</div>}
        <button className="primary-button">Kayıt</button>
      </form>
      <AppLink to="/login">Zaten hesabın var mı? Giriş yap</AppLink>
    </section>
  );
}
