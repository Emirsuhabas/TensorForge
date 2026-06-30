import React from "react";
import { useEffect, useState } from "react";

import api from "../api/axios.js";
import { demoExplain, getDemoCalculation } from "../api/localDemo.js";
import Loading from "../components/Loading.jsx";
import ResultViewer from "../components/ResultViewer.jsx";
import { useAuth } from "../context/AuthContext.jsx";

export default function ResultDetail({ id }) {
  const { user } = useAuth();
  const [calculation, setCalculation] = useState(null);
  const [explanation, setExplanation] = useState("");
  const [loadingAI, setLoadingAI] = useState(false);

  useEffect(() => {
    api.get(`/calculations/${id}`)
      .then((res) => setCalculation(res.data.calculation))
      .catch((err) => {
        if (!err.response) setCalculation(getDemoCalculation(user?.id, id));
      });
  }, [id, user]);

  async function explain() {
    setLoadingAI(true);
    try {
      const res = await api.post("/ai/explain", { calculationId: id, level: "student" });
      setExplanation(res.data.explanation || res.data.summary);
    } catch (err) {
      if (!err.response) setExplanation(demoExplain(calculation).explanation);
    }
    setLoadingAI(false);
  }

  if (!calculation) return <Loading label="Sonuç yükleniyor..." />;

  return (
    <div className="result-layout">
      <section className="panel wide result-shell">
        <div className="section-head">
          <div>
            <h1>{calculation.title}</h1>
            <p>{calculation.dimension}D | {calculation.calculationTimeMs} ms | {calculation.nonZeroComponents} non-zero component</p>
          </div>
          <button className="primary-button" onClick={explain} disabled={loadingAI}>{loadingAI ? "AI çalışıyor..." : "AI ile açıkla"}</button>
        </div>
        <ResultViewer calculation={calculation} />
      </section>
      {explanation && (
        <section className="panel wide">
          <h2>AI Açıklaması</h2>
          <p className="ai-text">{explanation}</p>
        </section>
      )}
    </div>
  );
}
