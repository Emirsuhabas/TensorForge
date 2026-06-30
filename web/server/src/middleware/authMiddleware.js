import jwt from "jsonwebtoken";

import { config } from "../config/env.js";
import User from "../models/User.js";
import { isMongoReady, memoryStore, publicMemoryUser } from "../services/memoryStore.js";

export async function protect(req, res, next) {
  try {
    const header = req.headers.authorization || "";
    const token = header.startsWith("Bearer ") ? header.slice(7) : null;

    if (!token) {
      return res.status(401).json({ message: "Authentication required." });
    }

    const decoded = jwt.verify(token, config.jwtSecret);
    if (!isMongoReady()) {
      const memoryUser = memoryStore.users.find((item) => item._id === decoded.id);
      if (!memoryUser) return res.status(401).json({ message: "User not found." });
      req.user = publicMemoryUser(memoryUser);
      return next();
    }

    const user = await User.findById(decoded.id).select("-passwordHash");
    if (!user) {
      return res.status(401).json({ message: "User not found." });
    }

    req.user = user;
    next();
  } catch (_error) {
    res.status(401).json({ message: "Invalid or expired token." });
  }
}
