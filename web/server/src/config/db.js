import mongoose from "mongoose";

import { config, isMongoConfigured, isProduction } from "./env.js";
import { markMongoReady } from "../services/memoryStore.js";

const dbState = {
  mode: "unknown",
  connected: false,
  status: "disconnected",
  warning: "",
  error: "",
};

function setMemoryMode(warning, error = "") {
  dbState.mode = "memory";
  dbState.connected = false;
  dbState.status = error ? "error" : "memory";
  dbState.warning = warning;
  dbState.error = error;
  markMongoReady(false);
}

export function getDatabaseStatus() {
  return {
    mode: dbState.mode,
    connected: dbState.connected,
    configured: config.mongo.configured,
    status: dbState.status,
    ...(dbState.warning ? { warning: dbState.warning } : {}),
    ...(dbState.error ? { error: dbState.error } : {}),
  };
}

export async function connectDB() {
  if (!isMongoConfigured()) {
    const message = "MongoDB URI missing or placeholder. Running in MEMORY DEMO MODE. Data will reset after restart.";
    if (isProduction()) throw new Error("MONGO_URI must be configured in production.");
    setMemoryMode(message);
    console.warn(message);
    return getDatabaseStatus();
  }

  try {
    await mongoose.connect(config.mongoUri, { serverSelectionTimeoutMS: 5000 });
    dbState.mode = "mongodb";
    dbState.connected = true;
    dbState.status = "connected";
    dbState.warning = "";
    dbState.error = "";
    markMongoReady(true);
    console.log("MongoDB connected");
    return getDatabaseStatus();
  } catch (error) {
    if (isProduction()) throw new Error(`MongoDB connection failed in production: ${error.message}`);
    const warning = "MongoDB connection failed. Running in MEMORY DEMO MODE. Data will reset after restart.";
    setMemoryMode(warning, error.message);
    console.warn(`${warning} (${error.message})`);
    return getDatabaseStatus();
  }
}

mongoose.connection.on("disconnected", () => {
  if (dbState.mode === "mongodb") {
    dbState.connected = false;
    dbState.status = "disconnected";
    dbState.warning = "MongoDB disconnected.";
    markMongoReady(false);
  }
});
