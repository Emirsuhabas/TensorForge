import {
  buildExplainPrompt,
  buildReportPrompt,
  buildSuggestionPrompt,
  buildValidationPrompt,
} from "../utils/aiPrompts.js";
import { safeJsonParse, truncateText } from "../utils/safeJson.js";
import { getAIConfig } from "../config/ai.js";
import { config as appConfig } from "../config/env.js";
import { aiError, aiNotConfiguredError, aiTimeoutError } from "../utils/aiErrors.js";

const blockedOutputs = new Set(["torsion", "torsionInvariant", "tDuality", "buscher"]);
const supportedOutputs = new Set([
  "inverseMetric",
  "metricDeterminant",
  "christoffel",
  "riemann",
  "riemannLow",
  "ricci",
  "ricciScalar",
  "einstein",
  "schouten",
  "weyl",
  "kretschmann",
  "pontryagin",
  "invariants",
  "geodesic",
  "validation",
]);

function providerConfig() {
  return getAIConfig();
}

function assertProviderReady(config) {
  if (!config.configured) throw aiNotConfiguredError();
}

async function fetchWithTimeout(url, options) {
  const timeoutMs = providerConfig().timeoutMs;
  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(), timeoutMs);
  try {
    return await fetch(url, { ...options, signal: controller.signal });
  } catch (error) {
    if (error.name === "AbortError") {
      throw aiTimeoutError();
    }
    throw error;
  } finally {
    clearTimeout(timeout);
  }
}

async function callGemini(prompt, config) {
  const endpoint = `https://generativelanguage.googleapis.com/v1beta/models/${config.model}:generateContent?key=${config.key}`;
  const response = await fetchWithTimeout(endpoint, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      contents: [{ parts: [{ text: prompt }] }],
      generationConfig: { temperature: 0.2, responseMimeType: "application/json" },
    }),
  });

  if (!response.ok) {
    const text = await response.text();
    throw aiError(`Gemini API hatası: ${response.status} ${truncateText(text, 500)}`, 502, "AI_PROVIDER_ERROR");
  }
  const data = await response.json();
  return {
    text: data.candidates?.[0]?.content?.parts?.map((part) => part.text || "").join("\n") || "",
    tokenUsage: data.usageMetadata || {},
  };
}

async function callOpenAI(prompt, config) {
  const response = await fetchWithTimeout("https://api.openai.com/v1/chat/completions", {
    method: "POST",
    headers: { "Content-Type": "application/json", Authorization: `Bearer ${config.key}` },
    body: JSON.stringify({
      model: config.model,
      messages: [
        { role: "system", content: "Return valid JSON only. You are a scientific tensor calculation assistant." },
        { role: "user", content: prompt },
      ],
      temperature: 0.2,
      response_format: { type: "json_object" },
    }),
  });

  if (!response.ok) {
    const text = await response.text();
    throw aiError(`OpenAI API hatası: ${response.status} ${truncateText(text, 500)}`, 502, "AI_PROVIDER_ERROR");
  }
  const data = await response.json();
  return {
    text: data.choices?.[0]?.message?.content || "",
    tokenUsage: data.usage || {},
  };
}

async function callProvider(prompt) {
  const config = providerConfig();
  assertProviderReady(config);
  const output = config.provider === "openai" ? await callOpenAI(prompt, config) : await callGemini(prompt, config);
  return { ...output, provider: config.provider, model: config.model, promptPreview: truncateText(prompt, 1200) };
}

function parseStructured(text, fallback) {
  const parsed = safeJsonParse(text, null);
  if (!parsed || typeof parsed !== "object") {
    return {
      ...fallback,
      warnings: [...(fallback.warnings || []), "AI yanıtı yapılandırılmış JSON formatında dönmedi."],
      interpretation: fallback.interpretation || text || "",
    };
  }
  return { ...fallback, ...parsed };
}

function matrixShapeValid(dimension, coordinates, metricMatrix) {
  const issues = [];
  if (!Number.isInteger(Number(dimension)) || Number(dimension) < 2) issues.push("Boyut en az 2 olmalı.");
  if (!Array.isArray(coordinates) || coordinates.length !== Number(dimension)) issues.push("Koordinat sayısı boyut ile eşleşmeli.");
  if (!Array.isArray(metricMatrix) || metricMatrix.length !== Number(dimension)) {
    issues.push("Metrik matrisi satır sayısı boyut ile eşleşmeli.");
  } else if (metricMatrix.some((row) => !Array.isArray(row) || row.length !== Number(dimension))) {
    issues.push("Metrik matrisi kare olmalı ve boyut ile eşleşmeli.");
  }
  return issues;
}

