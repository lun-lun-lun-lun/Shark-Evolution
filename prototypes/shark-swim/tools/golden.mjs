// Write the game's tests/fixtures/swim-golden.json: five sharks swum along one scripted path by the reference
// implementation (prototypes/shark-viewer/swim.js), playing moves and coasting on the way, with every frame's input
// and every fifteenth frame's driven bones, for the game's tests/SwimBody.spec.luau to replay through the Luau port.
// It also records the reference's tables (SWIM, STYLES, SHARKS, MOVES), so the spec catches the two drifting apart.
//
//   node prototypes/shark-swim/tools/golden.mjs
//
// Rerun it whenever swim.js changes, then the spec. Needs the viewer's models (its tools/export.py), Chrome and Node 22
// or later. Like the viewer's smoke test, it needs no web server: Chrome answers https://tank.test/ from the viewer.
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const VIEWER = path.resolve(HERE, '..', '..', 'shark-viewer');
const OUT = path.resolve(HERE, '..', '..', '..', 'tests', 'fixtures', 'swim-golden.json');
const CHROME = process.env.CHROME || 'C:/Program Files/Google/Chrome/Application/chrome.exe';
const PORT = 9300 + Math.floor(Math.random() * 600);
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json' };
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

// The swim, run inside the page so swim.js uses the same three.js the viewer does.
const SCENARIO = `(async () => {
  const { SwimBody, SWIM, STYLES, SHARKS, MOVES, BASIC_MOVES, profileFor, frameQuat, bankUp } = await import('./swim.js');
  const THREE = await import('three');
  const manifest = await (await fetch('models/manifest.json')).json();
  const round = (x) => +x.toPrecision(8), round7 = (x) => +x.toPrecision(7);
  const sharks = {};
  // Lamnid, requiem with a whip, eel, bottom-dweller with slingshot jaws, and one that sculls and strikes.
  for (const name of ['great-white', 'thresher-shark', 'frilled-shark', 'goblin-shark', 'angel-shark']) {
    const entry = manifest.sharks.find((s) => s.name === name);
    const profile = profileFor(name);
    const body = new SwimBody(entry.bones, profile);
    const L = body.length;
    const P = (t) => new THREE.Vector3(0.6 * L * Math.sin(1.3 * t), 0.25 * L * Math.sin(2.1 * t), 0.6 * L * Math.cos(0.9 * t));
    // Frames of every kind: steady 60 Hz, 30 and 20 Hz (substeps), a hitch, tiny and 144 Hz frames, then 45 Hz.
    const dts = [...Array(120).fill(1 / 60), ...Array(30).fill(1 / 30), ...Array(20).fill(1 / 20), 0.1, 0.004, 1 / 144,
      1 / 144, 1 / 60, ...Array(100).fill(1 / 60), ...Array(40).fill(1 / 45)];
    // Moves started before these frames' steps, crossing the changes of frame rate, some over others to pin the mix (a
    // bite in a roll, a bite and a dodge in a signature move); and a coast between them.
    const plays = { 20: ['dodge', 1], 70: ['roll', -1], 85: ['bite', 1], 125: [profile.special, 1], 132: ['bite', -1],
      140: ['dodge', -1], 180: ['bite', 1], 186: ['bite', 1], 230: ['breach', -1], 285: ['hunch', 1], 300: ['bite', 1] };
    const coastAt = (i) => (i >= 218 && i < 230 ? 1 : 0);
    // A thrash easing in and out, over the bite and the dodge at 180 and 186 and on through the change of frame rate at 150.
    const thrashAt = (i) => (i >= 140 && i < 196 ? round(Math.min(1, (i - 140) / 8) * Math.min(1, (196 - i) / 8)) : 0);
    const lead = (t) => {
      const p = P(t), f = P(t + 1e-3).sub(P(t - 1e-3)).normalize();
      const acc = P(t + 1e-2).add(P(t - 1e-2)).sub(p.clone().multiplyScalar(2)).divideScalar(1e-4);
      acc.addScaledVector(f, -acc.dot(f));
      const up = bankUp(new THREE.Vector3(), f, acc, L, profile.style.bankDeg);
      up.applyAxisAngle(f, 0.5 * Math.sin(1.7 * t)).addScaledVector(f, -up.dot(f)).normalize();
      return { p, q: frameQuat(new THREE.Quaternion(), f, up), speed: P(t + 1e-3).sub(P(t - 1e-3)).length() / 2e-3 / L,
        boost: t > 1.5 && t < 2.6 ? Math.min(1, (t - 1.5) * 3) : 0 };
    };
    let s = lead(0);
    const reset = { pos: s.p.toArray().map(round), quat: s.q.toArray().map(round) };
    body.reset(s.p, s.q);
    const frames = [];
    let t = 0;
    dts.forEach((dt, i) => {
      t += dt;
      s = lead(t);
      // Feed the body the rounded inputs the spec will read back.
      const pos = s.p.toArray().map(round), quat = s.q.toArray().map(round), speed = round(s.speed), boost = round(s.boost);
      const frame = { dt, pos, quat, speed, boost, coast: coastAt(i), thrash: thrashAt(i) };
      if (plays[i]) { frame.play = plays[i]; body.play(plays[i][0], plays[i][1]); }
      body.thrash = frame.thrash;
      body.step(dt, new THREE.Vector3(...pos), new THREE.Quaternion(...quat), speed, boost, frame.coast);
      if ((i + 1) % 15 === 0 || i === dts.length - 1) {
        frame.out = Object.fromEntries(Object.keys(body.out).map((n) => [n, [...body.out[n].toArray(), ...body.headPos[n].toArray()].map(round7)]));
      }
      frames.push(frame);
    });
    sharks[name] = { profile, length: L, TL: body.TL, clock: body.clock, bones: entry.bones, reset, frames };
  }
  return JSON.stringify({ config: { SWIM, STYLES, SHARKS, MOVES, BASIC_MOVES }, sharks });
})()`;

