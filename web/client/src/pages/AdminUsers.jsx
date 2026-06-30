import React from "react";
import { useEffect, useState } from "react";

import { getAdminUsers, updateAdminUserRole } from "../api/admin.js";
import AdminShell from "../components/AdminShell.jsx";
import Loading from "../components/Loading.jsx";

export default function AdminUsers() {
  const [data, setData] = useState([]);
  const [meta, setMeta] = useState({ total: 0, page: 1, limit: 25 });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  function load() {
    setLoading(true);
    setError("");
    getAdminUsers({ page: meta.page, limit: meta.limit })
      .then((res) => {
        setData(res.data || []);
        setMeta((current) => ({ ...current, total: res.total || 0, page: res.page || current.page, limit: res.limit || current.limit }));
      })
      .catch((err) => setError(err.response?.data?.message || err.message || "Kullanıcılar alınamadı."))
      .finally(() => setLoading(false));
  }

  useEffect(() => {
    load();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  async function changeRole(userId, role) {
    try {
      await updateAdminUserRole(userId, role);
      load();
    } catch (err) {
      setError(err.response?.data?.message || err.message || "Rol güncellenemedi.");
    }
  }

  return (
    <AdminShell title="Kullanıcılar" subtitle="Rol yönetimi ve kullanıcı listesi">
      {error && <div className="error">{error}</div>}
      {loading ? <Loading label="Kullanıcılar yükleniyor..." /> : (
        <section className="panel wide">
          <div className="section-head">
            <div><h2>Kullanıcı Listesi</h2><p>Toplam {meta.total} kullanıcı</p></div>
          </div>
          <div className="table-wrap">
            <table>
              <thead>
                <tr><th>Ad</th><th>E-posta</th><th>Rol</th><th>Hesaplama</th><th>Tarih</th><th></th></tr>
              </thead>
              <tbody>
                {data.map((user) => (
                  <tr key={user.id}>
                    <td>{user.name}</td>
                    <td>{user.email}</td>
                    <td><span className={`badge ${user.role === "admin" ? "success" : ""}`}>{user.role}</span></td>
                    <td>{user.calculationCount || 0}</td>
                    <td>{user.createdAt ? new Date(user.createdAt).toLocaleString("tr-TR") : "-"}</td>
                    <td className="admin-actions">
                      {user.role !== "admin" ? (
                        <button className="primary-button" type="button" onClick={() => changeRole(user.id, "admin")}>Admin Yap</button>
                      ) : (
                        <button className="ghost-button" type="button" onClick={() => changeRole(user.id, "user")}>User Yap</button>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      )}
    </AdminShell>
  );
}
