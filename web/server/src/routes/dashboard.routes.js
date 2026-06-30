import { Router } from "express";

import { getStats } from "../controllers/dashboard.controller.js";
import { protect } from "../middleware/authMiddleware.js";

const router = Router();

router.get("/stats", protect, getStats);

export default router;
