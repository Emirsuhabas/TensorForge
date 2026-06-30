import React from "react";
import { useMemo, useState } from "react";

import { explainCalculation, generateReportSummary, suggestMetric, validateMetricInput } from "../api/ai.js";
import { useNavigation } from "../context/NavigationContext.jsx";

const tabs = [
  { id: "suggest", label: "Metrik Öner" },
  { id: "validate", label: "Girdi Kontrolü" },
  { id: "explain", label: "Sonuç Açıklama" },
  { id: "report", label: "Rapor Özeti" },
];

function parseCoordinates(value) {
  return value.split(",").map((item) => item.trim()).filter(Boolean);
}

function identityMatrix(size) {
  return Array.from({ length: size }, (_, i) => Array.from({ length: size }, (__, j) => (i === j ? "1" : "0")));
}

export default function AIAssistant() {
  const { navigate } = useNavigation();
  const [activeTab, setActiveTab] = useState("suggest");
  const [topic, setTopic] = useState("Schwarzschild metric");
  const [dimension, setDimension] = useState(4);
  const [calculationId, setCalculationId] = useState("");
  const [coordinates, setCoordinates] = useState("t, r, theta, phi");
  const [matrixText, setMatrixText] = useState(JSON.stringify(identityMatrix(4), null, 2));
  const [loading, setLoading] = useState("");
  const [error, setError] = useState("");
  const [result, setResult] = useState(null);

  const parsedMatrix = useMemo(() => {
    try {
      const parsed = JSON.parse(matrixText);
      return Array.isArray(parsed) ? parsed : [];
    } catch (_error) {
      return [];
    }
  }, [matrixText]);

  async function run(action) {
    setError("");
    setResult(null);
    setLoading(action);
    try {
      if (action === "suggest") {
        setResult(await suggestMetric({ topic, dimension, language: "tr" }));
      } else if (action === "validate") {
        setResult(await validateMetricInput({ dimension, coordinates: parseCoordinates(coordinates), metricMatrix: parsedMatrix }));
      } else if (action === "explain") {
        setResult(await explainCalculation(calculationId, "student"));
      } else if (action === "report") {
        setResult(await generateReportSummary(calculationId));
      }
    } catch (err) {
      setError(err.message || "AI işlemi tamamlanamadı.");
    } finally {
      setLoading("");
    }
  }

  function transferSuggestion() {
    if (!result?.metricMatrix) return;
    window.localStorage.setItem("tf_pending_metric", JSON.stringify(result));
    navigate("/calculator");
  }

  return (
    <div className="ai-assistant-page">
      <header className="calculator-hero compact">
        <div>
          <h1>TensorForge</h1>
          <p>Akıllı yardımcı araçlar ve backend kontrollü bilimsel analiz</p>
        </div>
        <div className="hero-badges">
          <span>Backend API</span>
          <span>Gizli anahtar</span>
          <span>MongoDB kayıt</span>
        </div>
      </header>

      <section className="workbench-panel ai-workspace">
        <div className="result-tabs ai-tabs">
          {tabs.map((tab) => (
            <button type="button" key={tab.id} className={activeTab === tab.id ? "active" : ""} onClick={() => { setActiveTab(tab.id); setResult(null); setError(""); }}>
              {tab.label}
            </button>
          ))}
        </div>

        {activeTab === "suggest" && (
          <div className="ai-form-grid">
            <label>
              <span>Metrik konusu</span>
              <input value={topic} onChange={(event) => setTopic(event.target.value)} placeholder="Schwarzschild metric" />
            </label>
            <label>
              <span>Boyut</span>
              <input type="number" min="2" max="6" value={dimension} onChange={(event) => setDimension(Number(event.target.value))} />
            </label>
            <button className="primary-button" type="button" disabled={loading === "suggest"} onClick={() => run("suggest")}>
              {loading === "suggest" ? "Öneri hazırlanıyor..." : "Metrik Öner"}
            </button>
          </div>
        )}

        {activeTab === "validate" && (
          <div className="ai-form-grid wide">
            <label>
              <span>Boyut</span>
              <input type="number" min="2" max="6" value={dimension} onChange={(event) => setDimension(Number(event.target.value))} />
            </label>
            <label>
              <span>Koordinatlar</span>
              <input value={coordinates} onChange={(event) => setCoordinates(event.target.value)} />
            </label>
            <label className="span-2">
              <span>Metrik matrisi JSON</span>
              <textarea value={matrixText} onChange={(event) => setMatrixText(event.target.value)} rows="8" />
            </label>
            <button className="primary-button" type="button" disabled={loading === "validate"} onClick={() => run("validate")}>
              {loading === "validate" ? "Kontrol ediliyor..." : "AI ile Kontrol Et"}
            </button>
          </div>
        )}

        {(activeTab === "explain" || activeTab === "report") && (
          <div className="ai-form-grid">
            <label>
              <span>Hesaplama ID</span>
              <input value={calculationId} onChange={(event) => setCalculationId(event.target.value)} placeholder="Mongo calculation id" />
            </label>
            <button className="primary-button" type="button" disabled={loading === activeTab || !calculationId} onClick={() => run(activeTab)}>
              {activeTab === "explain" ? "AI ile Açıkla" : "Rapor Özeti Oluştur"}
            </button>
          </div>
        )}

        {error && <div className="error ai-error">{error}</div>}

        {result && (
          <div className="ai-panel explanation">
            <div className="panel-title">
              <span>AI Çıktısı</span>
              <button type="button" onClick={() => navigator.clipboard?.writeText(JSON.stringify(result, null, 2))}>Kopyala</button>
            </div>

            {result.title && <h2>{result.title}</h2>}
            {result.summary && <p><strong>Özet:</strong> {result.summary}</p>}
            {result.shortSummary && <p><strong>Kısa özet:</strong> {result.shortSummary}</p>}
            {result.interpretation && <p><strong>Yorum:</strong> {result.interpretation}</p>}
            {result.physicalMeaning && <p><strong>Fiziksel yorum:</strong> {result.physicalMeaning}</p>}
            {result.description && <p>{result.description}</p>}
            {result.detectedMetricType && <p><strong>Algılanan metrik:</strong> {result.detectedMetricType}</p>}
            {result.symmetryCheck && <p><strong>Simetri:</strong> {result.symmetryCheck}</p>}
            {result.coordinateNotes && <p>{result.coordinateNotes}</p>}
            {result.issues?.length > 0 && <div className="validation-box warning"><strong>Sorunlar</strong><p>{result.issues.join(" ")}</p></div>}
            {result.suggestions?.length > 0 && <div className="validation-box success"><strong>Öneriler</strong><p>{result.suggestions.join(" ")}</p></div>}
            {result.assumptions?.length > 0 && <p><strong>Varsayımlar:</strong> {result.assumptions.join(" ")}</p>}
            {result.coordinates && result.metricMatrix && (
              <>
                <pre>{JSON.stringify({ coordinates: result.coordinates, metricMatrix: result.metricMatrix, recommendedOutputs: result.recommendedOutputs }, null, 2)}</pre>
                <button className="ghost-button" type="button" onClick={transferSuggestion}>Hesaplayıcıya Aktar</button>
              </>
            )}
            {result.method && <p><strong>Yöntem:</strong> {result.method}</p>}
            {result.results && <p><strong>Sonuçlar:</strong> {result.results}</p>}
            {result.possibleUseInReport && <pre>{result.possibleUseInReport}</pre>}
            <small>AI çıktısı eğitim amaçlıdır; sembolik tensor motoru sonucu ayrıca esas alınmalıdır.</small>
          </div>
        )}
      </section>
    </div>
  );
}
