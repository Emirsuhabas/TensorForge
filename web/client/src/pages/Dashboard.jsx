import React from "react";
import { useEffect, useState } from "react";
import { Bar, BarChart, CartesianGrid, Cell, Pie, PieChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";

import api from "../api/axios.js";
import { getDemoStats } from "../api/localDemo.js";
import Loading from "../components/Loading.jsx";
import StatCard from "../components/StatCard.jsx";
import { useAuth } from "../context/AuthContext.jsx";

const colors = ["#58a6ff", "#a78bfa", "#34d399", "#f59e0b", "#f87171", "#22d3ee"];

export default function Dashboard() {
  const { user } = useAuth();
  const [stats, setStats] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    api.get("/dashboard/stats")
      .then((res) => setStats(res.data))
      .catch((err) => {
        if (err.response) setError(err.response?.data?.message || "Dashboard verisi alınamadı.");
        else setStats(getDemoStats(user?.id));
      });
  }, [user]);

  if (error) return <div className="panel error">{error}</div>;
  if (!stats) return <Loading label="Dashboard verileri yükleniyor..." />;

  return (
    <div className="content-grid">
      <div className="page-heading">
        <h1>TensorForge Dashboard</h1>
        <p>Veriler MongoDB üzerinde kayıtlı gerçek kullanıcı hesaplamalarından üretilir.</p>
        {stats.dataMode === "memory" && <div className="validation-box warning"><strong>Demo modu</strong><p>{stats.warning || "Veriler backend yeniden başlayınca sıfırlanır."}</p></div>}
      </div>
      <div className="stat-grid">
        <StatCard label="Toplam hesaplama" value={stats.totalCalculations} />
        <StatCard label="Ortalama süre" value={`${stats.avgCalculationTime} ms`} />
        <StatCard label="AI işlem sayısı" value={stats.aiStats?.totalAIInteractions ?? stats.aiExplanationCount} />
      </div>
      <section className="panel chart-panel">
        <h2>Çıktı kullanımı</h2>
        <ResponsiveContainer width="100%" height={260}>
          <BarChart data={stats.outputDistribution}>
            <CartesianGrid strokeDasharray="3 3" stroke="#263241" />
            <XAxis dataKey="name" stroke="#9fb0c3" />
            <YAxis stroke="#9fb0c3" />
            <Tooltip contentStyle={{ background: "#111827", border: "1px solid #2b3b52" }} />
            <Bar dataKey="value" fill="#58a6ff" radius={[4, 4, 0, 0]} />
          </BarChart>
        </ResponsiveContainer>
      </section>
      <section className="panel chart-panel">
        <h2>Boyut dağılımı</h2>
        <ResponsiveContainer width="100%" height={260}>
          <PieChart>
            <Pie data={stats.dimensionDistribution} dataKey="value" nameKey="name" outerRadius={92} label>
              {stats.dimensionDistribution.map((_, index) => <Cell key={index} fill={colors[index % colors.length]} />)}
            </Pie>
            <Tooltip contentStyle={{ background: "#111827", border: "1px solid #2b3b52" }} />
          </PieChart>
        </ResponsiveContainer>
      </section>
      <section className="panel wide">
        <h2>AI kullanım özeti</h2>
        <div className="summary-list">
          <div><span>Açıklama</span><strong>{stats.aiStats?.explanationCount || 0}</strong></div>
          <div><span>Girdi kontrolü</span><strong>{stats.aiStats?.validationCount || 0}</strong></div>
          <div><span>Metrik önerisi</span><strong>{stats.aiStats?.suggestionCount || 0}</strong></div>
          <div><span>En sık özellik</span><strong>{stats.aiStats?.mostUsedAIFeature || "-"}</strong></div>
        </div>
      </section>
      <section className="panel wide">
        <h2>Son hesaplamalar</h2>
        <div className="table-wrap">
          <table>
            <thead><tr><th>Başlık</th><th>Boyut</th><th>Durum</th><th>Süre</th><th>Tarih</th></tr></thead>
            <tbody>
              {stats.recentCalculations.map((item) => (
                <tr key={item.id}>
                  <td>{item.title}</td>
                  <td>{item.dimension}D</td>
                  <td><span className={`badge ${item.status}`}>{item.status}</span></td>
                  <td>{item.calculationTimeMs} ms</td>
                  <td>{new Date(item.createdAt).toLocaleString("tr-TR")}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        {!stats.recentCalculations.length && <div className="empty-state">Henüz hesaplama yok. Hesaplayıcı sayfasından ilk kaydı oluşturun.</div>}
      </section>
    </div>
  );
}
