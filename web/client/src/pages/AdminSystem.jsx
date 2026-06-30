import React from "react";
import { useEffect, useState } from "react";

import { getAdminSystem } from "../api/admin.js";
import AdminShell from "../components/AdminShell.jsx";
import Loading from "../components/Loading.jsx";

export default function AdminSystem() {
  const [data, setData] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    getAdminSystem()
      .then(setData)
      .catch((err) => setError(err.response?.data?.message || err.message || "Sistem durumu alınamadı."));
  }, []);

  return (
    <AdminShell title="Sistem" subtitle="Sağlık ve yapılandırma özeti">
      {error && <div className="error">{error}</div>}
      {!data && !error && <Loading label="Sistem durumu yükleniyor..." />}
      {data && (
        <section className="panel wide">
          <div className="summary-list">
            <div><span>Veritabanı</span><strong>{data.databaseMode}</strong></div>
            <div><span>DB bağlı</span><strong>{data.databaseConnected ? "Evet" : "Hayır"}</strong></div>
            <div><span>AI</span><strong>{data.aiConfigured ? "Hazır" : "Kapalı"}</strong></div>
            <div><span>JWT</span><strong>{data.jwtConfigured ? "Hazır" : "Eksik"}</strong></div>
            <div><span>Tensor Engine</span><strong>{data.tensorEngineConfigured ? "Hazır" : "Eksik"}</strong></div>
            <div><span>Ortam</span><strong>{data.nodeEnvironment}</strong></div>
            <div><span>Uptime</span><strong>{Math.round(data.uptime || 0)} sn</strong></div>
          </div>
        </section>
      )}
    </AdminShell>
  );
}
