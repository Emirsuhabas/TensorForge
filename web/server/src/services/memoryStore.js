import crypto from "crypto";

export const memoryStore = {
  users: [],
  calculations: [],
  aiExplanations: [],
  aiInteractions: [],
};

export function isMongoReady() {
  return globalThis.__TENSORFORGE_MONGO_READY__ === true;
}

export function markMongoReady(value) {
  globalThis.__TENSORFORGE_MONGO_READY__ = value;
}

export function createId() {
  return crypto.randomBytes(12).toString("hex");
}

export function publicMemoryUser(user) {
  return user ? { id: user._id, _id: user._id, name: user.name, email: user.email, role: user.role || "user" } : null;
}
