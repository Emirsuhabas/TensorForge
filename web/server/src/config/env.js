import dotenv from "dotenv";
import path from "path";
import { fileURLToPath } from "url";

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const envPath = path.resolve(__dirname, "..", "..", ".env");

dotenv.config({ path: envPath });

const placeholderValues = new Set([
  "",
  "PASTE_YOUR_MONGODB_URI_HERE",
  "PASTE_YOUR_GEMINI_API_KEY_HERE",
  "PASTE_A_LONG_RANDOM_SECRET_HERE",
  "change_this_secret",
  "change_this_to_a_long_random_secret",
  "your_key_here",
  "your_key_here_or_empty",
  "optional",
]);

function readString(name, fallback = "") {
  const value = process.env[name];
  return value === undefined || value === null ? fallback : String(value).trim();
}

function readNumber(name, fallback) {
  const value = Number(process.env[name]);
  return Number.isFinite(value) ? value : fallback;
}

export function isPlaceholder(value) {
  const normalized = String(value || "").trim();
  return placeholderValues.has(normalized) || normalized.toLowerCase().includes("change_this");
}

function statusFor(value) {
  if (!String(value || "").trim()) return "missing";
  if (isPlaceholder(value)) return "placeholder";
  return "configured";
}

function maskSecret(value) {
  if (!value || isPlaceholder(value)) return statusFor(value);
  if (value.length <= 8) return "configured";
  return `${value.slice(0, 3)}...${value.slice(-3)}`;
}

const nodeEnv = readString("NODE_ENV", "development");
const mongoUri = readString("MONGO_URI", "");
const jwtSecret = readString("JWT_SECRET", "");
const adminEmails = readString("ADMIN_EMAILS", "")
  .split(",")
  .map((email) => email.trim().toLowerCase())
  .filter(Boolean);
const aiProvider = readString("AI_PROVIDER", "gemini").toLowerCase() === "openai" ? "openai" : "gemini";
const geminiKey = readString("GEMINI_API_KEY", "");
const openaiKey = readString("OPENAI_API_KEY", "");
const pythonPath = readString("PYTHON_PATH", "python");
const tensorEngineScript = readString("TENSOR_ENGINE_PATH", "../tensor-engine/calculate.py");

export const config = {
  port: readNumber("PORT", 5000),
  nodeEnv,
  isProduction: nodeEnv === "production",
  isDevelopment: nodeEnv !== "production",
  clientUrl: readString("CLIENT_URL", "http://localhost:5173"),
  mongo: {
    uri: mongoUri,
    configured: Boolean(mongoUri) && !isPlaceholder(mongoUri),
    isPlaceholder: isPlaceholder(mongoUri),
  },
  jwt: {
    secret: jwtSecret,
    configured: Boolean(jwtSecret) && !isPlaceholder(jwtSecret),
    isPlaceholder: isPlaceholder(jwtSecret),
  },
  adminEmails,
  ai: {
    provider: aiProvider,
    geminiKey,
    openaiKey,
    configured: aiProvider === "openai" ? Boolean(openaiKey) && !isPlaceholder(openaiKey) : Boolean(geminiKey) && !isPlaceholder(geminiKey),
    modelGemini: readString("AI_MODEL_GEMINI", "gemini-1.5-flash"),
    modelOpenAI: readString("AI_MODEL_OPENAI", "gpt-4o-mini"),
    defaultLanguage: readString("AI_DEFAULT_LANGUAGE", "tr"),
    timeoutMs: readNumber("AI_TIMEOUT_MS", 30000),
    maxInputChars: readNumber("AI_MAX_INPUT_CHARS", 12000),
  },
  adminEmails,
  tensorEngine: {
    pythonPath,
    scriptPath: tensorEngineScript,
    configured: Boolean(pythonPath && tensorEngineScript),
  },
};

// Backward-compatible aliases used by existing services.
config.mongoUri = config.mongo.uri;
config.jwtSecret = config.jwt.secret || "tensorforge-development-only-secret";
config.pythonPath = config.tensorEngine.pythonPath;
config.tensorEnginePath = config.tensorEngine.scriptPath;

export function isProduction() {
  return config.isProduction;
}

export function isJwtConfigured() {
  return config.jwt.configured;
}

export function isMongoConfigured() {
  return config.mongo.configured;
}

export function selectedAIProvider() {
  return config.ai.provider;
}

export function selectedAIModel() {
  return selectedAIProvider() === "openai" ? config.ai.modelOpenAI : config.ai.modelGemini;
}

export function selectedAIKey() {
  return selectedAIProvider() === "openai" ? config.ai.openaiKey : config.ai.geminiKey;
}

export function isAIConfigured() {
  return config.ai.configured;
}

export function isAdminEmail(email) {
  return config.adminEmails.includes(String(email || "").trim().toLowerCase());
}

export function validateStartupConfig() {
  const warnings = [];
  if (!config.jwt.configured) {
    if (config.isProduction) throw new Error("JWT_SECRET must be configured in production and cannot be a placeholder.");
    warnings.push("JWT_SECRET is missing or placeholder. Replace it before the final demo.");
    if (!config.jwt.secret) process.env.JWT_SECRET = config.jwtSecret;
  }

  if (!config.mongo.configured) {
    if (config.isProduction) throw new Error("MONGO_URI must be configured in production and cannot be a placeholder.");
    warnings.push("MONGO_URI is missing or placeholder. Development will use MEMORY DEMO MODE.");
  }

  if (!config.ai.configured) warnings.push("AI provider key is missing or placeholder. Provider AI endpoints will return AI_NOT_CONFIGURED.");
  return warnings;
}

export function envValueStatus(name) {
  return statusFor(readString(name, ""));
}

export function publicEnvStatus() {
  return {
    nodeEnv: config.nodeEnv,
    port: config.port,
    mongoUri: statusFor(config.mongo.uri),
    jwtSecret: statusFor(config.jwt.secret),
    adminEmails: config.adminEmails.length ? "configured" : "empty",
    aiProvider: selectedAIProvider(),
    aiModel: selectedAIModel(),
    geminiKey: statusFor(config.ai.geminiKey),
    openaiKey: statusFor(config.ai.openaiKey),
    aiConfigured: config.ai.configured,
    pythonPath: config.tensorEngine.pythonPath ? config.tensorEngine.pythonPath : "missing",
    tensorEnginePath: config.tensorEngine.scriptPath ? config.tensorEngine.scriptPath : "missing",
  };
}

export function logStartupSummary() {
  console.log("TensorForge configuration");
  console.log(`- NODE_ENV: ${config.nodeEnv}`);
  console.log(`- PORT: ${config.port}`);
  console.log(`- MONGO_URI: ${maskSecret(config.mongo.uri)}`);
  console.log(`- JWT_SECRET: ${config.jwt.configured ? "configured" : statusFor(config.jwt.secret)}`);
  console.log(`- AI_PROVIDER: ${selectedAIProvider()}`);
  console.log(`- AI_MODEL: ${selectedAIModel()}`);
  console.log(`- AI_KEY: ${config.ai.configured ? "configured" : statusFor(selectedAIKey())}`);
  console.log(`- TENSOR_ENGINE_PATH: ${config.tensorEngine.configured ? "configured" : "missing"}`);
}
