import { publicEnvStatus, validateStartupConfig } from "../config/env.js";

const status = publicEnvStatus();
const warnings = validateStartupConfig();

console.log("TensorForge Environment Check");
console.log("");
console.log(`NODE_ENV: ${status.nodeEnv}`);
console.log(`PORT: ${status.port}`);
console.log("");
console.log("MongoDB:");
console.log(`- MONGO_URI: ${status.mongoUri}`);
console.log(`- Mode: ${status.mongoUri === "configured" ? "mongodb" : "memory"}`);
console.log("");
console.log("JWT:");
console.log(`- JWT_SECRET: ${status.jwtSecret}`);
console.log("");
console.log("Admin:");
console.log(`- ADMIN_EMAILS: ${status.adminEmails || "empty"}`);
console.log("");
console.log("AI:");
console.log(`- AI_PROVIDER: ${status.aiProvider}`);
console.log(`- GEMINI_API_KEY: ${status.geminiKey}`);
console.log(`- OPENAI_API_KEY: ${status.openaiKey}`);
console.log(`- AI configured: ${status.aiConfigured}`);
console.log("");
console.log("Tensor Engine:");
console.log(`- PYTHON_PATH: ${status.pythonPath}`);
console.log(`- TENSOR_ENGINE_PATH: ${status.tensorEnginePath}`);

if (warnings.length) {
  console.log("\nWarnings:");
  for (const warning of warnings) console.log(`- ${warning}`);
}

const nextSteps = [];
if (status.mongoUri !== "configured") nextSteps.push("Replace MONGO_URI in server/.env");
if (status.geminiKey !== "configured" && status.aiProvider === "gemini") nextSteps.push("Replace GEMINI_API_KEY in server/.env");
if (status.jwtSecret !== "configured") nextSteps.push("Replace JWT_SECRET before final demo");

if (nextSteps.length) {
  console.log("\nNext steps:");
  for (const step of nextSteps) console.log(`- ${step}`);
}
