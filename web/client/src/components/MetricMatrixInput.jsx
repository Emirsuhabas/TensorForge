import React from "react";

export default function MetricMatrixInput({ dimension, matrix, onChange, coordinates = [], mirror = false }) {
  function update(i, j, value) {
    const next = matrix.map((row) => [...row]);
    next[i][j] = value;
    if (mirror && i !== j) next[j][i] = value;
    onChange(next);
  }

  return (
    <div className={`matrix-wrap matrix-d${dimension}`} style={{ "--matrix-size": dimension }}>
      <div className="matrix" style={{ gridTemplateColumns: `var(--matrix-label-size) repeat(${dimension}, minmax(0, 1fr))` }}>
        <div className="matrix-corner">g_ij</div>
        {Array.from({ length: dimension }).map((_, j) => (
          <div className="matrix-label" key={`head-${j}`}>{coordinates[j] || `x${j}`}</div>
        ))}
        {Array.from({ length: dimension }).map((_, i) => (
          <React.Fragment key={`row-${i}`}>
            <div className="matrix-label row-label">{coordinates[i] || `x${i}`}</div>
            {Array.from({ length: dimension }).map((__, j) => (
              <input
                key={`${i}-${j}`}
                value={matrix[i]?.[j] ?? "0"}
                onChange={(event) => update(i, j, event.target.value)}
                aria-label={`g ${i} ${j}`}
              />
            ))}
          </React.Fragment>
        ))}
      </div>
    </div>
  );
}
