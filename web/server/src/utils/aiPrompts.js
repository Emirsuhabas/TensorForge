import { truncateText } from "./safeJson.js";

const outputNames = {
  inverseMetric: "Ters metrik g^ij",
  metricDeterminant: "Metrik determinantı",
  christoffel: "Christoffel sembolleri",
  riemann: "Riemann tensörü",
  riemannLow: "Riemann alt indis",
  ricci: "Ricci tensörü",
  ricciTensor: "Ricci tensörü",
  ricciScalar: "Ricci skaleri",
  einstein: "Einstein tensörü",
  einsteinTensor: "Einstein tensörü",
  schouten: "Schouten tensörü",
  weyl: "Weyl tensörü",
  kretschmann: "Kretschmann skaleri",
  pontryagin: "Chern-Pontryagin invariantı",
  chernPontryagin: "Chern-Pontryagin invariantı",
  invariants: "Genel invariantlar",
  generalInvariants: "Genel invariantlar",
  geodesic: "Geodezik denklemler",
  physicalValidation: "Fiziksel doğrulama",
  validation: "Fiziksel doğrulama",
};

function outputList(selectedOutputs = []) {
  return selectedOutputs.map((item) => outputNames[item] || item).join(", ");
}

export function buildExplainPrompt(calculation, level = "student", language = "tr", maxChars = 12000) {
  const payload = {
    title: calculation.title,
    dimension: calculation.dimension,
    coordinates: calculation.coordinates,
    selectedOutputs: calculation.selectedOutputs,
    selectedOutputNames: outputList(calculation.selectedOutputs),
    metadata: {
      status: calculation.status,
      calculationTimeMs: calculation.calculationTimeMs,
      nonZeroComponents: calculation.nonZeroComponents,
      warnings: calculation.warnings || [],
    },
    results: calculation.results || {},
  };

  return `Sen TensorForge icin bilimsel ve egitsel bir diferansiyel geometri asistanisin.
Dil: ${language === "tr" ? "Turkce" : language}
Kullanici seviyesi: ${level}

Kurallar:
- Sembolik hesaplama sonucu Python/SymPy tensor motorundan gelmistir; AI sonucu hesaplamanin yerine gecmez.
- Eksik cikti uydurma. Sadece verilen sonuc ve secilen ciktilari yorumla.
- Ricci veya Einstein tensoru sifirsa bunu "kosullar altinda" yorumla, kesin fiziksel iddia kurma.
- Cevabi sadece gecerli JSON olarak don.

JSON semasi:
{
  "summary": "string",
  "interpretation": "string",
  "importantComponents": ["string"],
  "physicalMeaning": "string",
  "warnings": ["string"],
  "latexFriendlyExplanation": "string"
}

Hesaplama verisi:
${truncateText(payload, maxChars)}`;
}

export function buildValidationPrompt(payload, deterministic, language = "tr", maxChars = 12000) {
  return `Sen TensorForge icin metrik girdisi kontrol eden bilimsel asistansin.
Dil: ${language === "tr" ? "Turkce" : language}

Deterministik kontroller once yapildi. Fatal hatalar varsa bunlari destekle; asla yok sayma.
AI gorevi: kavramsal yorum, bilinen metrik benzerligi, koordinat notlari, supheli sembolik yazim onerileri.
Torsion, T-Duality veya Buscher onermeyeceksin.
Cevabi sadece gecerli JSON olarak don.

JSON semasi:
{
  "isLikelyValid": true,
  "issues": [],
  "suggestions": [],
  "detectedMetricType": "",
  "coordinateNotes": "",
  "symmetryCheck": ""
}

Deterministik kontrol:
${truncateText(deterministic, 2500)}

Girdi:
${truncateText(payload, maxChars)}`;
}

export function buildSuggestionPrompt({ topic, dimension, language = "tr" }, maxChars = 12000) {
  return `Sen TensorForge icin egitsel metrik sablonu oneren bilimsel asistansin.
Dil: ${language === "tr" ? "Turkce" : language}
Konu: ${topic}
Boyut: ${dimension}

Kurallar:
- Python/SymPy uyumlu metrik matrisi don: **, sin(), cos(), exp().
- Cevap kesinlikle JSON olsun.
- Torsion, T-Duality, Buscher veya bunlarla ilgili cikti onerme.
- recommendedOutputs sadece su id'lerden olussun:
inverseMetric, metricDeterminant, christoffel, riemann, riemannLow, ricci, ricciScalar, einstein, schouten, weyl, kretschmann, pontryagin, invariants, geodesic, validation

JSON semasi:
{
  "title": "",
  "dimension": ${dimension},
  "coordinates": [],
  "metricMatrix": [],
  "description": "",
  "assumptions": [],
  "recommendedOutputs": []
}

Ek baglam:
${truncateText({ topic, dimension, language }, maxChars)}`;
}

export function buildReportPrompt(calculation, language = "tr", maxChars = 12000) {
  const payload = {
    title: calculation.title,
    dimension: calculation.dimension,
    coordinates: calculation.coordinates,
    selectedOutputs: calculation.selectedOutputs,
    results: calculation.results || {},
    metadata: {
      calculationTimeMs: calculation.calculationTimeMs,
      nonZeroComponents: calculation.nonZeroComponents,
      warnings: calculation.warnings || [],
    },
  };

  return `TensorForge icin universite proje raporuna eklenebilecek kisa akademik hesaplama ozeti hazirla.
Dil: ${language === "tr" ? "Turkce" : language}
AI hesaplamanin yerine gecmez; sembolik motor sonucunu egitsel dille ozetler.
Cevabi sadece gecerli JSON olarak don.

JSON semasi:
{
  "title": "string",
  "shortSummary": "string",
  "method": "string",
  "results": "string",
  "interpretation": "string",
  "possibleUseInReport": "string"
}

Hesaplama verisi:
${truncateText(payload, maxChars)}`;
}
