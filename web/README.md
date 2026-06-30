# TensorForge

Web-Based Differential Geometry and General Relativity Tensor Analysis Platform.

This project converts the original PyQt5 TensorForge desktop application into a full-stack web project for Web Design and Programming coursework. The scientific SymPy calculation logic is exposed through a Python command-line tensor engine, called by a Node.js backend and used from a React frontend.

## Features

- React + Vite frontend
- Node.js + Express REST API
- MongoDB persistence with Mongoose
- Register, login, logout and JWT-protected pages
- Tensor calculation form with presets
- Python SymPy tensor engine called from backend
- Saved calculation history
- Dynamic dashboard with charts and table data from MongoDB
- Server-side AI endpoints for explanation, validation, metric suggestion and report summary
- Role-based admin panel
- Responsive dark scientific UI

## Folder Structure

```text
TensorForge Web/
├── client/
├── server/
├── tensor-engine/
├── docs/
├── tests/
├── src/                  # archived original PyQt source
├── christoffer_gui.py    # archived original launcher
└── README.md
```

## Tech Stack

Frontend: React, Vite, Axios, Recharts, CSS. Routing is handled with a small local navigation context to keep the app simple and stable for coursework delivery.

Backend: Node.js, Express, Mongoose, JWT, bcrypt, express-validator.

Database: MongoDB or MongoDB Atlas.

AI: Gemini or OpenAI from backend only. Missing provider keys return controlled backend errors; known metric suggestions can still use deterministic built-in presets.

Scientific engine: Python and SymPy.

## Setup

### 1. One-command local startup

First time only:

```bash
cd ~/Desktop/"TensorForge Web"
npm run install:all
```

Then start both apps from the project root:

```bash
cd ~/Desktop/"TensorForge Web"
npm run check:env
npm run dev
```

This starts both:
- Backend: `http://localhost:5010`
- Frontend: `http://localhost:5173`

Do not press `Ctrl+Z`. Use `Ctrl+C` to stop the servers.

### 2. Backend

```bash
cd server
cp .env.example .env
npm install
npm run dev
```

Edit `server/.env`:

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

Check configuration:

```bash
cd server
npm run check:env
curl http://localhost:5000/api/health
```

For the final demo, add a real `MONGO_URI` and either `GEMINI_API_KEY` or `OPENAI_API_KEY`.

### 3. Frontend

```bash
cd client
cp .env.example .env
npm install
npm run dev
```

Open `http://127.0.0.1:5173/login`.

### 4. Tensor Engine

Install Python dependencies:

```bash
pip install sympy
```

Run a sample:

```bash
python3 tensor-engine/calculate.py tensor-engine/examples/minkowski.json
```

## API Endpoints

Auth:

- `POST /api/auth/register`
- `POST /api/auth/login`
- `POST /api/auth/logout`
- `GET /api/auth/me`

Calculations:

- `POST /api/calculations`
- `GET /api/calculations`
- `GET /api/calculations/:id`
- `DELETE /api/calculations/:id`

Dashboard:

- `GET /api/dashboard/stats`

AI:

- `POST /api/ai/explain`
- `POST /api/ai/validate-input`
- `POST /api/ai/suggest-metric`
- `POST /api/ai/report-summary`

Detailed API documentation is in `docs/API.md`.

## AI Integration

The React frontend never calls Gemini or OpenAI directly. It calls backend routes under `/api/ai/*`. The backend reads API keys from environment variables, limits prompt size, parses structured JSON responses and stores AI interaction records in MongoDB through the `AIInteraction` model.

AI setup:

1. Put the provider key in `server/.env`.
2. Use `AI_PROVIDER=gemini` with `GEMINI_API_KEY`, or `AI_PROVIDER=openai` with `OPENAI_API_KEY`.
3. Restart the backend.
4. Create a calculation and click `AI ile Açıkla` in Calculator.

Detailed AI architecture and demo script: `docs/AI_INTEGRATION.md`.

Environment and database setup:

- `docs/ENV_SETUP.md`
- `docs/MONGODB_SETUP.md`

## Dashboard

Dashboard cards, charts and recent calculation table are computed from real MongoDB records. No dashboard chart value is hardcoded.

## Testing

Python tensor engine:

```bash
python3 -m pytest tests
```

Manual backend flow:

1. Register a user.
2. Login and copy JWT token.
3. Create a calculation with `/api/calculations`.
4. Fetch `/api/dashboard/stats`.

Frontend:

```bash
cd client
npm run build
```

## Deployment Notes

Frontend target: Vercel or Netlify.

Backend target: Render or Railway.

Database: MongoDB Atlas.

Set these production environment variables on the hosting platform: `MONGO_URI`, `JWT_SECRET`, `CLIENT_URL`, `PYTHON_PATH`, `TENSOR_ENGINE_PATH`, and AI API keys if used.

In production, the backend will not silently fall back to memory mode. `MONGO_URI` and a real `JWT_SECRET` are required.

## Admin Access

To make an account admin without editing the database manually:

1. Open `server/.env`
2. Add your email to `ADMIN_EMAILS`
   ```env
   ADMIN_EMAILS=your_email@example.com
   ```
3. Register with that email, or use the helper script for an existing account:
   ```bash
   cd server
   npm run make:admin -- your_email@example.com
   ```
4. Log in again.
5. The `Admin` menu appears only for admin users.

## Known Limitations

- Heavy symbolic metrics can be slow; web calculation dimension is limited to 6 by validation.
- Provider-backed AI explanation/report generation requires `GEMINI_API_KEY` or `OPENAI_API_KEY`; missing keys produce a friendly controlled error instead of crashing the app.
- The clean submission folder contains only `client/`, `server/`, `tensor-engine/`, `docs/`, `tests/`, `README.md`, and `.gitignore`.
- If MongoDB is unavailable locally, the backend starts in memory demo mode so the project can still be demonstrated in the browser.
- Visible product branding uses `TensorForge`. The internal AI feature names remain as feature labels such as `AI ile Açıkla`.
