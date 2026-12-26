#!/usr/bin/env node
// Smoke-test Sheet's local MCP server (HTTP + stdio).
//
// Usage:
//   node smoke_mcp.mjs
//   node smoke_mcp.mjs --create-design
//   node smoke_mcp.mjs --create-design --design-name "Sheet smoke test"
//   node smoke_mcp.mjs --url http://127.0.0.1:4100/mcp --mcp-exe C:\path\to\sheet-mcp.exe
//
// Read-only by default: initialize + tools/list + listDesigns on both transports.
// With --create-design it also creates a design, writes HTML, reads it back, and
// calls finishWork. The smoke design is intentionally left for the user to review
// or delete in Sheet.

import { spawn } from 'node:child_process';
import readline from 'node:readline';

function argValue(name, fallback) {
  const index = process.argv.indexOf(name);
  if (index >= 0 && index + 1 < process.argv.length) return process.argv[index + 1];
  return fallback;
}
const url = argValue('--url', 'http://127.0.0.1:4100/mcp');
const mcpExe = argValue('--mcp-exe', `${process.env.LOCALAPPDATA || ''}\\Programs\\Sheet\\sheet-mcp.exe`);
const createDesign = process.argv.includes('--create-design');
const designName = argValue('--design-name', 'Sheet smoke test');
const requiredTools = ['listDesigns', 'createDesign', 'writeHtml', 'getWebHTML', 'finishWork'];

function parseToolResult(result) {
  if (result && result.isError) {
    const message = (result.content || []).filter((b) => b.type === 'text').map((b) => b.text).join('\n');
    throw new Error('tool returned isError: ' + message.slice(0, 500));
  }
  const texts = (result && result.content || []).filter((b) => b.type === 'text').map((b) => b.text);
  for (const text of texts) {
    try { return JSON.parse(text); } catch {}
  }
  return texts.join('\n');
}

async function runHttp() {
  const origin = new URL(url).origin;
  const ready = await fetch(origin + '/ready');
  if (!ready.ok) throw new Error(`GET /ready -> HTTP ${ready.status}`);
  const readyBody = await ready.json();
  if (!readyBody || readyBody.ready !== true) throw new Error('/ready did not return {ready:true}');
  console.log('http_ready: true');

  let sessionId = null;
  let nextId = 1;
  let protocolVersion = '2025-06-18';
  const headers = () => {
    const h = {
      'content-type': 'application/json',
      'accept': 'application/json, text/event-stream',
      'MCP-Protocol-Version': protocolVersion,
    };
    if (sessionId) h['Mcp-Session-Id'] = sessionId;
    return h;
  };
  const rpc = async (method, params = {}) => {
    const id = nextId++;
    const res = await fetch(url, { method: 'POST', headers: headers(), body: JSON.stringify({ jsonrpc: '2.0', id, method, params }) });
    const text = await res.text();
    if (!res.ok) throw new Error(`${method} HTTP ${res.status}: ${text.slice(0, 300)}`);
    let data;
    try { data = JSON.parse(text); } catch { throw new Error(`${method} returned non-JSON: ${text.slice(0, 200)}`); }
    if (data.error) throw new Error(`${method} RPC error: ${JSON.stringify(data.error)}`);
    return data.result;
  };
  const notify = async (method) => {
    const res = await fetch(url, { method: 'POST', headers: headers(), body: JSON.stringify({ jsonrpc: '2.0', method }) });
    if (!res.ok) throw new Error(`notify ${method} HTTP ${res.status}`);
  };

  const initRes = await fetch(url, {
    method: 'POST',
    headers: headers(),
    body: JSON.stringify({ jsonrpc: '2.0', id: nextId++, method: 'initialize', params: { protocolVersion, capabilities: {}, clientInfo: { name: 'set-sheet-smoke', version: '1.0' } } }),
  });
  sessionId = initRes.headers.get('mcp-session-id');
  const initText = await initRes.text();
  if (!initRes.ok) throw new Error(`initialize HTTP ${initRes.status}: ${initText.slice(0, 300)}`);
  const init = JSON.parse(initText);
  if (init.error) throw new Error('initialize error: ' + JSON.stringify(init.error));
  protocolVersion = init.result?.protocolVersion || protocolVersion;
  console.log('http_server:', init.result?.serverInfo?.name, init.result?.serverInfo?.version);
  await notify('notifications/initialized');

  const list = await rpc('tools/list', {});
  const names = (list.tools || []).map((tool) => tool.name);
  console.log('http_tools_count:', names.length);
  for (const required of requiredTools) {
    if (!names.includes(required)) throw new Error('missing tool: ' + required);
  }
  const designs = parseToolResult(await rpc('tools/call', { name: 'listDesigns', arguments: {} }));
  console.log('http_listDesigns_ok:', Array.isArray(designs) || typeof designs === 'object');

  if (createDesign) {
    const created = parseToolResult(await rpc('tools/call', { name: 'createDesign', arguments: { name: designName } }));
    const designId = created.id || created.designId || created.design?.id;
    if (!designId) throw new Error('createDesign returned no id');
    console.log('smoke_design_id:', designId);
    const html = '<div data-name="Smoke card" style="width:420px;height:220px;display:flex;flex-direction:column;justify-content:center;gap:12px;padding:32px;box-sizing:border-box;background:#f4efe6;color:#161616;font-family:system-ui,sans-serif"><div style="font:700 32px/1.1 system-ui,sans-serif">Sheet smoke test</div><div style="font:16px/1.5 system-ui,sans-serif">set-sheet MCP write/read smoke - ok</div></div>';
    const writeRes = parseToolResult(await rpc('tools/call', { name: 'writeHtml', arguments: { designId, html, label: 'set-sheet smoke' } }));
    if (!writeRes.applied) throw new Error('writeHtml did not apply: ' + JSON.stringify(writeRes).slice(0, 300));
    console.log('writeHtml_applied:', writeRes.applied, 'revision:', writeRes.revision);
    const read = parseToolResult(await rpc('tools/call', { name: 'getWebHTML', arguments: { designId } }));
    const readText = typeof read === 'string' ? read : JSON.stringify(read);
    if (!readText.includes('Sheet smoke test')) throw new Error('readback missing expected HTML text');
    console.log('readback_contains_text: true');
    parseToolResult(await rpc('tools/call', { name: 'finishWork', arguments: { designId } }));
    console.log('smoke_design_name:', designName);
    console.log('finishWork: ok');
  }

  if (sessionId) {
    const del = await fetch(url, { method: 'DELETE', headers: headers() });
    console.log('http_session_delete_status:', del.status);
  }
  console.log('HTTP_SMOKE_PASS');
}

