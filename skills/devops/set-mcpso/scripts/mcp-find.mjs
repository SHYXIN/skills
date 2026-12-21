#!/usr/bin/env node
// 从官方 MCP Registry 搜索 MCP 服务器，并输出可放进 DSH cordis.patch.yml 的配置草案。
//
// 用法:
//   node mcp-find.mjs search "<关键词>" [--limit N] [--json] [--all]
//
// mcp.so 只是社区目录站（没有官方 CLI / 公开 API）；这个脚本走的是
// https://registry.modelcontextprotocol.io/v0/servers 的官方搜索接口。

const API = "https://registry.modelcontextprotocol.io/v0/servers";
const NAME_MAX = 32;

function parseArgs(argv) {
  const out = { query: "", limit: 5, json: false, all: false };
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a === "--limit") out.limit = Number(argv[++i]) || out.limit;
    else if (a === "--json") out.json = true;
    else if (a === "--all") out.all = true;
    else if (!a.startsWith("-") && !out.query) out.query = a;
  }
  return out;
}

// io.github.foo/bar-mcp -> bar-mcp；清洗成 DSH serverName 允许的字符并截断。
function toServerName(raw) {
  const tail = String(raw || "").split("/").pop() || "mcp";
  let n = tail.replace(/[^A-Za-z0-9_-]/g, "-").replace(/-+/g, "-").replace(/^-|-$/g, "");
  if (!n) n = "mcp";
  return n.slice(0, NAME_MAX).replace(/-$/, "") || "mcp";
}

function metaOf(entry) {
  return entry?._meta?.["io.modelcontextprotocol.registry/official"] || {};
}

function packageSummary(p) {
  return `${p.registryType || "?"} ${p.identifier || "?"}`;
}

// 把 registry 的 package 条目转成一条 stdio 配置（含 command/args/env 草案）。
function stdioDraft(server, p) {
  const name = toServerName(server.name);
  const rt = (p.registryType || "").toLowerCase();
  const id = p.identifier || "";
  const rtArgs = (p.runtimeArguments || []).map((a) => a.value ?? a.default ?? "").filter(Boolean);
  const pkgArgs = (p.packageArguments || [])
    .map((a) => a.value ?? a.default ?? a.name ?? "")
    .filter(Boolean);

  let command, args;
  if (rt === "npm") {
    command = p.runtimeHint || "npx";
    args = rtArgs.length ? [...rtArgs, id, ...pkgArgs] : ["-y", id, ...pkgArgs];
  } else if (rt === "pypi") {
    command = p.runtimeHint || "uvx";
    args = [...rtArgs, id, ...pkgArgs];
  } else if (rt === "oci") {
    command = p.runtimeHint || "docker";
    args = ["run", "-i", "--rm", id, ...pkgArgs];
  } else {
    command = p.runtimeHint || "npx";
    args = [...rtArgs, id, ...pkgArgs];
  }

  const envVars = (p.environmentVariables || []).filter((e) => e.isRequired || e.isSecret);
  const envLines = envVars.map((e) => `          ${e.name}: !!js process.env.${e.name}`);

  const yaml = [
    `    - id: mcp-${name}`,
    `      name: '@deepseek-ai/dsh-mcp-client'`,
    `      config:`,
    `        serverName: ${name}`,
    `        transport: stdio`,
    `        command: ${command}`,
    `        args: [${args.map((a) => `'${String(a).replace(/'/g, "''")}'`).join(", ")}]`,
    ...(envLines.length ? ["        env:", ...envLines] : []),
    `        cwd: !!js process.cwd()`,
  ].join("\n");

  return { kind: "stdio", pkg: packageSummary(p), command, args, envVars, yaml };
}

function remoteDraft(server, r) {
  const name = toServerName(server.name);
  const yaml = [
    `    - id: mcp-${name}`,
    `      name: '@deepseek-ai/dsh-mcp-client'`,
    `      config:`,
    `        serverName: ${name}`,
    `        transport: streamable-http`,
    `        url: ${r.url}`,
  ].join("\n");
  return { kind: "remote", remote: r, yaml, supported: (r.type || "").toLowerCase() === "streamable-http" };
}

