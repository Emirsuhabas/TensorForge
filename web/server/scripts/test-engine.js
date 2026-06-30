import { spawnSync } from "child_process";
import path from "path";
import { fileURLToPath } from "url";

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const root = path.resolve(__dirname, "..", "..");
const python = process.env.PYTHON_PATH || "python3";
const engine = path.join(root, "tensor-engine", "calculate.py");
const input = path.join(root, "tensor-engine", "examples", "minkowski.json");

const result = spawnSync(python, [engine, input], { encoding: "utf-8" });

if (result.status !== 0) {
  console.error(result.stderr || result.stdout);
  process.exit(result.status || 1);
}

const parsed = JSON.parse(result.stdout);
if (parsed.status !== "success") {
  console.error(parsed);
  process.exit(1);
}

console.log("Tensor engine bridge OK");