function runStdio() {
  return new Promise((resolve, reject) => {
    const child = spawn(mcpExe, ['--stdio'], { stdio: ['pipe', 'pipe', 'pipe'] });
    let stderr = '';
    child.stderr.on('data', (d) => { stderr += d.toString(); });
    const rl = readline.createInterface({ input: child.stdout });
    const pending = new Map();
    rl.on('line', (line) => {
      if (!line.trim()) return;
      let msg;
      try { msg = JSON.parse(line); } catch { return; }
      if (msg.id !== undefined && pending.has(msg.id)) {
        const entry = pending.get(msg.id);
        pending.delete(msg.id);
        if (msg.error) entry.reject(new Error(JSON.stringify(msg.error)));
        else entry.resolve(msg.result);
      }
    });
    let nextId = 1;
    const send = (method, params = {}) => {
      const id = nextId++;
      return new Promise((resolveMsg, rejectMsg) => {
        pending.set(id, { resolve: resolveMsg, reject: rejectMsg });
        child.stdin.write(JSON.stringify({ jsonrpc: '2.0', id, method, params }) + '\n');
        setTimeout(() => {
          if (pending.has(id)) { pending.delete(id); rejectMsg(new Error('timeout waiting for ' + method)); }
        }, 20000);
      });
    };
    const notify = (method) => child.stdin.write(JSON.stringify({ jsonrpc: '2.0', method }) + '\n');
    (async () => {
      const init = await send('initialize', { protocolVersion: '2025-06-18', capabilities: {}, clientInfo: { name: 'set-sheet-stdio-smoke', version: '1.0' } });
      console.log('stdio_server:', init.serverInfo?.name, init.serverInfo?.version);
      notify('notifications/initialized');
      const list = await send('tools/list', {});
      console.log('stdio_tools_count:', (list.tools || []).length);
      const designs = parseToolResult(await send('tools/call', { name: 'listDesigns', arguments: {} }));
      console.log('stdio_listDesigns_ok:', Array.isArray(designs) || typeof designs === 'object');
      console.log('STDIO_SMOKE_PASS');
      return true;
    })().then((ok) => {
      try { child.stdin.end(); } catch {}
      setTimeout(() => { try { child.kill(); } catch {} }, 500);
      resolve(ok);
    }, (error) => {
      try { child.stdin.end(); } catch {}
      try { child.kill(); } catch {}
      reject(new Error(error.message + (stderr ? ' | stderr: ' + stderr.slice(0, 300) : '')));
    });
  });
}

let failed = false;
try {
  await runHttp();
} catch (error) {
  failed = true;
  console.error('HTTP_SMOKE_FAIL:', error.message);
}
try {
  await runStdio();
} catch (error) {
  failed = true;
  console.error('STDIO_SMOKE_FAIL:', error.message);
}
if (failed) {
  console.error('SMOKE_FAIL');
  process.exit(1);
}
console.log('SMOKE_PASS');
