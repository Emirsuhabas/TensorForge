# TensorForge Server

## Setup

```bash
cp .env.example .env
npm install
npm run check:env
npm run dev
```

Health check:

```bash
npm run health
```

The backend exposes auth, calculation, dashboard, health and AI REST APIs.

It also exposes protected admin APIs under `/api/admin/*` for role-based access control.

## Environment

Real persistence requires `MONGO_URI`. If it is missing or unreachable in development, the server runs in explicit memory demo mode. Production fails startup without `MONGO_URI`.

AI provider keys are backend-only:

- Gemini: `AI_PROVIDER=gemini` and `GEMINI_API_KEY=...`
- OpenAI: `AI_PROVIDER=openai` and `OPENAI_API_KEY=...`

Never commit `server/.env`.

## Admin Users

You can make a user an admin in either of two ways:

1. Add the email to `ADMIN_EMAILS` in `server/.env` before registration.
2. Promote an existing user:

```bash
node src/scripts/makeAdmin.js user@example.com
```

## Final Demo

For the final university demo, configure real MongoDB and at least one AI provider key, then verify:

```bash
curl http://localhost:5000/api/health
```
