import { config, isAIConfigured, selectedAIKey, selectedAIModel, selectedAIProvider } from "./env.js";

export function getAIConfig() {
  return {
    provider: selectedAIProvider(),
    model: selectedAIModel(),
    key: selectedAIKey(),
    configured: isAIConfigured(),
    timeoutMs: config.ai.timeoutMs,
    maxInputChars: config.ai.maxInputChars,
    defaultLanguage: config.ai.defaultLanguage,
  };
}

export function publicAIStatus() {
  const ai = getAIConfig();
  return {
    provider: ai.provider,
    model: ai.model,
    configured: ai.configured,
    ...(ai.configured ? {} : { warning: "AI API key missing or placeholder." }),
  };
}
