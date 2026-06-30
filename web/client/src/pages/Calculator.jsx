import React from "react";
import { useEffect, useMemo, useState } from "react";

import api from "../api/axios.js";
import { explainCalculation, validateMetricInput } from "../api/ai.js";
import { saveDemoCalculation } from "../api/localDemo.js";
import Loading from "../components/Loading.jsx";
import MetricMatrixInput from "../components/MetricMatrixInput.jsx";
import OutputSelector, { outputs } from "../components/OutputSelector.jsx";
import ResultViewer from "../components/ResultViewer.jsx";
import { useAuth } from "../context/AuthContext.jsx";
import { useNavigation } from "../context/NavigationContext.jsx";

const presets = {
  minkowski: { label: "4D Minkowski", dimension: 4, coordinates: "t, x, y, z", matrix: [["-1", "0", "0", "0"], ["0", "1", "0", "0"], ["0", "0", "1", "0"], ["0", "0", "0", "1"]] },
  schwarzschild: { label: "4D Schwarzschild", dimension: 4, coordinates: "t, r, theta, phi", matrix: [["-(1-2*M/r)", "0", "0", "0"], ["0", "1/(1-2*M/r)", "0", "0"], ["0", "0", "r**2", "0"], ["0", "0", "0", "r**2*sin(theta)**2"]] },
  polar: { label: "2D Polar", dimension: 2, coordinates: "r, theta", matrix: [["1", "0"], ["0", "r**2"]] },
  custom: { label: "Özel", dimension: 4, coordinates: "t, x, y, z", matrix: [["-1", "0", "0", "0"], ["0", "1", "0", "0"], ["0", "0", "1", "0"], ["0", "0", "0", "1"]] },
};

const recommendedOutputs = ["inverseMetric", "christoffel", "riemann", "ricci", "ricciScalar", "einstein", "geodesic"];

function emptyMatrix(size) {
  return Array.from({ length: size }, () => Array.from({ length: size }, () => "0"));
}

function identityMatrix(size) {
  return Array.from({ length: size }, (_, i) => Array.from({ length: size }, (__, j) => (i === j ? "1" : "0")));
}

