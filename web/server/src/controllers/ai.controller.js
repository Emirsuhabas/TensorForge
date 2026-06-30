import { validationResult } from "express-validator";

import AIInteraction from "../models/AIInteraction.js";
import Calculation from "../models/Calculation.js";
import {
  explainCalculation,
  generateReportSummary,
  suggestMetric,
  validateMetricInput,
} from "../services/ai.service.js";
import { createId, isMongoReady, memoryStore } from "../services/memoryStore.js";

function currentUserId(req) {
  return req.user._id || req.user.id;
}

async function findUserCalculation(req, calculationId) {
  const userId = currentUserId(req);
  if (isMongoReady()) return Calculation.findOne({ _id: calculationId, userId });
  return memoryStore.calculations.find((item) => String(item._id) === String(calculationId) && String(item.userId) === String(userId));
}

async function saveInteraction(req, payload) {
  const userId = currentUserId(req);
  const record = {
    userId,
    calculationId: payload.calculationId || null,
    type: payload.type,
    provider: payload.provider || "unknown",
    model: payload.model || "",
    promptPreview: payload.promptPreview || "",
    response: payload.response || {},
    status: payload.status || "success",
    errorMessage: payload.errorMessage || "",
    tokenUsage: payload.tokenUsage || {},
  };

  if (isMongoReady()) return AIInteraction.create(record);
  const memoryRecord = { ...record, _id: createId(), createdAt: new Date(), updatedAt: new Date() };
  memoryStore.aiInteractions.push(memoryRecord);
  return memoryRecord;
}

function validationFailed(req, res) {
  const errors = validationResult(req);
  if (!errors.isEmpty()) {
    res.status(400).json({ success: false, message: "Validation failed.", details: errors.array() });
    return true;
  }
  return false;
}

function sendAiError(res, error) {
  const status = error.statusCode || 500;
  return res.status(status).json({
    success: false,
    message: error.message || "AI işlemi tamamlanamadı.",
    code: error.code || "AI_ERROR",
  });
}

export async function explain(req, res) {
  if (validationFailed(req, res)) return;
  const calculation = await findUserCalculation(req, req.body.calculationId);
  if (!calculation) return res.status(404).json({ success: false, message: "Calculation not found." });

  try {
    const response = await explainCalculation({ calculation, level: req.body.level || "student", user: req.user });
    await saveInteraction(req, { ...response, type: "explain", calculationId: calculation._id, response: response.data });
    return res.json({ success: true, data: response.data });
  } catch (error) {
    await saveInteraction(req, {
      type: "explain",
      calculationId: calculation._id,
      status: "error",
      provider: error.provider || "unknown",
      errorMessage: error.message,
      response: { code: error.code || "AI_ERROR" },
    });
    return sendAiError(res, error);
  }
}

export async function validateInput(req, res) {
  try {
    const response = await validateMetricInput({ ...req.body, user: req.user });
    await saveInteraction(req, { ...response, type: "validate-input", response: response.data });
    return res.json({ success: true, data: response.data });
  } catch (error) {
    await saveInteraction(req, {
      type: "validate-input",
      status: "error",
      errorMessage: error.message,
      response: { code: error.code || "AI_ERROR" },
    });
    return sendAiError(res, error);
  }
}

export async function suggest(req, res) {
  if (validationFailed(req, res)) return;
  try {
    const response = await suggestMetric({ topic: req.body.topic, dimension: req.body.dimension, language: req.body.language || "tr", user: req.user });
    await saveInteraction(req, { ...response, type: "suggest-metric", response: response.data });
    return res.json({ success: true, data: response.data });
  } catch (error) {
    await saveInteraction(req, {
      type: "suggest-metric",
      status: "error",
      errorMessage: error.message,
      response: { code: error.code || "AI_ERROR" },
    });
    return sendAiError(res, error);
  }
}

export async function reportSummary(req, res) {
  if (validationFailed(req, res)) return;
  const calculation = await findUserCalculation(req, req.body.calculationId);
  if (!calculation) return res.status(404).json({ success: false, message: "Calculation not found." });

  try {
    const response = await generateReportSummary({ calculation, user: req.user });
    await saveInteraction(req, { ...response, type: "report-summary", calculationId: calculation._id, response: response.data });
    return res.json({ success: true, data: response.data });
  } catch (error) {
    await saveInteraction(req, {
      type: "report-summary",
      calculationId: calculation._id,
      status: "error",
      errorMessage: error.message,
      response: { code: error.code || "AI_ERROR" },
    });
    return sendAiError(res, error);
  }
}