function describe(entry, idx) {
  const server = entry.server;
  const m = metaOf(entry);
  const lines = [];
  lines.push(`[${idx}] ${server.name}  v${server.version || "?"}${m.isLatest === true ? "" : "  (非 latest)"}`);
  lines.push(`    ${(server.description || "").replace(/\s+/g, " ").slice(0, 220)}`);
  const repo = server.repository?.url;
  if (repo) lines.push(`    repo: ${repo}`);

  const inside = [];

  for (const p of server.packages || []) {
    const d = stdioDraft(server, p);
    const envNote = d.envVars.length
      ? `必填/密钥 env: ${d.envVars.map((e) => e.name).join(", ")}（上面 yaml 里已用 !!js process.env.NAME 引用，值从宿主环境变量取）`
      : "env: 无需必填";
    inside.push(d); // 先存 YAML 草案，下面统一排版
    lines.push(`    包: ${d.pkg}  ->  ${d.command} ${d.args.join(" ")}`);
    lines.push(`    ${envNote}`);
    lines.push(`    --- DSH yaml ---`);
    lines.push(d.yaml);
  }

  for (const r of server.remotes || []) {
    const d = remoteDraft(server, r);
    inside.push(d);
    lines.push(`    remote: ${r.type} ${r.url}`);
    if (!d.supported) lines.push(`    ⚠ DSH 只支持 stdio / streamable-http，此 remote type 不支持`);
    if (d.supported) {
      lines.push(`    --- DSH yaml ---`);
      lines.push(d.yaml);
    }
  }

  if (!(server.packages || []).length && !(server.remotes || []).length) {
    lines.push(`    ⚠ 这个条目既没有 packages 也没有 remotes，无法生成安装配置`);
  }

  return { text: lines.join("\n"), drafts: inside };
}

async function search(args) {
  if (!args.query) {
    console.error('用法: node mcp-find.mjs search "<关键词>" [--limit N] [--json] [--all]');
    process.exit(2);
  }
  const url =
    `${API}?search=${encodeURIComponent(args.query)}` +
    `&limit=${Math.max(1, Math.min(50, args.limit))}` +
    (args.all ? "" : "&version=latest");
  const res = await fetch(url, { headers: { accept: "application/json" } });
  if (!res.ok) {
    console.error(`Registry 请求失败 HTTP ${res.status}: ${await res.text().catch(() => "")}`);
    process.exit(1);
  }
  const data = await res.json();
  const all = data.servers || [];
  // version=latest 已在服务端去重；这里只兜底掉非 active 的条目（--all 时也是这个口径）。
  const entries = all.filter((e) => {
    const st = metaOf(e).status;
    return !st || st === "active";
  });

  if (args.json) {
    console.log(JSON.stringify({ query: args.query, url, entries }, null, 2));
    return;
  }

  console.log(`查询: ${args.query}  (${url})`);
  console.log(`返回 ${all.length} 条，可用(latest/active) ${entries.length} 条\n`);
  if (!entries.length) {
    console.log("没有可用条目。换个关键词，或加 --all 查看被过滤掉的最新性标记条目。");
    return;
  }

  entries.forEach((entry, i) => {
    const d = describe(entry, i + 1);
    console.log(d.text);
    console.log("");
  });

  console.log("--- 怎么装 ---");
  console.log("把选中的 yaml 追加到目标 profile 的 cordis.patch.yml：");
  console.log("  ~/.dsh/profiles/<profile>/cordis.patch.yml");
  console.log("放进已有 `- insert:` 列表的 item 层级（缩进对齐已有条目），或追加新的 `- insert:` 块；");
  console.log("写前备份，写后重启对应入口（配置只在启动时加载一次）。");
}

const argv = process.argv.slice(2);
const cmd = argv[0];
if (cmd !== "search") {
  console.error('用法: node mcp-find.mjs search "<关键词>" [--limit N] [--json] [--all]');
  process.exit(2);
}
await search(parseArgs(argv.slice(1)));
