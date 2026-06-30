import { config, validateStartupConfig } from "../config/env.js";
import { connectDB, getDatabaseStatus } from "../config/db.js";
import User from "../models/User.js";

const emailArg = process.argv[2];
if (!emailArg) {
  console.error("Usage: node src/scripts/makeAdmin.js user@example.com");
  process.exit(1);
}

try {
  validateStartupConfig();
  if (!config.mongo.configured) {
    throw new Error("MONGO_URI is missing or placeholder. Connect to MongoDB before using make:admin.");
  }

  await connectDB();
  if (getDatabaseStatus().mode !== "mongodb") {
    throw new Error("MongoDB connection is required for make:admin.");
  }

  const email = String(emailArg).trim().toLowerCase();
  const user = await User.findOne({ email });
  if (!user) {
    console.error(`User not found: ${email}`);
    process.exit(1);
  }

  user.role = "admin";
  await user.save();
  console.log(`Admin role granted to ${email}.`);
  process.exit(0);
} catch (error) {
  console.error(`make:admin failed: ${error.message}`);
  process.exit(1);
}
