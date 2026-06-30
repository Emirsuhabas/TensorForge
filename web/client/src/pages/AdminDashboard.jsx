import React from "react";
import { useEffect, useState } from "react";

import { getAdminStats } from "../api/admin.js";
import Loading from "../components/Loading.jsx";
import StatCard from "../components/StatCard.jsx";
import AdminShell from "../components/AdminShell.jsx";

export default function AdminDashboard() {
  const [stats, setStats] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    getAdminStats()
      .then(setStats)
      .catch((err) => setError(err.response?.data?.message || err.message || "Admin istatistikleri alınamadı."));
  }, []);

  if (error) {
    return (
      <AdminShell title="Genel Bakış" subtitle="Sistem ve kullanıcı özetleri">
        <div className="panel error">{error}</div>
      </AdminShell>
    );
  }

  if (!stats) {
    return (
      <AdminShell title="Genel Bakış" subtitle="Sistem ve kullanıcı özetleri">
        <Loading label="Admin verileri yükleniyor..." />
      </AdminShell>
    );
  }

  return (
    <AdminShell title="Genel Bakış" subtitle="Sistem ve kullanıcı özetleri">
      <div className="stat-grid admin-stats">
        <StatCard label="Toplam Kullanıcı" value={stats.totalUsers} />
        <StatCard label="Toplam Hesaplama" value={stats.totalCalculations} />
        <StatCard label="AI Kullanımı" value={stats.totalAIInteractions} />
        <StatCard label="Başarılı Hesaplamalar" value={stats.successfulCalculations} />
        <StatCard label="Hatalı Hesaplamalar" value={stats.failedCalculations} />
        <StatCard label="Sistem Durumu" value={stats.database?.mode === "mongodb" ? "MongoDB" : "Memory"} />
      </div>

      <section className="panel wide">
        <h2>Son kullanıcılar</h2>
        <div className="table-wrap">
          <table>
            <thead>
              <tr><th>Ad</th><th>E-posta</th><th>Rol</th><th>Hesaplama</th><th>Tarih</th></tr>
            </thead>
            <tbody>
              {stats.latestUsers?.map((user) => (
                <tr key={user.id}>
                  <td>{user.name}</td>
                  <td>{user.email}</td>
                  <td><span className={`badge ${user.role === "admin" ? "success" : ""}`}>{user.role}</span></td>
                  <td>{user.calculationCount || 0}</td>
                  <td>{user.createdAt ? new Date(user.createdAt).toLocaleString("tr-TR") : "-"}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      <section className="panel wide">
        <h2>Son hesaplamalar</h2>
        <div className="table-wrap">
          <table>
            <thead>
              <tr><th>Kullanıcı</th><th>Başlık</th><th>Boyut</th><th>Durum</th><th>Tarih</th></tr>
            </thead>
            <tbody>
              {stats.latestCalculations?.map((item) => (
                <tr key={item.id}>
                  <td>{item.user?.name || item.user?.email || "-"}</td>
                  <td>{item.title}</td>
                  <td>{item.dimension}D</td>
                  <td><span className={`badge ${item.status}`}>{item.status}</span></td>
                  <td>{item.createdAt ? new Date(item.createdAt).toLocaleString("tr-TR") : "-"}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      <section className="panel wide">
        <h2>Boyut dağılımı</h2>
        <div className="summary-list">
          {(stats.calculationsByDimension || []).map((item) => (
            <div key={item.name}><span>{item.name}</span><strong>{item.value}</strong></div>
          ))}
          {(stats.aiUsageByType || []).map((item) => (
            <div key={item.name}><span>{item.name}</span><strong>{item.value}</strong></div>
          ))}
        </div>
      </section>
    </AdminShell>
  );
}
