// Headless check of the swim viewer: every shark in models/manifest.json is loaded, dragged through an S-curve and
// screenshotted mid-bend, then swims while it plays each of its moves, screenshotted halfway through its signature
// move; its bones are checked for non-finite numbers and stretched spine bones throughout.
//
//   node tools/smoke.mjs [out_dir] [name ...]
//
// No web server: Chrome is started headless and asked, through its DevTools protocol, to answer every request to
// https://tank.test/ from this folder. three.js and the fonts load from their CDNs as on the published page. Needs
// Node 22 or later (for its WebSocket) and Chrome (set CHROME if it isn't in the usual place).
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const VIEWER = path.dirname(path.dirname(fileURLToPath(import.meta.url)));
const CHROME = process.env.CHROME || 'C:/Program Files/Google/Chrome/Application/chrome.exe';
const PORT = 9300 + Math.floor(Math.random() * 600);
const [outDir = path.join(VIEWER, 'smoke'), ...only] = process.argv.slice(2);
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json' };
// The artifact host's rules, as its page contract describes them: scripts from the listed CDNs, stylesheets and fonts
// from Google Fonts, images from the page's own files, data: and blob:, and fetch() only for the page's own files.
const CSP = "default-src 'self'; script-src 'self' 'unsafe-inline' https://cdnjs.cloudflare.com https://cdn.jsdelivr.net "
  + "https://unpkg.com https://cdn.tailwindcss.com https://code.jquery.com; style-src 'self' 'unsafe-inline' "
  + "https://fonts.googleapis.com; font-src https://fonts.gstatic.com; img-src 'self' data: blob:; connect-src 'self'";
fs.mkdirSync(outDir, { recursive: true });
const profile = fs.mkdtempSync(path.join(os.tmpdir(), 'tank-smoke-'));
const chrome = spawn(CHROME, ['--headless=new', `--remote-debugging-port=${PORT}`, `--user-data-dir=${profile}`,
  '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--window-size=960,700', '--no-first-run',
  '--no-default-browser-check', 'about:blank'], { stdio: 'ignore' });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

let page;
for (let i = 0; i < 80 && !page; i++) {
  try { page = (await (await fetch(`http://127.0.0.1:${PORT}/json/list`)).json()).find((t) => t.type === 'page'); } catch { }
  if (!page) await sleep(250);
}
const ws = new WebSocket(page.webSocketDebuggerUrl);
await new Promise((r) => ws.addEventListener('open', r));
let nextId = 0;
const waiting = new Map(), errors = [];
const send = (method, params = {}) => new Promise((r) => {
  const id = ++nextId;
  waiting.set(id, r);
  ws.send(JSON.stringify({ id, method, params }));
});
ws.addEventListener('message', (ev) => {
  const msg = JSON.parse(ev.data);
  if (msg.id && waiting.has(msg.id)) { waiting.get(msg.id)(msg); waiting.delete(msg.id); return; }
  if (msg.method === 'Fetch.requestPaused') {
    const file = path.join(VIEWER, decodeURIComponent(new URL(msg.params.request.url).pathname));
    const found = fs.existsSync(file) && fs.statSync(file).isFile();
    let body = found ? fs.readFileSync(file) : Buffer.alloc(0);
    // The published page is wrapped in a document skeleton; do the same here.
    if (found && file.endsWith('.html')) body = Buffer.from('<!doctype html><html><head><meta charset="utf-8"></head><body>' + body + '</body></html>');
    const headers = [{ name: 'Content-Type', value: TYPES[path.extname(file)] || 'application/octet-stream' }];
    if (file.endsWith('.html')) headers.push({ name: 'Content-Security-Policy', value: CSP });
    send('Fetch.fulfillRequest', { requestId: msg.params.requestId, responseCode: found ? 200 : 404,
      responseHeaders: headers, body: body.toString('base64') });
  }
  if (msg.method === 'Runtime.exceptionThrown') errors.push(msg.params.exceptionDetails.exception?.description || msg.params.exceptionDetails.text);
  if (msg.method === 'Log.entryAdded' && msg.params.entry.level === 'error' && !/favicon/.test(msg.params.entry.url || '')) errors.push(msg.params.entry.text);
});
const js = async (expr) => {
  const r = await send('Runtime.evaluate', { expression: expr, awaitPromise: true, returnByValue: true });
  if (r.result?.exceptionDetails) throw new Error(r.result.exceptionDetails.exception?.description || r.result.exceptionDetails.text);
  return r.result?.result?.value;
};
await send('Runtime.enable'); await send('Log.enable'); await send('Page.enable');
await send('Fetch.enable', { patterns: [{ urlPattern: 'https://tank.test/*', requestStage: 'Request' }] });
await send('Emulation.setDeviceMetricsOverride', { width: 960, height: 700, deviceScaleFactor: 1, mobile: false });
await send('Page.navigate', { url: 'https://tank.test/index.html' });
const until = async (expr, tries = 100) => { for (let i = 0; i < tries; i++) { try { if (await js(expr)) return true; } catch { } await sleep(200); } return false; };

