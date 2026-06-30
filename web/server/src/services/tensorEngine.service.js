import { spawn } from "child_process";
import { mkdtemp, writeFile, rm } from "fs/promises";
import os from "os";
import path from "path";
import { fileURLToPath } from "url";

import { config } from "../config/env.js";

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

export async function runTensorEngine(payload) {
  const tempDir = await mkdtemp(path.join(os.tmpdir(), "tensorforge-"));
  const inputPath = path.join(tempDir, "input.json");
  const enginePath = path.resolve(__dirname, "..", "..", config.tensorEnginePath);
  const pythonPath = config.pythonPath;

  await writeFile(inputPath, JSON.stringify(payload), "utf-8");

  return new Promise((resolve, reject) => {
    const child = spawn(pythonPath, [enginePath, inputPath], { cwd: path.resolve(__dirname, "..", "..") });
    let stdout = "";
    let stderr = "";

    child.stdout.on("data", (chunk) => {
      stdout += chunk.toString();
    });

    child.stderr.on("data", (chunk) => {
      stderr += chunk.toString();
    });

    child.on("error", reject);
    child.on("close", async () => {
      await rm(tempDir, { recursive: true, force: true });
      try {
        const parsed = JSON.parse(stdout);
        resolve(parsed);
      } catch (_error) {
        reject(new Error(stderr || "Tensor engine returned invalid JSON."));
      }
    });
  });
}
