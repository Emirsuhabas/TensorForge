import React from "react";
import { useEffect, useState } from "react";

import { getAdminAILogs } from "../api/admin.js";
import AdminShell from "../components/AdminShell.jsx";
import Loading from "../components/Loading.jsx";

export default function AdminAILogs() {
  const [data, setData] = useState([]);
  const [message, setMessage] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    getAdminAILogs()
      .then((res) => {
        setData(res.data || []);
        setMessage(res.message || "");
      })
      .catch((err) => setError(err.response?.data?.message || err.message || "AI kayıtları alınamadı."))
      .finally(() => setLoading(false));
  }, []);

  return (
    <AdminShell title="AI Logları" subtitle="AI etkileşim kayıtları">
      {error && <div className="error">{error}</div>}
      {loading ? <Loading label="AI kayıtları yükleniyor..." /> : (
        <section className="panel wide">
          {message && <div className="empty-state">{message}</div>}
          {!message && !data.length && <div className="empty-state">Henüz AI log kaydı yok.</div>}
          {data.length > 0 && (
            <div className="table-wrap">
              <table>
                <thead>
                  <tr><th>Kullanıcı</th><th>Tür</th><th>Sağlayıcı</th><th>Durum</th><th>Tarih</th><th>Yanıt Önizleme</th></tr>
                </thead>
                <tbody>
                  {data.map((item) => (
                    <tr key={item.id}>
                      <td>{item.user?.name || item.user?.email || "-"}</td>
                      <td>{item.type}</td>
                      <td>{item.provider}</td>
                      <td><span className={`badge ${item.status === "success" ? "success" : "error"}`}>{item.status}</span></td>
                      <td>{item.createdAt ? new Date(item.createdAt).toLocaleString("tr-TR") : "-"}</td>
                      <td><code>{item.responsePreview || "-"}</code></td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </section>
      )}
    </AdminShell>
  );
}
