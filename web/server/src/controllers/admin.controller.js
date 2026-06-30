import AIInteraction from "../models/AIInteraction.js";
import Calculation from "../models/Calculation.js";
import User from "../models/User.js";
import { config } from "../config/env.js";
import { getDatabaseStatus } from "../config/db.js";
import { publicAIStatus } from "../config/ai.js";
import { isMongoReady, memoryStore } from "../services/memoryStore.js";

function memoryAdminUser(user) {
  return {
    id: user._id,
    name: user.name,
    email: user.email,
    role: user.role || "user",
    createdAt: user.createdAt,
  };
}

function countMapFromCalculations(calculations) {
  const byDimension = {};
  const byStatus = { success: 0, error: 0 };
  for (const item of calculations) {
    byDimension[item.dimension] = (byDimension[item.dimension] || 0) + 1;
    byStatus[item.status] = (byStatus[item.status] || 0) + 1;
  }
  return { byDimension, byStatus };
}

function aiUsageCounts(items = []) {
  const counts = {};
  for (const item of items) counts[item.type] = (counts[item.type] || 0) + 1;
  return counts;
}

async function loadUsersData() {
  if (!isMongoReady()) {
    const calculationCounts = memoryStore.calculations.reduce((acc, calculation) => {
      acc[calculation.userId] = (acc[calculation.userId] || 0) + 1;
      return acc;
    }, {});
    return memoryStore.users.map((user) => ({ ...memoryAdminUser(user), calculationCount: calculationCounts[user._id] || 0 }))
      .sort((a, b) => new Date(b.createdAt) - new Date(a.createdAt));
  }

  const [users, calculations] = await Promise.all([
    User.find({}).sort({ createdAt: -1 }).select("-passwordHash").lean(),
    Calculation.find({}).select("userId").lean(),
  ]);
  const calculationCounts = calculations.reduce((acc, calculation) => {
    const key = String(calculation.userId);
    acc[key] = (acc[key] || 0) + 1;
    return acc;
  }, {});
  return users.map((user) => ({ ...user, id: user._id, calculationCount: calculationCounts[String(user._id)] || 0 }));
}

async function loadCalculationsData(filter = {}) {
  if (!isMongoReady()) {
    const usersById = memoryStore.users.reduce((acc, user) => {
      acc[user._id] = user;
      return acc;
    }, {});
    return memoryStore.calculations
      .filter((item) => !filter.userId || String(item.userId) === String(filter.userId))
      .filter((item) => !filter.status || item.status === filter.status)
      .sort((a, b) => new Date(b.createdAt) - new Date(a.createdAt))
      .map((calculation) => ({
        id: calculation._id,
        user: usersById[calculation.userId]
          ? { id: usersById[calculation.userId]._id, name: usersById[calculation.userId].name, email: usersById[calculation.userId].email, role: usersById[calculation.userId].role || "user" }
          : { id: calculation.userId, name: "Unknown", email: "", role: "user" },
        title: calculation.title,
        dimension: calculation.dimension,
        selectedOutputs: calculation.selectedOutputs || [],
        status: calculation.status,
        calculationTimeMs: calculation.calculationTimeMs || 0,
        createdAt: calculation.createdAt,
      }));
  }

  const query = {};
  if (filter.userId) query.userId = filter.userId;
  if (filter.status) query.status = filter.status;
  const calculations = await Calculation.find(query).sort({ createdAt: -1 }).limit(filter.limit || 100).lean();
  const userIds = [...new Set(calculations.map((item) => String(item.userId)))];
  const users = await User.find({ _id: { $in: userIds } }).select("-passwordHash").lean();
  const usersById = users.reduce((acc, user) => {
    acc[String(user._id)] = user;
    return acc;
  }, {});
  return calculations.map((calculation) => ({
    id: calculation._id,
    user: usersById[String(calculation.userId)]
      ? {
          id: usersById[String(calculation.userId)]._id,
          name: usersById[String(calculation.userId)].name,
          email: usersById[String(calculation.userId)].email,
          role: usersById[String(calculation.userId)].role || "user",
        }
      : { id: calculation.userId, name: "Unknown", email: "", role: "user" },
    title: calculation.title,
    dimension: calculation.dimension,
    selectedOutputs: calculation.selectedOutputs || [],
    status: calculation.status,
    calculationTimeMs: calculation.calculationTimeMs || 0,
    createdAt: calculation.createdAt,
  }));
}

export async function getStats(_req, res) {
  const users = await loadUsersData();
  const calculations = await loadCalculationsData({ limit: 500 });
  const aiItems = isMongoReady()
    ? await AIInteraction.find({}).sort({ createdAt: -1 }).lean()
    : memoryStore.aiInteractions || [];

  const successfulCalculations = calculations.filter((item) => item.status === "success").length;
  const failedCalculations = calculations.filter((item) => item.status === "error").length;
  const { byDimension, byStatus } = countMapFromCalculations(calculations);
  const aiCounts = aiUsageCounts(aiItems);
  const database = getDatabaseStatus();
  const ai = publicAIStatus();

  res.json({
    success: true,
    data: {
      totalUsers: users.length,
      totalCalculations: calculations.length,
      totalAIInteractions: aiItems.length,
      successfulCalculations,
      failedCalculations,
      latestUsers: users.slice(0, 5),
      latestCalculations: calculations.slice(0, 5),
      calculationsByDimension: Object.entries(byDimension).map(([name, value]) => ({ name: `${name}D`, value })),
      aiUsageByType: Object.entries(aiCounts).map(([name, value]) => ({ name, value })),
      database,
      ai,
      tensorEngine: {
        configured: Boolean(config.tensorEngine.configured),
      },
      statusRatio: Object.entries(byStatus).map(([name, value]) => ({ name, value })),
    },
  });
}

