import bcrypt from "bcryptjs";
import jwt from "jsonwebtoken";
import { validationResult } from "express-validator";

import { config, isAdminEmail } from "../config/env.js";
import User from "../models/User.js";
import { createId, isMongoReady, memoryStore, publicMemoryUser } from "../services/memoryStore.js";

function signToken(user) {
  return jwt.sign({ id: user._id }, config.jwtSecret, { expiresIn: "7d" });
}

function publicUser(user) {
  return { id: user._id, name: user.name, email: user.email, role: user.role || "user" };
}

function resolveRole(email) {
  return isAdminEmail(email) ? "admin" : "user";
}

export async function register(req, res) {
  const errors = validationResult(req);
  if (!errors.isEmpty()) return res.status(400).json({ message: "Validation failed.", details: errors.array() });

  const { name, email, password } = req.body;
  if (!isMongoReady()) {
    const existingMemory = memoryStore.users.find((item) => item.email === email);
    if (existingMemory) return res.status(409).json({ message: "Email is already registered." });
    const passwordHash = await bcrypt.hash(password, 12);
    const user = { _id: createId(), name, email, passwordHash, role: resolveRole(email), createdAt: new Date(), updatedAt: new Date() };
    memoryStore.users.push(user);
    return res.status(201).json({ token: signToken(user), user: publicMemoryUser(user), mode: "memory" });
  }

  const existing = await User.findOne({ email });
  if (existing) return res.status(409).json({ message: "Email is already registered." });

  const passwordHash = await bcrypt.hash(password, 12);
  const user = await User.create({ name, email, passwordHash, role: resolveRole(email) });
  res.status(201).json({ token: signToken(user), user: publicUser(user) });
}

export async function login(req, res) {
  const errors = validationResult(req);
  if (!errors.isEmpty()) return res.status(400).json({ message: "Validation failed.", details: errors.array() });

  const { email, password } = req.body;
  if (!isMongoReady()) {
    const memoryUser = memoryStore.users.find((item) => item.email === email);
    if (!memoryUser) return res.status(401).json({ message: "Invalid email or password." });
    const ok = await bcrypt.compare(password, memoryUser.passwordHash);
    if (!ok) return res.status(401).json({ message: "Invalid email or password." });
    return res.json({ token: signToken(memoryUser), user: publicMemoryUser(memoryUser), mode: "memory" });
  }

  const user = await User.findOne({ email });
  if (!user) return res.status(401).json({ message: "Invalid email or password." });

  const ok = await bcrypt.compare(password, user.passwordHash);
  if (!ok) return res.status(401).json({ message: "Invalid email or password." });

  res.json({ token: signToken(user), user: publicUser(user) });
}

export async function logout(_req, res) {
  res.json({ message: "Logged out. Remove the token on the client." });
}

export async function me(req, res) {
  res.json({ user: publicUser(req.user) });
}