function deterministicValidation({ dimension, coordinates, metricMatrix }) {
  const issues = matrixShapeValid(Number(dimension), coordinates, metricMatrix);
  const suggestions = [];
  let symmetric = true;

  if (Array.isArray(metricMatrix)) {
    for (let i = 0; i < metricMatrix.length; i += 1) {
      for (let j = i + 1; j < metricMatrix.length; j += 1) {
        if (String(metricMatrix[i]?.[j] ?? "").replace(/\s+/g, "") !== String(metricMatrix[j]?.[i] ?? "").replace(/\s+/g, "")) {
          symmetric = false;
        }
      }
    }
  }

  const flat = Array.isArray(metricMatrix) ? metricMatrix.flat().join(" ") : "";
  if (flat.includes("^")) suggestions.push("SymPy için üs alma operatörü olarak ^ yerine ** kullanın.");
  if (/sen\(|cosinus\(|sinus\(/i.test(flat)) suggestions.push("Trigonometrik fonksiyonlarda sin(), cos() biçimini kullanın.");

  return {
    isLikelyValid: issues.length === 0 && symmetric,
    issues: symmetric ? issues : [...issues, "Metrik matrisi simetrik görünmüyor."],
    suggestions,
    detectedMetricType: detectKnownMetric({ dimension, coordinates, metricMatrix }),
    coordinateNotes: coordinates?.length ? `${coordinates.join(", ")} koordinatları ${dimension} boyutlu giriş için kullanılıyor.` : "",
    symmetryCheck: symmetric ? "Metrik simetrik görünüyor." : "Metrik simetrik görünmüyor; g_ij = g_ji kontrol edilmeli.",
  };
}

function normalizeMatrix(matrix) {
  return Array.isArray(matrix) ? matrix.map((row) => row.map((cell) => String(cell).replace(/\s+/g, ""))) : [];
}

function detectKnownMetric({ dimension, coordinates = [], metricMatrix = [] }) {
  const coords = coordinates.join(",").toLowerCase();
  const matrix = normalizeMatrix(metricMatrix);
  const flat = matrix.flat().join(",");
  if (Number(dimension) === 2 && coords.includes("r") && coords.includes("theta") && flat.includes("r**2")) return "2D polar metric";
  if (Number(dimension) === 4 && flat.includes("1-2*m/r")) return "Schwarzschild-like metric";
  if (Number(dimension) === 4 && flat === "-1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1") return "Minkowski metric";
  if (/a\(t\)\*\*2|a\*\*2/.test(flat) && coords.includes("t")) return "FLRW / Robertson-Walker-like metric";
  return "";
}

function sanitizeSuggestion(data, requestedDimension) {
  const dimension = Number(data.dimension || requestedDimension || 4);
  const coordinates = Array.isArray(data.coordinates) ? data.coordinates.map(String).slice(0, dimension) : [];
  const metricMatrix = Array.isArray(data.metricMatrix)
    ? data.metricMatrix.slice(0, dimension).map((row) => (Array.isArray(row) ? row.slice(0, dimension).map(String) : []))
    : [];
  const issues = matrixShapeValid(dimension, coordinates, metricMatrix);
  if (issues.length) throw aiError(`AI metrik önerisi geçersiz: ${issues.join(" ")}`, 502, "AI_INVALID_JSON");

  return {
    title: String(data.title || "AI metrik önerisi"),
    dimension,
    coordinates,
    metricMatrix,
    description: String(data.description || ""),
    assumptions: Array.isArray(data.assumptions) ? data.assumptions.map(String) : [],
    recommendedOutputs: Array.isArray(data.recommendedOutputs)
      ? data.recommendedOutputs.filter((id) => supportedOutputs.has(id) && !blockedOutputs.has(id))
      : ["inverseMetric", "christoffel", "riemann", "ricci", "ricciScalar", "einstein", "geodesic"],
  };
}

function builtinSuggestion(topic = "", dimension = 4) {
  const normalized = topic.toLowerCase();
  if (normalized.includes("minkowski")) {
    return sanitizeSuggestion({
      title: "4D Minkowski Metriği",
      dimension: 4,
      coordinates: ["t", "x", "y", "z"],
      metricMatrix: [["-1", "0", "0", "0"], ["0", "1", "0", "0"], ["0", "0", "1", "0"], ["0", "0", "0", "1"]],
      description: "Düz uzay-zaman için standart Minkowski metriği.",
      assumptions: ["c = 1 birimi kullanılmıştır."],
      recommendedOutputs: ["inverseMetric", "christoffel", "riemann", "ricci", "ricciScalar", "einstein", "geodesic"],
    }, 4);
  }
  if (normalized.includes("polar") || Number(dimension) === 2) {
    return sanitizeSuggestion({
      title: "2D Polar Metriği",
      dimension: 2,
      coordinates: ["r", "theta"],
      metricMatrix: [["1", "0"], ["0", "r**2"]],
      description: "Düzlemsel polar koordinatlar için iki boyutlu metrik.",
      assumptions: ["r > 0 varsayılır."],
      recommendedOutputs: ["inverseMetric", "christoffel", "riemann", "ricci", "ricciScalar", "geodesic"],
    }, 2);
  }
  if (normalized.includes("schwarzschild")) {
    return sanitizeSuggestion({
      title: "4D Schwarzschild Metriği",
      dimension: 4,
      coordinates: ["t", "r", "theta", "phi"],
      metricMatrix: [
        ["-(1-2*M/r)", "0", "0", "0"],
        ["0", "1/(1-2*M/r)", "0", "0"],
        ["0", "0", "r**2", "0"],
        ["0", "0", "0", "r**2*sin(theta)**2"],
      ],
      description: "Küresel simetrik, statik vakum çözümü için Schwarzschild metriği.",
      assumptions: ["c = G = 1 birimleri kullanılmıştır.", "M kütle parametresidir."],
      recommendedOutputs: ["inverseMetric", "christoffel", "riemann", "ricci", "ricciScalar", "einstein", "kretschmann", "geodesic"],
    }, 4);
  }
  return null;
}

export async function explainCalculation({ calculation, level = "student" }) {
  const prompt = buildExplainPrompt(calculation, level, appConfig.ai.defaultLanguage, appConfig.ai.maxInputChars);
  const provider = await callProvider(prompt);
  const data = parseStructured(provider.text, {
    summary: "Hesaplama sonucu AI tarafından yorumlandı.",
    interpretation: provider.text,
    importantComponents: [],
    physicalMeaning: "",
    warnings: ["AI yorumu eğitim amaçlıdır; sembolik sonuç ayrıca doğrulanmalıdır."],
    latexFriendlyExplanation: "",
  });
  return { success: true, provider: provider.provider, model: provider.model, promptPreview: provider.promptPreview, tokenUsage: provider.tokenUsage, data };
}

export async function validateMetricInput({ dimension, coordinates, metricMatrix }) {
  const deterministic = deterministicValidation({ dimension, coordinates, metricMatrix });
  if (deterministic.issues.length > 0) {
    return { success: true, provider: "deterministic", model: "backend-rules", promptPreview: "", tokenUsage: {}, data: deterministic };
  }
  if (!providerConfig().configured) {
    return {
      success: true,
      provider: "deterministic",
      model: "backend-rules",
      promptPreview: "",
      tokenUsage: {},
      data: {
        ...deterministic,
        warnings: ["AI servisi yapılandırılmadığı için yalnızca deterministik backend kontrolü yapıldı."],
        suggestions: [...(deterministic.suggestions || []), "Daha ayrıntılı kavramsal kontrol için GEMINI_API_KEY veya OPENAI_API_KEY ekleyin."],
      },
    };
  }

  const prompt = buildValidationPrompt({ dimension, coordinates, metricMatrix }, deterministic, appConfig.ai.defaultLanguage, appConfig.ai.maxInputChars);
  const provider = await callProvider(prompt);
  const data = parseStructured(provider.text, deterministic);
  return { success: true, provider: provider.provider, model: provider.model, promptPreview: provider.promptPreview, tokenUsage: provider.tokenUsage, data: { ...deterministic, ...data } };
}

export async function suggestMetric({ topic, dimension = 4, language = "tr" }) {
  const builtin = builtinSuggestion(topic, Number(dimension));
  if (builtin) {
    return { success: true, provider: "builtin", model: "known-metric-presets", promptPreview: "", tokenUsage: {}, data: builtin };
  }

  const prompt = buildSuggestionPrompt({ topic, dimension, language });
  const provider = await callProvider(prompt);
  const parsed = safeJsonParse(provider.text, null);
  if (!parsed) throw aiError("AI metrik önerisi geçerli JSON formatında dönmedi.", 502, "AI_INVALID_JSON");
  const data = sanitizeSuggestion(parsed, Number(dimension));
  return { success: true, provider: provider.provider, model: provider.model, promptPreview: provider.promptPreview, tokenUsage: provider.tokenUsage, data };
}

export async function generateReportSummary({ calculation }) {
  const prompt = buildReportPrompt(calculation, appConfig.ai.defaultLanguage, appConfig.ai.maxInputChars);
  const provider = await callProvider(prompt);
  const data = parseStructured(provider.text, {
    title: calculation.title || "Tensor hesaplama özeti",
    shortSummary: "",
    method: "TensorForge sembolik tensor motoru kullanıldı.",
    results: "",
    interpretation: provider.text,
    possibleUseInReport: "",
  });
  return { success: true, provider: provider.provider, model: provider.model, promptPreview: provider.promptPreview, tokenUsage: provider.tokenUsage, data };
}
