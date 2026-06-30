import React from "react";
import { useEffect, useState } from "react";

import api from "../api/axios.js";
import { deleteDemoCalculation, getDemoCalculations } from "../api/localDemo.js";
import { useAuth } from "../context/AuthContext.jsx";
import { AppLink } from "../context/NavigationContext.jsx";

export default function History() {
  const { user } = useAuth();
  const [items, setItems] = useState([]);
  const [query, setQuery] = useState("");

  function load() {
    api.get("/calculations", { params: { q: query } })
      .then((res) => setItems(res.data.calculations))
      .catch((err) => {
        if (err.response) return;
        const all = getDemoCalculations(user?.id);
        setItems(query ? all.filter((item) => item.title.toLowerCase().includes(query.toLowerCase())) : all);
      });
  }

  useEffect(() => {
    load();
  }, []);

  async function remove(id) {
    try {
      await api.delete(`/calculations/${id}`);
    } catch (err) {
      if (!err.response) deleteDemoCalculation(user?.id, id);
    }
    load();
  }

  return (
    <section className="panel wide">
      <div className="section-head">
        <div><h1>TensorForge Geçmişi</h1><p>MongoDB’de kullanıcıya bağlı kayıtlar.</p></div>
        <div className="inline-actions"><input placeholder="Ara" value={query} onChange={(e) => setQuery(e.target.value)} /><button className="ghost-button" onClick={load}>Filtrele</button></div>
      </div>
      <div className="table-wrap">
        <table>
          <thead><tr><th>Başlık</th><th>Boyut</th><th>Çıktılar</th><th>Durum</th><th></th></tr></thead>
          <tbody>
            {items.map((item) => (
              <tr key={item._id}>
                <td><AppLink to={`/results/${item._id}`}>{item.title}</AppLink></td>
                <td>{item.dimension}D</td>
                <td>{item.selectedOutputs.join(", ")}</td>
                <td><span className={`badge ${item.status}`}>{item.status}</span></td>
                <td><button className="danger-button" onClick={() => remove(item._id)}>Sil</button></td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      {!items.length && <div className="empty-state">Henüz hesaplama yok.</div>}
    </section>
  );
}
