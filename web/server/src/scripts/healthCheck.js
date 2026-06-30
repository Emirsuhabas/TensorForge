import { config } from "../config/env.js";

const url = `http://127.0.0.1:${config.port}/api/health`;

try {
  const response = await fetch(url);
  const data = await response.json();
  console.log(JSON.stringify(data, null, 2));
  process.exit(response.ok ? 0 : 1);
} catch (error) {
  console.error(`Health check failed: ${error.message}`);
  process.exit(1);
}