let failed = 0;
try {
  if (!(await until('!!(window.__tank && window.__tank.ready())'))) throw new Error('the viewer never finished loading');
  const names = only.length ? only : await js(`fetch('models/manifest.json').then((r) => r.json()).then((m) => m.sharks.map((s) => s.name))`);
  await js(`(document.getElementById('hint').hidden = true, __tank.view.zoom = 0.8, __tank.view.az = 0.35, __tank.view.el = 0.35, 0)`);
  for (const [i, name] of names.entries()) {
    await js(`__tank.select(${JSON.stringify(name)})`);
    if (!(await until(`__tank.ready() && __tank.shark.entry.name === ${JSON.stringify(name)}`))) { console.log(`${name}: didn't load`); failed++; continue; }
    await js(`__tank.run(0.5, (t, L) => ({ mode: 'drag', look: false, target: [-0.6 * L, 0, 0] }))`);
    await js(`__tank.run(1.25, (t, L) => ({ mode: 'drag', look: false, target: [-0.6 * L + L * t, 0.45 * L * Math.sin(t * 5), 0.3 * L * Math.cos(t * 4)] }))`);
    const shot = await send('Page.captureScreenshot', { format: 'png' });
    fs.writeFileSync(path.join(outDir, `${String(i + 1).padStart(2, '0')}-${name}.png`), Buffer.from(shot.result.data, 'base64'));
    const check = `(() => {
      const s = __tank.shark, bad = [];
      for (const [n, b] of Object.entries(s.bones)) if (![...b.quaternion.toArray(), ...b.position.toArray()].every(Number.isFinite)) bad.push(n);
      const stretch = Math.max(...s.body.X.slice(1).map((x, k) => Math.abs(x.distanceTo(s.body.X[k]) / s.body.len[k] - 1)));
      return { bad, stretch, fins: s.body.fins.length };
    })()`;
    const merge = (a, b) => ({ bad: [...new Set([...a.bad, ...b.bad])], stretch: Math.max(a.stretch, b.stretch), fins: a.fins });
    let r = await js(check);
    // Every move, swimming: the signature (first button) is screenshotted halfway through.
    const moves = await js(`[...document.getElementById('moves').children].map((b) => b.dataset.move)`);
    for (const [k, mv] of moves.entries()) {
      const half = await js(`(__tank.play(${JSON.stringify(mv)}), __tank.shark.body.moveDur / 2)`);
      await js(`__tank.run(${'${half}'}, (t, L) => ({ mode: 'swim', look: false }))`.replace('${half}', String(half)));
      r = merge(r, await js(check));
      if (k === 0) {
        const shot2 = await send('Page.captureScreenshot', { format: 'png' });
        fs.writeFileSync(path.join(outDir, `${String(i + 1).padStart(2, '0')}-${name}-${mv}.png`), Buffer.from(shot2.result.data, 'base64'));
      }
      await js(`__tank.run(${'${half}'} + 0.3, (t, L) => ({ mode: 'swim', look: false }))`.replace('${half}', String(half)));
      r = merge(r, await js(check));
    }
    const ok = !r.bad.length && r.stretch < 1e-6;
    if (!ok) failed++;
    console.log(`${ok ? 'ok  ' : 'FAIL'} ${name}: ${r.fins} fin bones, moves ${moves.join(' ')}${r.bad.length ? ', non-finite: ' + r.bad.join(' ') : ''}${r.stretch >= 1e-6 ? ', spine stretched by ' + r.stretch : ''}`);
  }
} catch (e) {
  console.log('FAIL', e.message);
  failed++;
} finally {
  if (errors.length) { console.log('page errors:\n' + errors.join('\n')); failed++; }
  ws.close();
  chrome.kill();
  await sleep(500);
  try { fs.rmSync(profile, { recursive: true, force: true }); } catch { }
  console.log(failed ? `${failed} problem(s)` : 'all ok', '— screenshots in', outDir);
  process.exit(failed ? 1 : 0);
}
