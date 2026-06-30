export function extractJson(text) {
  if (!text || typeof text !== "string") return null;
  const trimmed = text.trim();
  const fenced = trimmed.match(/```(?:json)?\s*([\s\S]*?)```/i);
  if (fenced?.[1]) return fenced[1].trim();

  const firstObject = trimmed.indexOf("{");
  const lastObject = trimmed.lastIndexOf("}");
  if (firstObject !== -1 && lastObject > firstObject) return trimmed.slice(firstObject, lastObject + 1);

  const firstArray = trimmed.indexOf("[");
  const lastArray = trimmed.lastIndexOf("]");
  if (firstArray !== -1 && lastArray > firstArray) return trimmed.slice(firstArray, lastArray + 1);

  return trimmed;
}

export function safeJsonParse(text, fallback = null) {
  const jsonText = extractJson(text);
  if (!jsonText) return fallback;
  try {
    return JSON.parse(jsonText);
  } catch (_error) {
    return fallback;
  }
}

export function truncateText(value, maxChars = 12000) {
  const text = typeof value === "string" ? value : JSON.stringify(value, null, 2);
  if (text.length <= maxChars) return text;
  return `${text.slice(0, maxChars)}\n... [truncated]`;
}