const profile = fs.mkdtempSync(path.join(os.tmpdir(), 'swim-golden-'));
const chrome = spawn(CHROME, ['--headless=new', `--remote-debugging-port=${PORT}`, `--user-data-dir=${profile}`,
  '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--no-first-run', '--no-default-browser-check', 'about:blank'],
{ stdio: 'ignore' });
let page;
for (let i = 0; i < 80 && !page; i++) {
  try { page = (await (await fetch(`http://127.0.0.1:${PORT}/json/list`)).json()).find((t) => t.type === 'page'); } catch { }
  if (!page) await sleep(250);
}
const ws = new WebSocket(page.webSocketDebuggerUrl);
await new Promise((r) => ws.addEventListener('open', r));
let nextId = 0;
const waiting = new Map();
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
    if (found && file.endsWith('.html')) body = Buffer.from('<!doctype html><html><head><meta charset="utf-8"></head><body>' + body + '</body></html>');
    send('Fetch.fulfillRequest', { requestId: msg.params.requestId, responseCode: found ? 200 : 404,
      responseHeaders: [{ name: 'Content-Type', value: TYPES[path.extname(file)] || 'application/octet-stream' }],
      body: body.toString('base64') });
  }
});
let code = 1;
try {
  await send('Runtime.enable');
  await send('Fetch.enable', { patterns: [{ urlPattern: 'https://tank.test/*', requestStage: 'Request' }] });
  await send('Page.navigate', { url: 'https://tank.test/index.html' });
  let ready = false;
  for (let i = 0; i < 100 && !ready; i++) {
    const r = await send('Runtime.evaluate', { expression: '!!(window.__tank && window.__tank.ready())', returnByValue: true });
    ready = r.result?.result?.value === true;
    if (!ready) await sleep(200);
  }
  if (!ready) throw new Error('the viewer never finished loading');
  const r = await send('Runtime.evaluate', { expression: SCENARIO, awaitPromise: true, returnByValue: true });
  if (r.result?.exceptionDetails) throw new Error(r.result.exceptionDetails.exception?.description || r.result.exceptionDetails.text);
  fs.mkdirSync(path.dirname(OUT), { recursive: true });
  fs.writeFileSync(OUT, r.result.result.value + '\n');
  console.log(`wrote ${path.relative(process.cwd(), OUT)} (${Math.round(fs.statSync(OUT).size / 1024)} KB)`);
  code = 0;
} catch (e) {
  console.log('FAIL', e.message);
} finally {
  ws.close();
  chrome.kill();
  await sleep(500);
  try { fs.rmSync(profile, { recursive: true, force: true }); } catch { }
  process.exit(code);
}
