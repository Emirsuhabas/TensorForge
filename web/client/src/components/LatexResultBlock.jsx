import React from "react";
import katex from "katex";

const LATEX_COMMANDS = [
  "frac",
  "left",
  "right",
  "sin",
  "cos",
  "tan",
  "theta",
  "phi",
  "lambda",
  "Gamma",
  "partial",
  "sqrt",
  "cdot",
  "sum",
  "begin",
  "end",
];

function normalizeLatex(value) {
  let normalized = String(value)
    .replace(/\r\n?/g, "\n")
    .replace(/Γ/g, "\\Gamma")
    .replace(/θ/g, "\\theta")
    .replace(/φ/g, "\\phi")
    .trim();

  if (normalized.startsWith("$$") && normalized.endsWith("$$")) {
    normalized = normalized.slice(2, -2).trim();
  } else if (normalized.startsWith("$") && normalized.endsWith("$")) {
    normalized = normalized.slice(1, -1).trim();
  }

  for (const command of LATEX_COMMANDS) {
    const pattern = new RegExp(`(^|[^\\\\A-Za-z])(${command})(?=\\b|\\{)`, "g");
    normalized = normalized.replace(pattern, `$1\\$2`);
  }

  return normalized;
}

function looksLikeMath(value) {
  return /\\[A-Za-z]+|[_^{}=&]|[=+\-*/<>]|[Γθφ]/.test(value);
}

function LatexLine({ value }) {
  const normalized = normalizeLatex(value);

  if (!normalized) return null;
  if (!looksLikeMath(normalized)) {
    return <div className="latex-line latex-fallback">{normalized}</div>;
  }

  try {
    const html = katex.renderToString(normalized, {
      displayMode: true,
      throwOnError: true,
      strict: false,
    });

    return <div className="latex-line" dangerouslySetInnerHTML={{ __html: html }} />;
  } catch (_error) {
    return <pre className="latex-line latex-fallback">{String(value)}</pre>;
  }
}

function renderValue(value, path) {
  if (value === null || value === undefined) {
    return <div className="latex-line latex-fallback">-</div>;
  }

  if (Array.isArray(value)) {
    if (value.length === 0) return <div className="latex-line latex-fallback">[]</div>;
    return (
      <div className="latex-collection">
        {value.map((item, index) => (
          <div className="latex-entry" key={`${path}-${index}`}>
            <span className="latex-entry-label">{index + 1}</span>
            <div className="latex-entry-value">{renderValue(item, `${path}-${index}`)}</div>
          </div>
        ))}
      </div>
    );
  }

  if (typeof value === "object") {
    const entries = Object.entries(value);
    if (entries.length === 0) return <div className="latex-line latex-fallback">{"{}"}</div>;
    return (
      <div className="latex-collection">
        {entries.map(([key, item]) => (
          <div className="latex-entry" key={`${path}-${key}`}>
            <span className="latex-entry-label">{key}</span>
            <div className="latex-entry-value">{renderValue(item, `${path}-${key}`)}</div>
          </div>
        ))}
      </div>
    );
  }

  return String(value)
    .split("\n")
    .map((line, index) => <LatexLine value={line} key={`${path}-line-${index}`} />);
}

export default function LatexResultBlock({ value }) {
  return <div className="latex-result">{renderValue(value, "result")}</div>;
}
