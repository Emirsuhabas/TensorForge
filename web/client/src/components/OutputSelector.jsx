import React from "react";

export const outputs = [
  { id: "inverseMetric", label: "Ters metrik g^ij", group: "Temel Geometri" },
  { id: "metricDeterminant", label: "Metrik determinantı", group: "Temel Geometri" },
  { id: "christoffel", label: "Christoffel (Γ)", group: "Temel Geometri" },
  { id: "riemann", label: "Riemann tensörü", group: "Temel Geometri" },
  { id: "riemannLow", label: "Riemann alt indis", group: "Temel Geometri" },
  { id: "ricci", label: "Ricci tensörü", group: "Eğrilik" },
  { id: "ricciScalar", label: "Ricci skaleri", group: "Eğrilik" },
  { id: "einstein", label: "Einstein tensörü", group: "Eğrilik" },
  { id: "schouten", label: "Schouten tensörü", group: "Eğrilik" },
  { id: "weyl", label: "Weyl tensörü", group: "Eğrilik" },
  { id: "kretschmann", label: "Kretschmann skaleri", group: "İnvariantlar ve Fizik" },
  { id: "pontryagin", label: "Chern-Pontryagin", group: "İnvariantlar ve Fizik" },
  { id: "invariants", label: "Genel invariantlar", group: "İnvariantlar ve Fizik" },
  { id: "geodesic", label: "Geodezik denklemler", group: "İnvariantlar ve Fizik" },
  { id: "validation", label: "Fiziksel doğrulama", group: "İnvariantlar ve Fizik" },
];

export default function OutputSelector({ selected, onChange }) {
  function toggle(key) {
    onChange(selected.includes(key) ? selected.filter((item) => item !== key) : [...selected, key]);
  }

  const grouped = outputs.reduce((acc, item) => {
    acc[item.group] = acc[item.group] || [];
    acc[item.group].push(item);
    return acc;
  }, {});

  return (
    <div className="output-groups">
      {Object.entries(grouped).map(([group, items]) => (
        <section className="output-group" key={group}>
          <h3>{group}</h3>
          <div className="check-grid">
            {items.map((item) => (
              <label key={item.id} className={`check-tile ${selected.includes(item.id) ? "selected" : ""}`}>
                <input type="checkbox" checked={selected.includes(item.id)} onChange={() => toggle(item.id)} />
                {item.label}
              </label>
            ))}
          </div>
        </section>
      ))}
    </div>
  );
}