export default function Calculator() {
  const { navigate } = useNavigation();
  const { user } = useAuth();
  const [title, setTitle] = useState("Minkowski smoke calculation");
  const [dimension, setDimension] = useState(4);
  const [coordinates, setCoordinates] = useState("t, x, y, z");
  const [matrix, setMatrix] = useState(presets.minkowski.matrix);
  const [selectedOutputs, setSelectedOutputs] = useState(recommendedOutputs);
  const [activePreset, setActivePreset] = useState("minkowski");
  const [mirrorSymmetric, setMirrorSymmetric] = useState(true);
  const [lastCalculation, setLastCalculation] = useState(null);
  const [activeResultKey, setActiveResultKey] = useState("summary");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [aiExplanation, setAiExplanation] = useState(null);
  const [aiValidation, setAiValidation] = useState(null);
  const [aiLoading, setAiLoading] = useState("");
  const [aiError, setAiError] = useState("");

  const coordinateList = useMemo(() => coordinates.split(",").map((item) => item.trim()).filter(Boolean), [coordinates]);
  const validationErrors = useMemo(() => {
    const issues = [];
    if (dimension < 2 || dimension > 6) issues.push("Boyut 2 ile 6 arasında olmalı.");
    if (coordinateList.length !== dimension) issues.push("Koordinat sayısı boyut ile eşleşmeli.");
    if (matrix.length !== dimension || matrix.some((row) => row.length !== dimension)) issues.push("Metrik matrisi boyut ile eşleşmeli.");
    if (!selectedOutputs.length) issues.push("En az bir çıktı seçilmeli.");
    return issues;
  }, [dimension, coordinateList, matrix, selectedOutputs]);

  useEffect(() => {
    const pending = window.localStorage.getItem("tf_pending_metric");
    if (!pending) return;
    try {
      const data = JSON.parse(pending);
      if (data?.dimension && data?.coordinates && data?.metricMatrix) {
        setTitle(data.title || "AI metric suggestion");
        setDimension(Number(data.dimension));
        setCoordinates(Array.isArray(data.coordinates) ? data.coordinates.join(", ") : String(data.coordinates));
        setMatrix(data.metricMatrix);
        setSelectedOutputs(data.recommendedOutputs?.length ? data.recommendedOutputs : recommendedOutputs);
        setActivePreset("custom");
      }
    } catch (_error) {
      setAiError("AI önerisi hesaplayıcıya aktarılamadı.");
    } finally {
      window.localStorage.removeItem("tf_pending_metric");
    }
  }, []);

  function changeDimension(next) {
    setDimension(next);
    setActivePreset("custom");
    setMatrix(identityMatrix(next));
  }

  function applyPreset(key) {
    const preset = presets[key];
    setDimension(preset.dimension);
    setCoordinates(preset.coordinates);
    setMatrix(preset.matrix);
    setTitle(`${preset.label} calculation`);
    setActivePreset(key);
  }

  function resetIdentity() {
    setActivePreset("custom");
    setMatrix(identityMatrix(dimension));
  }

  function clearMatrix() {
    setActivePreset("custom");
    setMatrix(emptyMatrix(dimension));
  }

  function symmetrizeMatrix() {
    const next = matrix.map((row) => [...row]);
    for (let i = 0; i < dimension; i += 1) {
      for (let j = i + 1; j < dimension; j += 1) {
        next[j][i] = next[i][j];
      }
    }
    setMatrix(next);
  }

  async function submit(event) {
    event.preventDefault();
    setError("");
    setAiError("");
    setAiExplanation(null);
    if (validationErrors.length) return setError(validationErrors[0]);
    setLoading(true);
    try {
      const res = await api.post("/calculations", { title, dimension, coordinates: coordinateList, metricMatrix: matrix, selectedOutputs, simplify: true });
      setLastCalculation(res.data.calculation);
      setActiveResultKey("summary");
    } catch (err) {
      if (err.response) setError(err.response?.data?.message || "Hesaplama başarısız.");
      else {
        const calculation = saveDemoCalculation(user?.id, { title, dimension, coordinates: coordinateList, metricMatrix: matrix, selectedOutputs });
        setLastCalculation(calculation);
        setActiveResultKey("summary");
      }
    } finally {
      setLoading(false);
    }
  }

  async function runAiValidation() {
    setAiError("");
    setAiValidation(null);
    setAiLoading("validate");
    try {
      const response = await validateMetricInput({ dimension, coordinates: coordinateList, metricMatrix: matrix });
      setAiValidation(response);
    } catch (err) {
      setAiError(err.message || "AI kontrolü başarısız.");
    } finally {
      setAiLoading("");
    }
  }

  async function runAiExplanation() {
    if (!lastCalculation?._id) {
      setAiError("Lütfen önce hesaplama yapın.");
      return;
    }
    setAiError("");
    setAiExplanation(null);
    setAiLoading("explain");
    try {
      const response = await explainCalculation(lastCalculation._id, "student");
      setAiExplanation(response);
    } catch (err) {
      setAiError(err.message || "AI açıklaması oluşturulamadı.");
    } finally {
      setAiLoading("");
    }
  }

  const resultKeys = lastCalculation ? Object.keys(lastCalculation.results || {}) : [];
  const selectedResult = activeResultKey === "summary"
    ? lastCalculation
    : lastCalculation ? { ...lastCalculation, results: { [activeResultKey]: lastCalculation.results?.[activeResultKey] } } : null;

  return (
    <form className="workbench-page" onSubmit={submit}>
      <header className="calculator-hero">
        <div>
          <h1>Tensor Hesaplayıcı</h1>
          <p>GR & Curvature computation module</p>
        </div>
        <div className="hero-badges">
          <span>{dimension}D metrik</span>
          <span>SymPy engine</span>
          <span>AI hazır</span>
          <span>Geçmişe kaydedilir</span>
        </div>
      </header>

      <div className="workbench-grid">
        <aside className="workbench-panel left-panel">
          <div className="panel-title">
            <span>Uzay Parametreleri</span>
            <small>{activePreset === "custom" ? "Özel" : presets[activePreset]?.label}</small>
          </div>

          <div className="preset-chips">
            {Object.entries(presets).map(([key, preset]) => (
              <button type="button" key={key} className={activePreset === key ? "active" : ""} onClick={() => applyPreset(key)}>
                <strong>{preset.label}</strong>
                <small>{preset.dimension}D</small>
              </button>
            ))}
          </div>

          <div className="field-list">
            <label>
              <span>Hesaplama başlığı</span>
              <input value={title} onChange={(e) => setTitle(e.target.value)} placeholder="Başlık" />
            </label>
            <label>
              <span>Boyut n</span>
              <input type="number" min="2" max="6" value={dimension} onChange={(e) => changeDimension(Number(e.target.value))} />
            </label>
            <label>
              <span>Koordinatlar</span>
              <input value={coordinates} onChange={(e) => setCoordinates(e.target.value)} />
            </label>
          </div>

          <div className={validationErrors.length ? "validation-box warning" : "validation-box success"}>
            <strong>{validationErrors.length ? "Kontrol gerekli" : "Girdi hazır"}</strong>
            <p>{validationErrors[0] || "Koordinatlar ve matris boyutu uyumlu."}</p>
          </div>
          <button className="ghost-button ai-check-button" type="button" disabled={aiLoading === "validate"} onClick={runAiValidation}>
            {aiLoading === "validate" ? "AI kontrol ediyor..." : "AI ile Kontrol Et"}
          </button>
          {aiValidation && (
            <div className={aiValidation.isLikelyValid ? "ai-panel compact success" : "ai-panel compact warning"}>
              <strong>{aiValidation.detectedMetricType || (aiValidation.isLikelyValid ? "AI kontrolü olumlu" : "AI uyarısı")}</strong>
              <p>{aiValidation.symmetryCheck}</p>
              {aiValidation.issues?.length > 0 && <p>{aiValidation.issues.join(" ")}</p>}
              {aiValidation.suggestions?.length > 0 && <p>{aiValidation.suggestions.join(" ")}</p>}
            </div>
          )}
          <p className="syntax-help">Python/SymPy syntax: `**`, `sin()`, `cos()`, `exp()`</p>
        </aside>

        <section className="workbench-panel center-panel">
          <div className="panel-title">
            <span>Metrik Tensör</span>
            <small>g_ij editor</small>
          </div>

          <div className="matrix-toolbar">
            <button type="button" onClick={() => setMatrix(identityMatrix(dimension))}>Matris Oluştur</button>
            <button type="button" onClick={resetIdentity}>Birim matris</button>
            <button type="button" onClick={symmetrizeMatrix}>Simetrikleştir</button>
            <button type="button" onClick={clearMatrix}>Matrisi temizle</button>
            <label>
              <input type="checkbox" checked={mirrorSymmetric} onChange={(e) => setMirrorSymmetric(e.target.checked)} />
              Simetrik yansıt
            </label>
          </div>

          <MetricMatrixInput dimension={dimension} matrix={matrix} onChange={setMatrix} coordinates={coordinateList} mirror={mirrorSymmetric} />

          {dimension >= 5 && <div className="validation-box warning"><strong>Yüksek karmaşıklık</strong><p>5D ve üzeri sembolik hesaplamalar daha uzun sürebilir.</p></div>}
          {error && <div className="error">{error}</div>}

          <div className="action-bar">
            <button className="primary-button" disabled={loading || validationErrors.length > 0}>{loading ? "Hesaplanıyor..." : "Hesapla"}</button>
            <button className="ghost-button" type="button" onClick={resetIdentity}>Temizle</button>
            {loading && <Loading label="SymPy hesaplaması çalışıyor..." />}
          </div>
        </section>

        <aside className="workbench-panel output-side-panel">
          <div className="panel-title">
            <span>Hesaplanacak Çıktılar</span>
            <small>{selectedOutputs.length} / {outputs.length} seçili</small>
          </div>
          <div className="output-actions">
            <button type="button" onClick={() => setSelectedOutputs(recommendedOutputs)}>Önerilenleri Seç</button>
            <button type="button" onClick={() => setSelectedOutputs(outputs.map((item) => item.id))}>Tümünü Seç</button>
            <button type="button" onClick={() => setSelectedOutputs([])}>Temizle</button>
          </div>
          <OutputSelector selected={selectedOutputs} onChange={setSelectedOutputs} />
        </aside>
      </div>

      <section className="results-console">
        <div className="console-header">
          <div className="panel-title">
            <span>Sonuçlar</span>
            <small>{loading ? "hesaplanıyor" : lastCalculation ? "başarılı" : "beklemede"}</small>
          </div>
        </div>

        {!lastCalculation && !loading && (
          <div className="preview-empty console-empty">
            <strong>Henüz hesaplama yapılmadı</strong>
            <p>Parametreleri girip hesaplama başlatın.</p>
          </div>
        )}

        {loading && <Loading label="Tensor bileşenleri hesaplanıyor..." />}

        {lastCalculation && (
          <>
            <div className="result-tabs">
              <button type="button" className={activeResultKey === "summary" ? "active" : ""} onClick={() => setActiveResultKey("summary")}>Özet</button>
              {resultKeys.map((key) => (
                <button type="button" key={key} className={activeResultKey === key ? "active" : ""} onClick={() => setActiveResultKey(key)}>{key}</button>
              ))}
              <button type="button" className={activeResultKey === "json" ? "active" : ""} onClick={() => setActiveResultKey("json")}>JSON</button>
            </div>
            <div className="preview-box console-box">
              {activeResultKey === "summary" ? (
                <div className="summary-list">
                  <div><span>Başlık</span><strong>{lastCalculation.title}</strong></div>
                  <div><span>Boyut</span><strong>{lastCalculation.dimension}D</strong></div>
                  <div><span>Süre</span><strong>{lastCalculation.calculationTimeMs} ms</strong></div>
                  <div><span>Çıktılar</span><strong>{resultKeys.length}</strong></div>
                </div>
              ) : activeResultKey === "json" ? (
                <pre>{JSON.stringify(lastCalculation, null, 2)}</pre>
              ) : (
                <ResultViewer calculation={selectedResult} />
              )}
            </div>
            <div className="result-actions console-actions">
              <button type="button" onClick={() => navigator.clipboard?.writeText(Object.values(lastCalculation.results || {}).join("\n\n"))}>LaTeX Kopyala</button>
              <button type="button" onClick={() => navigator.clipboard?.writeText(JSON.stringify(lastCalculation, null, 2))}>JSON Kopyala</button>
              <button type="button" disabled={aiLoading === "explain"} onClick={runAiExplanation}>{aiLoading === "explain" ? "AI açıklıyor..." : "AI ile Açıkla"}</button>
              <button type="button" onClick={() => navigate(`/results/${lastCalculation._id}`)}>Tam Ekran</button>
            </div>
            {aiExplanation && (
              <div className="ai-panel explanation">
                <div className="panel-title">
                  <span>AI Açıklaması</span>
                  <small>eğitsel yorum</small>
                </div>
                <div className="ai-grid">
                  <section>
                    <h3>Özet</h3>
                    <p>{aiExplanation.summary}</p>
                  </section>
                  <section>
                    <h3>Yorum</h3>
                    <p>{aiExplanation.interpretation}</p>
                  </section>
                  <section>
                    <h3>Fiziksel Anlam</h3>
                    <p>{aiExplanation.physicalMeaning || "AI fiziksel yorum üretmedi."}</p>
                  </section>
                  <section>
                    <h3>Önemli Bileşenler</h3>
                    <ul>{(aiExplanation.importantComponents || []).map((item) => <li key={item}>{item}</li>)}</ul>
                  </section>
                </div>
                {aiExplanation.warnings?.length > 0 && <div className="validation-box warning"><strong>Uyarılar</strong><p>{aiExplanation.warnings.join(" ")}</p></div>}
                {aiExplanation.latexFriendlyExplanation && <pre>{aiExplanation.latexFriendlyExplanation}</pre>}
              </div>
            )}
          </>
        )}
        {aiError && <div className="error ai-error">{aiError}</div>}
      </section>
    </form>
  );
}
