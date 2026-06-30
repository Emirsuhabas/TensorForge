# TensorForge API

Base URL: `http://localhost:5000/api`

Protected endpoints require `Authorization: Bearer <token>`.

## System

### GET `/health`
Auth: public

Returns database, AI and tensor engine status without exposing secrets.

MongoDB mode:

```json
{
  "success": true,
  "status": "ok",
  "environment": "development",
  "database": { "mode": "mongodb", "connected": true, "status": "connected" },
  "ai": { "provider": "gemini", "model": "gemini-1.5-flash", "configured": true },
  "tensorEngine": { "configured": true, "pythonPath": "configured", "enginePath": "configured" }
}
```

Development memory mode:

```json
{
  "success": true,
  "status": "degraded",
  "database": {
    "mode": "memory",
    "connected": false,
    "status": "memory",
    "warning": "MongoDB URI missing. Running in MEMORY DEMO MODE. Data will be lost after server restart."
  },
  "ai": {
    "provider": "gemini",
    "configured": false,
    "warning": "AI API key missing."
  }
}
```

## Auth

### POST `/auth/register`
Auth: public

Body:

```json
{ "name": "Ada Lovelace", "email": "ada@example.com", "password": "secret123" }
```

Response:

```json
{ "token": "jwt", "user": { "id": "...", "name": "Ada Lovelace", "email": "ada@example.com" } }
```

### POST `/auth/login`
Auth: public

Body:

```json
{ "email": "ada@example.com", "password": "secret123" }
```

### POST `/auth/logout`
Auth: required

Frontend note: remove the token from local storage.

### GET `/auth/me`
Auth: required

Returns the current user.

## Calculations

### POST `/calculations`
Auth: required

Body:

```json
{
  "title": "Minkowski test",
  "dimension": 4,
  "coordinates": ["t", "x", "y", "z"],
  "metricMatrix": [["-1", "0", "0", "0"], ["0", "1", "0", "0"], ["0", "0", "1", "0"], ["0", "0", "0", "1"]],
  "selectedOutputs": ["christoffel", "ricci", "ricciScalar", "einstein"]
}
```

Response includes saved MongoDB calculation and raw Python engine output.

### GET `/calculations`
Auth: required

Query: optional `q` title search.

### GET `/calculations/:id`
Auth: required

Returns a saved calculation owned by the user.

### DELETE `/calculations/:id`
Auth: required

Deletes a saved calculation owned by the user.

## Dashboard

### GET `/dashboard/stats`
Auth: required

Returns dynamic dashboard data computed from MongoDB:

```json
{
  "totalCalculations": 3,
  "avgCalculationTime": 42,
  "aiExplanationCount": 1,
  "aiStats": {
    "totalAIInteractions": 4,
    "explanationCount": 1,
    "validationCount": 1,
    "suggestionCount": 1,
    "reportSummaryCount": 1,
    "latestAIInteractionDate": "2026-05-27T12:00:00.000Z",
    "mostUsedAIFeature": "explain"
  },
  "outputDistribution": [{ "name": "ricci", "value": 3 }],
  "dimensionDistribution": [{ "name": "4D", "value": 3 }],
  "recentCalculations": []
}
```

## AI

### POST `/ai/explain`
Auth: required

Body:

```json
{ "calculationId": "...", "level": "student" }
```

Response:

```json
{
  "success": true,
  "data": {
    "summary": "Hesaplama kısa özeti",
    "interpretation": "Tensor sonucunun eğitsel yorumu",
    "importantComponents": ["Ricci tensor bileşenleri sıfır"],
    "physicalMeaning": "Koşullar altında vakum çözümü yorumu yapılabilir.",
    "warnings": ["AI yorumu sembolik doğrulamanın yerine geçmez."],
    "latexFriendlyExplanation": "R_{ij}=0 ..."
  }
}
```

Frontend usage: Calculator sonuç bölümündeki `AI ile Açıkla` butonu bu endpoint'i çağırır. Kullanıcı yalnızca kendi hesaplaması için açıklama alabilir.

### POST `/ai/validate-input`
Auth: required

Body:

```json
{
  "dimension": 4,
  "coordinates": ["t", "r", "theta", "phi"],
  "metricMatrix": [
    ["-(1-2*M/r)", "0", "0", "0"],
    ["0", "1/(1-2*M/r)", "0", "0"],
    ["0", "0", "r**2", "0"],
    ["0", "0", "0", "r**2*sin(theta)**2"]
  ]
}
```

Response:

```json
{
  "success": true,
  "data": {
    "isLikelyValid": true,
    "issues": [],
    "suggestions": [],
    "detectedMetricType": "Schwarzschild-like metric",
    "coordinateNotes": "t, r, theta, phi koordinatları kullanılıyor.",
    "symmetryCheck": "Metrik simetrik görünüyor."
  }
}
```

### POST `/ai/suggest-metric`
Auth: required

Body:

```json
{ "topic": "Schwarzschild metric", "dimension": 4, "language": "tr" }
```

Response:

```json
{
  "success": true,
  "data": {
    "title": "4D Schwarzschild Metriği",
    "dimension": 4,
    "coordinates": ["t", "r", "theta", "phi"],
    "metricMatrix": [
      ["-(1-2*M/r)", "0", "0", "0"],
      ["0", "1/(1-2*M/r)", "0", "0"],
      ["0", "0", "r**2", "0"],
      ["0", "0", "0", "r**2*sin(theta)**2"]
    ],
    "description": "Küresel simetrik vakum çözümü.",
    "assumptions": ["c = G = 1"],
    "recommendedOutputs": ["inverseMetric", "christoffel", "riemann", "ricci", "ricciScalar", "einstein"]
  }
}
```

Frontend usage: AI Asistan sayfasındaki `Metrik Öner` sekmesi bu endpoint'i çağırır. Öneri `Hesaplayıcıya Aktar` ile Calculator formuna taşınır.

### POST `/ai/report-summary`
Auth: required

Body:

```json
{ "calculationId": "..." }
```

Response:

```json
{
  "success": true,
  "data": {
    "title": "Schwarzschild hesabı",
    "shortSummary": "Kısa akademik özet",
    "method": "SymPy tabanlı tensor motoru kullanıldı.",
    "results": "Ana tensor sonuçları",
    "interpretation": "Eğitsel yorum",
    "possibleUseInReport": "Raporda kullanılabilecek metin"
  }
}
```

AI keys are read only on the backend from `.env`. Missing API key returns a controlled error:

```json
{
  "success": false,
  "message": "AI servisi yapılandırılmamış. Lütfen server/.env dosyasına GEMINI_API_KEY veya OPENAI_API_KEY ekleyin.",
  "code": "AI_NOT_CONFIGURED"
}
```
