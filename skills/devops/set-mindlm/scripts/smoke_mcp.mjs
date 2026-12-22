#!/usr/bin/env node
/**
 * Bare JSON-RPC smoke test for mindlm-mcp (stdio MCP server).
 *
 * Spawns `node <cli> serve`, then:
 *   initialize -> notifications/initialized -> tools/list
 *   -> text_to_mindmap (heuristic) -> export_mindmap (writes an HTML file)
 *
 * Usage:
 *   node smoke_mcp.mjs [--cli <path/to/mindlm-mcp/dist/cli.js>] [--out <dir>]
 *
 * CLI resolution order: --cli, $MINDMAP_CLI, <node dir>/node_modules/mindlm-mcp/dist/cli.js,
 * then %APPDATA%/npm/node_modules/mindlm-mcp/dist/cli.js.
 */
import { spawn } from "node:child_process";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";

function argValue(flag) {
  const i = process.argv.indexOf(flag);
  return i >= 0 && i + 1 < process.argv.length ? process.argv[i + 1] : null;
}

function resolveCli() {
  const explicit = argValue("--cli") || process.env.MINDMAP_CLI;
  if (explicit) {
    const p = path.resolve(explicit);
    if (!fs.existsSync(p)) throw new Error(`--cli 指定的文件不存在：${p}`);
    return p;
  }
  const candidates = [
    path.join(path.dirname(process.execPath), "node_modules", "mindlm-mcp", "dist", "cli.js"),
    process.env.APPDATA
      ? path.join(process.env.APPDATA, "npm", "node_modules", "mindlm-mcp", "dist", "cli.js")
      : "",
  ].filter(Boolean);
  const hit = candidates.find((p) => fs.existsSync(p));
  if (!hit) {
    throw new Error(
      "找不到 mindlm-mcp 的 dist/cli.js；请先 npm install -g mindlm-mcp@latest，或用 --cli 指定路径"
    );
  }
  return hit;
}

const EXPECTED_TOOLS = [
  "text_to_mindmap",
  "url_to_mindmap",
  "pdf_to_mindmap",
  "export_mindmap",
];

const cli = resolveCli();
const outDir = path.resolve(argValue("--out") || os.tmpdir());
fs.mkdirSync(outDir, { recursive: true });
const stamp = new Date().toISOString().replace(/[-:T]/g, "").slice(0, 14);
const outFile = path.join(outDir, `mindlm-smoke-${stamp}.html`);

const child = spawn(process.execPath, [cli, "serve"], {
  env: { ...process.env, MINDMAP_OUTPUT_DIR: outDir },
  stdio: ["pipe", "pipe", "pipe"],
});

let buf = "";
let stderr = "";
let nextId = 1;
const pending = new Map();

function failAll(err) {
  for (const { reject } of pending.values()) reject(err);
  pending.clear();
}

child.stderr.on("data", (d) => {
  stderr += d.toString("utf8");
});

child.stdout.on("data", (d) => {
  buf += d.toString("utf8");
  let i;
  while ((i = buf.indexOf("\n")) >= 0) {
    const line = buf.slice(0, i).trim();
    buf = buf.slice(i + 1);
    if (!line) continue;
    let msg;
    try {
      msg = JSON.parse(line);
    } catch {
      continue; // ignore non-JSON log lines
    }
    if (msg.id && pending.has(msg.id)) {
      const { resolve } = pending.get(msg.id);
      pending.delete(msg.id);
      resolve(msg);
    }
  }
});

child.on("error", (err) => failAll(err));
child.on("exit", (code) => {
  if (pending.size > 0) {
    failAll(new Error(`mindlm-mcp serve 提前退出（code=${code}）`));
  }
});

function send(method, params) {
  const id = nextId++;
  child.stdin.write(JSON.stringify({ jsonrpc: "2.0", id, method, params }) + "\n");
  return new Promise((resolve, reject) => {
    pending.set(id, { resolve, reject });
    setTimeout(() => {
      if (pending.delete(id)) reject(new Error(`timeout: ${method}`));
    }, 25000);
  });
}

function notify(method, params) {
  child.stdin.write(JSON.stringify({ jsonrpc: "2.0", method, params }) + "\n");
}

function textOf(result) {
  return ((result && result.content) || [])
    .filter((c) => c.type === "text")
    .map((c) => c.text)
    .join(" ");
}

let exitCode = 0;
try {
  const init = await send("initialize", {
    protocolVersion: "2024-11-05",
    capabilities: {},
    clientInfo: { name: "set-mindlm-smoke", version: "0.1" },
  });
  if (init.error) throw new Error(`initialize: ${JSON.stringify(init.error)}`);
  const server = (init.result && init.result.serverInfo) || {};
  console.log(`[ok] initialize: ${server.name || "?"} ${server.version || ""}`.trim());
  notify("notifications/initialized", {});

  const list = await send("tools/list", {});
  const tools = ((list.result && list.result.tools) || []).map((t) => t.name);
  const missing = EXPECTED_TOOLS.filter((name) => !tools.includes(name));
  if (missing.length) throw new Error(`tools/list 缺少工具：${missing.join(", ")}`);
  console.log(`[ok] tools: ${tools.join(", ")}`);

  const md = [
    "# Mindlm Smoke",
    "",
    "## Branch A",
    "- a1",
    "- a2",
    "",
    "## Branch B",
    "- b1",
    "- b2",
    "",
  ].join("\n");

  const textRes = await send("tools/call", {
    name: "text_to_mindmap",
    arguments: { text: md, mode: "heuristic", title: "Mindlm Smoke" },
  });
  if (textRes.error || (textRes.result && textRes.result.isError)) {
    throw new Error(`text_to_mindmap 失败：${textRes.error ? JSON.stringify(textRes.error) : textOf(textRes.result)}`);
  }
  console.log(`[ok] text_to_mindmap returned ${textOf(textRes.result).length} chars`);

  const exportRes = await send("tools/call", {
    name: "export_mindmap",
    arguments: {
      markdown: md,
      title: "Mindlm Smoke",
      outputPath: outFile,
      overwrite: true,
      offline: true,
    },
  });
  if (exportRes.error || (exportRes.result && exportRes.result.isError)) {
    throw new Error(`export_mindmap 失败：${exportRes.error ? JSON.stringify(exportRes.error) : textOf(exportRes.result)}`);
  }
  if (!fs.existsSync(outFile)) throw new Error(`导出文件不存在：${outFile}`);
  const size = fs.statSync(outFile).size;
  if (size < 100 * 1024) throw new Error(`导出文件过小（${size} bytes）：${outFile}`);
  console.log(`[ok] export_mindmap: ${outFile} (${Math.round(size / 1024)} KB)`);

  console.log("[ok] smoke passed");
} catch (err) {
  exitCode = 1;
  console.error(`[error] ${err.message}`);
  if (stderr.trim()) console.error(stderr.trim().split(/\r?\n/).slice(-10).join("\n"));
} finally {
  try {
    child.kill();
  } catch {
    /* ignore */
  }
  setTimeout(() => process.exit(exitCode), 200);
}
