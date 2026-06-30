import { config, logStartupSummary, validateStartupConfig } from "./config/env.js";
import app from "./app.js";
import { connectDB } from "./config/db.js";

try {
  const warnings = validateStartupConfig();
  logStartupSummary();
  for (const warning of warnings) console.warn(`Configuration warning: ${warning}`);

  await connectDB();
  app.listen(config.port, () => console.log(`TensorForge API running on port ${config.port}`));
} catch (error) {
  console.error(`Startup failed: ${error.message}`);
  process.exit(1);
}