export async function getUsers(req, res) {
  const page = Math.max(Number(req.query.page || 1), 1);
  const limit = Math.min(Math.max(Number(req.query.limit || 25), 1), 100);
  const users = await loadUsersData();
  const start = (page - 1) * limit;
  const data = users.slice(start, start + limit);
  res.json({
    success: true,
    data,
    page,
    limit,
    total: users.length,
  });
}

export async function getCalculations(req, res) {
  const page = Math.max(Number(req.query.page || 1), 1);
  const limit = Math.min(Math.max(Number(req.query.limit || 25), 1), 100);
  const filter = {};
  if (req.query.status) filter.status = req.query.status;
  if (req.query.userId) filter.userId = req.query.userId;
  const calculations = await loadCalculationsData(filter);
  const start = (page - 1) * limit;
  res.json({
    success: true,
    data: calculations.slice(start, start + limit),
    page,
    limit,
    total: calculations.length,
  });
}

export async function getAIInteractions(_req, res) {
  const items = isMongoReady()
    ? await AIInteraction.find({}).sort({ createdAt: -1 }).limit(200).lean()
    : memoryStore.aiInteractions || [];

  if (!items.length) {
    return res.json({
      success: true,
      data: [],
      message: "AI etkileşim modeli bulunamadı veya henüz kayıt yok.",
    });
  }

  const users = await loadUsersData();
  const usersById = users.reduce((acc, user) => {
    acc[String(user.id || user._id)] = user;
    return acc;
  }, {});

  const data = items.map((item) => ({
    id: item._id,
    user: usersById[String(item.userId)]
      ? {
          id: usersById[String(item.userId)].id || usersById[String(item.userId)]._id,
          name: usersById[String(item.userId)].name,
          email: usersById[String(item.userId)].email,
          role: usersById[String(item.userId)].role || "user",
        }
      : { id: item.userId, name: "Unknown", email: "", role: "user" },
    calculationId: item.calculationId || null,
    type: item.type,
    provider: item.provider,
    status: item.status,
    createdAt: item.createdAt,
    responsePreview: typeof item.response === "string" ? item.response.slice(0, 240) : JSON.stringify(item.response || {}).slice(0, 240),
  }));

  res.json({ success: true, data });
}

export async function getSystem(_req, res) {
  const database = getDatabaseStatus();
  const ai = publicAIStatus();
  res.json({
    success: true,
    data: {
      databaseMode: database.mode,
      databaseConnected: database.connected,
      aiConfigured: ai.configured,
      jwtConfigured: Boolean(config.jwt.configured),
      tensorEngineConfigured: Boolean(config.tensorEngine.configured),
      nodeEnvironment: config.nodeEnv,
      uptime: process.uptime(),
    },
  });
}

export async function updateUserRole(req, res) {
  const { id } = req.params;
  const { role } = req.body;
  if (!["user", "admin"].includes(role)) {
    return res.status(400).json({ success: false, message: "Geçersiz rol." });
  }

  if (!isMongoReady()) {
    const target = memoryStore.users.find((item) => item._id === id);
    if (!target) return res.status(404).json({ success: false, message: "Kullanıcı bulunamadı." });
    const adminCount = memoryStore.users.filter((item) => (item.role || "user") === "admin").length;
    if (target.role === "admin" && role === "user" && adminCount <= 1) {
      return res.status(400).json({ success: false, message: "Son admin kullanıcısı kaldırılamaz." });
    }
    target.role = role;
    target.updatedAt = new Date();
    return res.json({ success: true, user: memoryAdminUser(target) });
  }

  const target = await User.findById(id);
  if (!target) return res.status(404).json({ success: false, message: "Kullanıcı bulunamadı." });
  const adminCount = await User.countDocuments({ role: "admin" });
  if (target.role === "admin" && role === "user" && adminCount <= 1) {
    return res.status(400).json({ success: false, message: "Son admin kullanıcısı kaldırılamaz." });
  }
  target.role = role;
  await target.save();
  return res.json({ success: true, user: { id: target._id, name: target.name, email: target.email, role: target.role } });
}

export async function deleteCalculation(req, res) {
  const { id } = req.params;
  if (!isMongoReady()) {
    const index = memoryStore.calculations.findIndex((item) => item._id === id);
    if (index === -1) return res.status(404).json({ success: false, message: "Hesaplama bulunamadı." });
    memoryStore.calculations.splice(index, 1);
    memoryStore.aiInteractions = (memoryStore.aiInteractions || []).filter((item) => String(item.calculationId) !== String(id));
    return res.json({ success: true, message: "Hesaplama silindi." });
  }

  const deleted = await Calculation.findByIdAndDelete(id);
  if (!deleted) return res.status(404).json({ success: false, message: "Hesaplama bulunamadı." });
  await AIInteraction.deleteMany({ calculationId: id });
  return res.json({ success: true, message: "Hesaplama silindi." });
}
