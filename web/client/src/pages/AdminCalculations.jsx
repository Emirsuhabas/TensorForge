import React from "react";
import { useEffect, useState } from "react";

import { deleteAdminCalculation, getAdminCalculations } from "../api/admin.js";
import AdminShell from "../components/AdminShell.jsx";
import Loading from "../components/Loading.jsx";

export default function AdminCalculations() {
  const [data, setData] = useState([]);
  const [filters, setFilters] = useState({ status: "", userId: "", page: 1, limit: 25 });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  function load() {
    setLoading(true);
    setError("");
    getAdminCalculations(filters)
      .then((res) => setData(res.data || []))
      .catch((err) => setError(err.response?.data?.message || err.message || "Hesaplamalar alınamadı."))
      .finally(() => setLoading(false));
  }

  useEffect(() => {
    load();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  async function remove(id) {
    if (!window.confirm("Bu hesaplamayı silmek istediğine emin misin?")) return;
    try {
      await deleteAdminCalculation(id);
      load();
    } catch (err) {
      setError(err.response?.data?.message || err.message || "Hesaplama silinemedi.");
    }
  }

  return (
    <AdminShell title="Hesaplamalar" subtitle="Tüm kullanıcıların kayıtları">
      {error && <div className="error">{error}</div>}
      <section className="panel wide">
        <div className="section-head">
          <div><h2>Hesaplama Tablosu</h2><p>Filtreleme ve silme işlemleri</p></div>
          <div className="inline-actions">
            <input placeholder="Kullanıcı ID" value={filters.userId} onChange={(e) => setFilters({ ...filters, userId: e.target.value })} />
            <input placeholder="Durum" value={filters.status} onChange={(e) => setFilters({ ...filters, status: e.target.value })} />
            <button className="ghost-button" type="button" onClick={load}>Filtrele</button>
          </div>
        </div>
        {loading ? <Loading label="Hesaplamalar yükleniyor..." /> : (
          <div className="table-wrap">
            <table>
              <thead>
                <tr><th>Kullanıcı</th><th>Başlık</th><th>Boyut</th><th>Çıktılar</th><th>Durum</th><th>Süre</th><th>Tarih</th><th></th></tr>
              </thead>
              <tbody>
                {data.map((item) => (
                  <tr key={item.id}>
                    <td>{item.user?.name || item.user?.email || "-"}</td>
                    <td>{item.title}</td>
                    <td>{item.dimension}D</td>
                    <td>{(item.selectedOutputs || []).join(", ")}</td>
                    <td><span className={`badge ${item.status}`}>{item.status}</span></td>
                    <td>{item.calculationTimeMs} ms</td>
                    <td>{item.createdAt ? new Date(item.createdAt).toLocaleString("tr-TR") : "-"}</td>
                    <td><button className="danger-button" type="button" onClick={() => remove(item.id)}>Sil</button></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </AdminShell>
  );
}
