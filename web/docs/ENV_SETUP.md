# Environment Setup

## 1. Create `.env`

```bash
cd server
cp .env.example .env
```

## 2. Required Template

```env
PORT=5000
NODE_ENV=development

MONGO_URI=
JWT_SECRET=change_this_to_a_long_random_secret
CLIENT_URL=http://localhost:5173

AI_PROVIDER=gemini
GEMINI_API_KEY=
OPENAI_API_KEY=

AI_MODEL_GEMINI=gemini-1.5-flash
AI_MODEL_OPENAI=gpt-4o-mini
AI_DEFAULT_LANGUAGE=tr
AI_TIMEOUT_MS=30000
AI_MAX_INPUT_CHARS=12000

PYTHON_PATH=python
TENSOR_ENGINE_PATH=../tensor-engine/calculate.py
```

## 3. Important Rules

- Do not commit `.env`.
- Do not put real secrets in `.env.example`.
- Use a long random `JWT_SECRET`.
- For final demo, `MONGO_URI` must be configured.
- For AI explanation/report, add `GEMINI_API_KEY` or `OPENAI_API_KEY`.

## 4. Check Environment

```bash
cd server
npm run check:env
```

This prints whether values are configured without printing secret values.

## 5. Health Check

```bash
curl http://localhost:5000/api/health
```

Expected MongoDB mode:

```json
{
  "success": true,
  "status": "ok",
  "database": { "mode": "mongodb", "connected": true },
  "ai": { "provider": "gemini", "configured": true }
}
```

Development fallback:

```json
{
  "success": true,
  "status": "degraded",
  "database": {
    "mode": "memory",
    "connected": false,
    "warning": "Memory demo mode active. Data will not persist."
  }
}
```

## Final Project Checklist

- [ ] `MONGO_URI` added
- [ ] MongoDB connection successful
- [ ] Memory demo mode disabled for final demo
- [ ] `GEMINI_API_KEY` or `OPENAI_API_KEY` added
- [ ] AI explanation tested
- [ ] Dashboard shows real database stats
- [ ] `.env` is not committed
- [ ] `.env.example` is committed
