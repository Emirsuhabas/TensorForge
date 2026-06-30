import React from "react";

import LatexResultBlock from "./LatexResultBlock.jsx";

const resultLabels = {
  inverseMetric: ["Ters Metrik", "g^ij"],
  metricDeterminant: ["Metrik Determinantı", "det(g)"],
  christoffel: ["Christoffel Sembolleri", "Γ"],
  riemann: ["Riemann Tensörü", "R"],
  riemannLow: ["Alt İndisli Riemann", "R_ijkl"],
  ricci: ["Ricci Tensörü", "Rij"],
  ricciScalar: ["Ricci Skaleri", "R"],
  einstein: ["Einstein Tensörü", "Gij"],
  schouten: ["Schouten Tensörü", "Pij"],
  weyl: ["Weyl Tensörü", "C"],
  kretschmann: ["Kretschmann Skaleri", "K"],
  pontryagin: ["Chern-Pontryagin", "P"],
  invariants: ["Genel İnvariantlar", "I"],
  geodesic: ["Geodezik Denklemler", "x¨"],
  validation: ["Doğrulama", "✓"],
};

export default function ResultViewer({ calculation }) {
  if (!calculation) return null;
  const entries = Object.entries(calculation.results || {});

  return (
    <div className="result-stack">
      {entries.length === 0 ? (
        <div className="empty-state">Sonuç bulunamadı.</div>
      ) : (
        entries.map(([key, value]) => (
          <section className="result-block" key={key}>
            <div className="result-title">
              <span>{resultLabels[key]?.[0] || key}</span>
              <small>{resultLabels[key]?.[1] || "tensor"}</small>
            </div>
            <LatexResultBlock value={value} />
          </section>
        ))
      )}
    </div>
  );
}
