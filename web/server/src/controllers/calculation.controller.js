import { validationResult } from "express-validator";

import Calculation from "../models/Calculation.js";
import { createId, isMongoReady, memoryStore } from "../services/memoryStore.js";
import { runTensorEngine } from "../services/tensorEngine.service.js";

export async function createCalculation(req, res, next) {
  try {
    const errors = validationResult(req);
    if (!errors.isEmpty()) return res.status(400).json({ message: "Validation failed.", details: errors.array() });

    const payload = {
      dimension: req.body.dimension,
      coordinates: req.body.coordinates,
      metricMatrix: req.body.metricMatrix,
      selectedOutputs: req.body.selectedOutputs,
      simplify: req.body.simplify ?? true,
    };

    const engineResult = await runTensorEngine(payload);
    if (!isMongoReady()) {
      const doc = {
        _id: createId(),
        userId: req.user._id || req.user.id,
        title: req.body.title || `${payload.dimension}D tensor calculation`,
        dimension: payload.dimension,
        coordinates: payload.coordinates,
        metricMatrix: payload.metricMatrix,
        selectedOutputs: payload.selectedOutputs,
        results: engineResult.results || {},
        status: engineResult.status,
        errorMessage: engineResult.status === "error" ? engineResult.message : "",
        calculationTimeMs: engineResult.metadata?.calculationTimeMs || 0,
        nonZeroComponents: engineResult.metadata?.nonZeroComponents || 0,
        warnings: engineResult.warnings || [],
        createdAt: new Date(),
        updatedAt: new Date(),
      };
      memoryStore.calculations.push(doc);
      return res.status(201).json({ calculation: doc, engine: engineResult, mode: "memory" });
    }

    const doc = await Calculation.create({
      userId: req.user._id,
      title: req.body.title || `${payload.dimension}D tensor calculation`,
      dimension: payload.dimension,
      coordinates: payload.coordinates,
      metricMatrix: payload.metricMatrix,
      selectedOutputs: payload.selectedOutputs,
      results: engineResult.results || {},
      status: engineResult.status,
      errorMessage: engineResult.status === "error" ? engineResult.message : "",
      calculationTimeMs: engineResult.metadata?.calculationTimeMs || 0,
      nonZeroComponents: engineResult.metadata?.nonZeroComponents || 0,
      warnings: engineResult.warnings || [],
    });

    res.status(201).json({ calculation: doc, engine: engineResult });
  } catch (error) {
    next(error);
  }
}

export async function listCalculations(req, res) {
  const q = req.query.q?.trim();
  if (!isMongoReady()) {
    const userId = req.user._id || req.user.id;
    const calculations = memoryStore.calculations
      .filter((item) => item.userId === userId)
      .filter((item) => !q || item.title.toLowerCase().includes(q.toLowerCase()))
      .sort((a, b) => new Date(b.createdAt) - new Date(a.createdAt));
    return res.json({ calculations, mode: "memory" });
  }

  const filter = { userId: req.user._id };
  if (q) filter.title = { $regex: q, $options: "i" };

  const calculations = await Calculation.find(filter).sort({ createdAt: -1 }).limit(100);
  res.json({ calculations });
}

export async function getCalculation(req, res) {
  if (!isMongoReady()) {
    const userId = req.user._id || req.user.id;
    const calculation = memoryStore.calculations.find((item) => item._id === req.params.id && item.userId === userId);
    if (!calculation) return res.status(404).json({ message: "Calculation not found." });
    return res.json({ calculation, mode: "memory" });
  }

  const calculation = await Calculation.findOne({ _id: req.params.id, userId: req.user._id });
  if (!calculation) return res.status(404).json({ message: "Calculation not found." });
  res.json({ calculation });
}

export async function deleteCalculation(req, res) {
  if (!isMongoReady()) {
    const userId = req.user._id || req.user.id;
    const index = memoryStore.calculations.findIndex((item) => item._id === req.params.id && item.userId === userId);
    if (index === -1) return res.status(404).json({ message: "Calculation not found." });
    memoryStore.calculations.splice(index, 1);
    return res.json({ message: "Calculation deleted.", mode: "memory" });
  }

  const deleted = await Calculation.findOneAndDelete({ _id: req.params.id, userId: req.user._id });
  if (!deleted) return res.status(404).json({ message: "Calculation not found." });
  res.json({ message: "Calculation deleted." });
}
