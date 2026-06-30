import Calculation from "../models/Calculation.js";
import AIInteraction from "../models/AIInteraction.js";
import { getDatabaseStatus } from "../config/db.js";
import { isMongoReady, memoryStore } from "../services/memoryStore.js";

export async function getStats(req, res) {
  const userId = req.user._id;
  const calculations = isMongoReady()
    ? await Calculation.find({ userId }).sort({ createdAt: -1 }).lean()
    : memoryStore.calculations.filter((item) => item.userId === (req.user._id || req.user.id)).sort((a, b) => new Date(b.createdAt) - new Date(a.createdAt));
  const aiInteractions = isMongoReady()
    ? await AIInteraction.find({ userId }).sort({ createdAt: -1 }).lean()
    : (memoryStore.aiInteractions || memoryStore.aiExplanations || []).filter((item) => item.userId === (req.user._id || req.user.id)).sort((a, b) => new Date(b.createdAt) - new Date(a.createdAt));
  const aiFeatureCounts = {};
  for (const item of aiInteractions) aiFeatureCounts[item.type] = (aiFeatureCounts[item.type] || 0) + 1;
  const mostUsedAIFeature = Object.entries(aiFeatureCounts).sort((a, b) => b[1] - a[1])[0]?.[0] || "";
  const aiExplanationCount = aiFeatureCounts.explain || 0;

  const totalCalculations = calculations.length;
  const avgCalculationTime = totalCalculations
    ? Math.round(calculations.reduce((sum, item) => sum + (item.calculationTimeMs || 0), 0) / totalCalculations)
    : 0;

  const outputCounts = {};
  const dimensionCounts = {};
  const statusCounts = { success: 0, error: 0 };

  for (const item of calculations) {
    for (const output of item.selectedOutputs || []) outputCounts[output] = (outputCounts[output] || 0) + 1;
    dimensionCounts[item.dimension] = (dimensionCounts[item.dimension] || 0) + 1;
    statusCounts[item.status] = (statusCounts[item.status] || 0) + 1;
  }
  const database = getDatabaseStatus();

  res.json({
    dataMode: database.mode === "mongodb" && isMongoReady() ? "mongodb" : "memory",
    ...(database.mode === "memory" ? { warning: "Demo mode: data will reset after restart." } : {}),
    totalCalculations,
    avgCalculationTime,
    aiExplanationCount,
    aiStats: {
      totalAIInteractions: aiInteractions.length,
      explanationCount: aiFeatureCounts.explain || 0,
      validationCount: aiFeatureCounts["validate-input"] || 0,
      suggestionCount: aiFeatureCounts["suggest-metric"] || 0,
      reportSummaryCount: aiFeatureCounts["report-summary"] || 0,
      latestAIInteractionDate: aiInteractions[0]?.createdAt || null,
      mostUsedAIFeature,
    },
    outputDistribution: Object.entries(outputCounts).map(([name, value]) => ({ name, value })),
    dimensionDistribution: Object.entries(dimensionCounts).map(([name, value]) => ({ name: `${name}D`, value })),
    statusRatio: Object.entries(statusCounts).map(([name, value]) => ({ name, value })),
    recentCalculations: calculations.slice(0, 8).map((item) => ({
      id: item._id,
      title: item.title,
      dimension: item.dimension,
      status: item.status,
      calculationTimeMs: item.calculationTimeMs,
      createdAt: item.createdAt,
    })),
  });
}
