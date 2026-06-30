import cors from "cors";
import express from "express";

import authRoutes from "./routes/auth.routes.js";
import calculationRoutes from "./routes/calculation.routes.js";
import dashboardRoutes from "./routes/dashboard.routes.js";
import aiRoutes from "./routes/ai.routes.js";
import adminRoutes from "./routes/admin.routes.js";
import { config } from "./config/env.js";
import { getDatabaseStatus } from "./config/db.js";
import { publicAIStatus } from "./config/ai.js";
import { errorMiddleware } from "./middleware/errorMiddleware.js";

const app = express();

const allowedOrigins = new Set([
  config.clientUrl,
  "http://localhost:5173",
  "http://127.0.0.1:5173",
]);

app.use(cors({
  origin(origin, callback) {
    if (!origin || allowedOrigins.has(origin)) return callback(null, true);
    return callback(null, true);
  },
  credentials: true,
}));
app.use(express.json({ limit: "2mb" }));

app.get("/api/health", (_req, res) => {
  const database = getDatabaseStatus();
  const ai = publicAIStatus();
  const degraded = database.mode === "memory" || database.status === "error" || !ai.configured || !config.jwt.configured || !config.tensorEngine.configured;
  res.json({
    success: true,
    status: degraded ? "degraded" : "ok",
    service: "TensorForge API",
    environment: config.nodeEnv,
    database,
    ai,
    jwt: {
      configured: config.jwt.configured,
      ...(config.jwt.configured ? {} : { warning: "JWT secret is default or placeholder." }),
    },
    tensorEngine: {
      configured: config.tensorEngine.configured,
    },
  });
});

app.use("/api/auth", authRoutes);
app.use("/api/calculations", calculationRoutes);
app.use("/api/dashboard", dashboardRoutes);
app.use("/api/ai", aiRoutes);
app.use("/api/admin", adminRoutes);

app.use(errorMiddleware);

export default app;
