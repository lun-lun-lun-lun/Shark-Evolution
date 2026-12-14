// The swim tank: load a player shark, let a finger lead it around, and pose its bones with swim.js every frame.
// The finger stands in for the game's movement: in Drag it pulls the snout along like the clip the user sent; in
// Swim a held finger is the stick, so the shark swims and steers towards it and glides to a stop when you let go, as
// it does in the game. Either way swim.js does the body, and the move buttons play its one-shot moves.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { SwimBody, SWIM, MOVES, BASIC_MOVES, profileFor, bankUp, frameQuat } from './swim.js';

// Swim mode moves the shark with the game's numbers (src/shared/Movement/MovementConfig.luau, first guesses): studs a
// second and radians a second for a 7.9-stud lemon shark, scaled to the shark's length as the game scales them.
const MOVE = {
  ref: 7.9, speedExp: 0.5, turnExp: -0.3, cruise: 0, swim: 30, boost: 54, accel: 3, decel: 1.8, turn: 3.6, boostTurn: 0.75,
  wander: 16.5,  // the viewer's own: Drag mode's idle wander, at the easy pace sharks used to cruise at
};
const DRAG_HZ = 1.5;                  // how tightly the snout follows the finger in Drag mode
const LOOK = 0.75;                    // how far the head turns to face you in Drag mode with Look at me on, when still
const MOVE_LABEL = { bite: 'Bite', shake: 'Shake', dodge: 'Dodge', roll: 'Roll', breach: 'Breach', hunch: 'Threat',
  slap: 'Tail slap', whip: 'Tail whip', strike: 'Ambush', slingshot: 'Slingshot', spin: 'Spin bite',
  corkscrew: 'Corkscrew', feed: 'Filter feed' };
const STYLE_LABEL = { lamnid: 'lamnid swimmer', requiem: 'requiem swimmer', hammerhead: 'hammerhead',
  bottom: 'bottom-dweller', eel: 'eel-like swimmer', giant: 'slow giant' };

const $ = (id) => document.getElementById(id);
const canvas = $('view'), statusEl = $('status'), hintEl = $('hint');
const store = {
  get(k) { try { return localStorage.getItem(k); } catch { return null; } },
  set(k, v) { try { localStorage.setItem(k, v); } catch { /* storage off: fine */ } },
};

let renderer;
try {
  renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true, powerPreference: 'high-performance' });
} catch (e) {
  fail('This browser can’t draw 3D (WebGL is off or unsupported).');
  throw e;
}
renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.setClearColor(0x000000, 0);
const scene = new THREE.Scene();
scene.fog = new THREE.Fog(0x2a75ad, 10, 100);
const camera = new THREE.PerspectiveCamera(40, 1, 0.05, 5000);
scene.add(new THREE.HemisphereLight(0xd8f1ff, 0x0b3d6e, 1.5));
const sun = new THREE.DirectionalLight(0xffffff, 1.9);
sun.position.set(0.4, 1, 0.35);
scene.add(sun);
const rim = new THREE.DirectionalLight(0x9fd8ff, 0.6);
rim.position.set(-0.5, 0.2, -1);
scene.add(rim);

// Marine snow, for a sense of depth and drift.
const snowGeo = new THREE.BufferGeometry();
const SNOW = 520;
snowGeo.setAttribute('position', new THREE.BufferAttribute(new Float32Array(SNOW * 3), 3));
const snowTex = (() => {
  const c = document.createElement('canvas'); c.width = c.height = 32;
  const g = c.getContext('2d'), grd = g.createRadialGradient(16, 16, 0, 16, 16, 16);
  grd.addColorStop(0, 'rgba(255,255,255,1)'); grd.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = grd; g.fillRect(0, 0, 32, 32);
  return new THREE.CanvasTexture(c);
})();
const snow = new THREE.Points(snowGeo, new THREE.PointsMaterial({ size: 1, map: snowTex, transparent: true, opacity: 0.55,
  depthWrite: false, color: 0xe6f6ff, sizeAttenuation: true }));
scene.add(snow);

// State.
let manifest = [], index = 0, shark = null, loadToken = 0;
const cache = new Map();
const view = { az: 0.55, el: 0.12, zoom: 1, dist: 30, target: new THREE.Vector3() };
const lead = {
  pos: new THREE.Vector3(), vel: new THREE.Vector3(), prevVel: new THREE.Vector3(), fwd: new THREE.Vector3(1, 0, 0),
  up: new THREE.Vector3(0, 1, 0), quat: new THREE.Quaternion(), boost: 0, wanderT: Math.random() * 100,
};
const input = { mode: 'drag', look: true, leading: false, target: new THREE.Vector3(), boostHeld: false };
const pointers = new Map();
let pinch = null;
const tmpV = new THREE.Vector3(), tmpV2 = new THREE.Vector3(), tmpQ = new THREE.Quaternion(), tmpQ2 = new THREE.Quaternion();
const ray = new THREE.Raycaster(), plane = new THREE.Plane(), ndc = new THREE.Vector2();

function fail(msg) { statusEl.textContent = msg; statusEl.classList.add('error'); statusEl.hidden = false; }

// ---------------------------------------------------------------- loading
async function start() {
  try {
    const res = await fetch('models/manifest.json');
    if (!res.ok) throw new Error('models/manifest.json: ' + res.status);
    manifest = (await res.json()).sharks;
  } catch (e) {
    fail('Couldn’t load the shark list (' + e.message + ').');
    return;
  }
  const pick = $('pick');
  let group = null;
  manifest.forEach((s, i) => {
    if (!group || group.dataset.tier !== s.tier) {
      group = document.createElement('optgroup');
      group.label = s.tier === '???' ? 'Tier ???' : 'Tier ' + s.tier;
      group.dataset.tier = s.tier;
      pick.append(group);
    }
    const o = document.createElement('option');
    o.value = String(i); o.textContent = s.label;
    group.append(o);
  });
  const saved = manifest.findIndex((s) => s.name === store.get('tank.shark'));
  const first = saved >= 0 ? saved : Math.max(0, manifest.findIndex((s) => s.name === 'great-white'));
  await select(first);
}

// A .gltf.json with its buffer embedded as a data: URI, as one binary glTF. The artifact host lets the page fetch()
// its own files but not data: URIs, so the buffer is decoded here instead of by GLTFLoader.
function toGLB(json) {
  const uri = json.buffers[0].uri;
  const text = atob(uri.slice(uri.indexOf(',') + 1));
  const bin = new Uint8Array(text.length);
  for (let i = 0; i < text.length; i++) bin[i] = text.charCodeAt(i);
  delete json.buffers[0].uri;
  const head = new TextEncoder().encode(JSON.stringify(json));
  const jsonLen = (head.length + 3) & ~3, binLen = (bin.length + 3) & ~3;
  const total = 12 + 8 + jsonLen + 8 + binLen;
  const out = new Uint8Array(total), view = new DataView(out.buffer);
  view.setUint32(0, 0x46546c67, true); view.setUint32(4, 2, true); view.setUint32(8, total, true); // "glTF", v2
  view.setUint32(12, jsonLen, true); view.setUint32(16, 0x4e4f534a, true); // "JSON"
  out.set(head, 20); out.fill(0x20, 20 + head.length, 20 + jsonLen);
  view.setUint32(20 + jsonLen, binLen, true); view.setUint32(24 + jsonLen, 0x004e4942, true); // "BIN"
  out.set(bin, 28 + jsonLen);
  return out.buffer;
}

// GLTFLoader loads embedded images with fetch() where the browser has createImageBitmap; the host may refuse that for
// blob: URLs but allows them in an <img>. Its parser picks its image loader as it's built, inside parse(), so hide
// createImageBitmap for that call only.
function parseGLB(glb) {
  return new Promise((resolve, reject) => {
    const saved = window.createImageBitmap;
    try {
      window.createImageBitmap = undefined;
      new GLTFLoader().parse(glb, '', resolve, reject);
    } finally {
      window.createImageBitmap = saved;
    }
  });
}

async function loadModel(entry) {
  if (cache.has(entry.name)) return cache.get(entry.name);
  const res = await fetch('models/' + entry.file);
  if (!res.ok) throw new Error(entry.file + ' answered ' + res.status);
  const gltf = await parseGLB(toGLB(await res.json()));
  cache.set(entry.name, gltf);
  if (cache.size > 4) {  // phones: keep a few, free the rest
    const [old] = cache.keys();
    if (old !== entry.name && (!shark || shark.entry.name !== old)) { disposeModel(cache.get(old)); cache.delete(old); }
  }
  return gltf;
}

function disposeModel(gltf) {
  gltf.scene.traverse((o) => {
    if (o.geometry) o.geometry.dispose();
    if (o.material) for (const m of [].concat(o.material)) { if (m.map) m.map.dispose(); m.dispose(); }
  });
}

async function select(i) {
  if (!manifest.length) return;
  index = (i + manifest.length) % manifest.length;
  const entry = manifest[index], token = ++loadToken;
  $('pick').value = String(index);
  $('name').textContent = entry.label;
  $('meta').innerHTML = '';
  statusEl.classList.remove('error');
  statusEl.textContent = 'Loading ' + entry.label;
  statusEl.hidden = false;
  let gltf;
  try {
    gltf = await loadModel(entry);
  } catch (e) {
    const why = String((e && e.message) || e);
    if (token === loadToken) fail('Couldn’t load the ' + entry.label + ' (' + (why.length > 140 ? why.slice(0, 140) + '…' : why) + ').');
    return;
  }
  if (token !== loadToken) return;
  statusEl.hidden = true;
  store.set('tank.shark', entry.name);
  setShark(entry, gltf);
}

function setShark(entry, gltf) {
  const keep = shark ? { pos: lead.pos.clone().divideScalar(shark.scale) } : null;
  if (shark) { scene.remove(shark.root); if (shark.helper) scene.remove(shark.helper); }
  const root = gltf.scene, bones = {};
  let mesh = null;
  root.traverse((o) => {
    if (o.isBone) bones[o.name] = o;
    if (o.isSkinnedMesh) mesh = o;
  });
  mesh.frustumCulled = false;
  for (const m of [].concat(mesh.material)) { m.side = THREE.FrontSide; m.needsUpdate = true; }  // Roblox culls back faces
  root.position.set(0, 0, 0); root.quaternion.identity(); root.scale.setScalar(1);
  // Rest orientations in model space (the armature's), before anything moves.
  const arm = bones.Root.parent;
  for (const b of Object.values(bones)) { b.position.copy(b.userData.restPos ??= b.position.clone()); b.quaternion.copy(b.userData.restQuat ??= b.quaternion.clone()); }
  root.updateMatrixWorld(true);
  const armInv = arm.matrixWorld.clone().invert(), restQ = {}, m4 = new THREE.Matrix4(), s = new THREE.Vector3(), p = new THREE.Vector3();
  for (const [name, b] of Object.entries(bones)) { restQ[name] = new THREE.Quaternion(); m4.multiplyMatrices(armInv, b.matrixWorld).decompose(p, restQ[name], s); }
  const profile = profileFor(entry.name), body = new SwimBody(entry.bones, profile);
  const driven = Object.keys(body.out).filter((n) => bones[n]).sort((a, b) => depth(entry.bones, a) - depth(entry.bones, b));
  const total = entry.box.max[2] - entry.box.min[2];  // snout to tail tip
  const helper = new THREE.SkeletonHelper(root);
  helper.material.depthTest = false; helper.material.transparent = true; helper.material.color = new THREE.Color(0xffd34d);
  helper.visible = $('bones').getAttribute('aria-pressed') === 'true';
  scene.add(root); scene.add(helper);
  shark = { entry, root, bones, mesh, arm, armInv, restQ, body, driven, total, helper, scale: body.length };
  $('meta').innerHTML = '<span class="tier">' + entry.tier + '</span>' + Math.round(entry.size_studs.y) + ' studs · ' +
    STYLE_LABEL[profile.styleName] + ' · ' + (index + 1) + '/' + manifest.length;
  buildMoves(profile);
  // Same place in the tank, scaled to the new shark, or a fresh start.
  lead.pos.copy(keep ? keep.pos.multiplyScalar(body.length) : new THREE.Vector3(-0.6 * body.length, 0, 0));
  lead.vel.set(0, 0, 0); lead.prevVel.set(0, 0, 0);
  frameQuat(lead.quat, lead.fwd, lead.up);
  body.reset(lead.pos, lead.quat);
  resetSnow(total);
  scene.fog.near = total * 2.2; scene.fog.far = total * 9;
  frame.last = performance.now();
}

function depth(bones, name) { let d = 0; for (let b = bones[name]; b && b.parent; b = bones[b.parent]) d++; return d; }

// ---------------------------------------------------------------- the lead (stand-in for the game's movement)
function wanderPoint(out, t, L) {
  const R = 0.75 * L;
  return out.set(R * Math.sin(0.21 * t) * Math.cos(0.083 * t), 0.32 * R * Math.sin(0.29 * t + 1.3), 0.8 * R * Math.cos(0.17 * t));
}

function steer(dt, target, L, boostHeld, base) {
  // The game's controls in miniature: turning towards the target at the shark's rate, the speed closing on `base`
  // (full stick, nothing, or the wander's pace) or on boost while it's held.
  const k = shark.total / MOVE.ref, rate = MOVE.turn * k ** MOVE.turnExp * (1 - (1 - MOVE.boostTurn) * lead.boost);
  tmpV.subVectors(target, lead.pos);
  if (tmpV.lengthSq() > 1e-8) {
    tmpV.normalize();
    const ang = Math.acos(THREE.MathUtils.clamp(lead.fwd.dot(tmpV), -1, 1)), max = rate * dt;
    if (ang > 1e-5) {
      tmpV2.crossVectors(lead.fwd, tmpV);
      if (tmpV2.lengthSq() < 1e-10) tmpV2.set(0, 1, 0);
      lead.fwd.applyQuaternion(tmpQ.setFromAxisAngle(tmpV2.normalize(), Math.min(ang, max))).normalize();
    }
  }
  lead.boost += ((boostHeld ? 1 : 0) - lead.boost) * (1 - Math.exp(-(boostHeld ? 6 : 2.5) * dt));
  const goal = (base + (MOVE.boost - base) * lead.boost) * k ** MOVE.speedExp, now = lead.vel.length();
  const speed = now + (goal - now) * (1 - Math.exp(-(goal > now ? MOVE.accel : MOVE.decel) * dt));
  lead.vel.copy(lead.fwd).multiplyScalar(speed);
  lead.pos.addScaledVector(lead.vel, dt);
}

function drag(dt, target, L) {
  // Drag: the snout follows the finger on a critically damped spring and faces the way it moves, or towards you.
  const w = 2 * Math.PI * DRAG_HZ;
  tmpV.subVectors(target, lead.pos).multiplyScalar(w * w).addScaledVector(lead.vel, -2 * w);
  lead.vel.addScaledVector(tmpV, dt);
  const max = 4.5 * L, sp = lead.vel.length();
  if (sp > max) lead.vel.multiplyScalar(max / sp);
  lead.pos.addScaledVector(lead.vel, dt);
  lead.boost += (0 - lead.boost) * (1 - Math.exp(-2.5 * dt));
  const goal = tmpV2.copy(lead.fwd);
  if (sp > 0.15 * L) goal.copy(lead.vel).normalize();
  if (input.look) {
    // Hold the finger still and it turns to look at you; drag and it faces the way it goes, so the body shows.
    const still = 1 - THREE.MathUtils.smoothstep(sp, 0.25 * L, 1.2 * L);
    tmpV.subVectors(camera.position, lead.pos).normalize();
    goal.lerp(tmpV, LOOK * still).normalize();
  }
  const ang = Math.acos(THREE.MathUtils.clamp(lead.fwd.dot(goal), -1, 1));
  if (ang > 1e-5) {
    const turn = Math.min(ang, Math.max(ang * (1 - Math.exp(-7 * dt)), 0), 9.5 * dt);
    tmpV.crossVectors(lead.fwd, goal);
    if (tmpV.lengthSq() < 1e-10) tmpV.set(0, 1, 0);
    lead.fwd.applyQuaternion(tmpQ.setFromAxisAngle(tmpV.normalize(), turn)).normalize();
  }
}

function updateLead(dt) {
  const L = shark.body.length;
  if (input.leading && input.mode === 'drag') drag(dt, input.target, L);
  else {
    let target = input.target, base = MOVE.swim;
    if (input.mode === 'swim' && !input.leading) {
      // Swim with the finger lifted: hold the heading and glide to a stop, as the game does with the stick let go.
      target = tmpV2.copy(lead.fwd).add(lead.pos).clone();
      base = MOVE.cruise;
    } else if (!input.leading) {
      lead.wanderT += dt;
      target = wanderPoint(tmpV2.set(0, 0, 0), lead.wanderT, L).clone();
      base = MOVE.wander;
    }
    if (input.mode === 'drag' && lead.pos.length() > 1.8 * L) target = new THREE.Vector3();  // strayed: head back
    steer(dt, target, L, input.boostHeld && input.mode === 'swim', base);
  }
  // Bank into turns from the sideways acceleration, then ease the roll.
  const acc = tmpV.subVectors(lead.vel, lead.prevVel).divideScalar(Math.max(dt, 1e-4));
  lead.prevVel.copy(lead.vel);
  acc.addScaledVector(lead.fwd, -acc.dot(lead.fwd));
  if (acc.length() > 8 * L) acc.setLength(8 * L);
  const upGoal = bankUp(tmpV2, lead.fwd, acc, L, shark.body.style.bankDeg);
  lead.up.lerp(upGoal, 1 - Math.exp(-SWIM.bank.rate * shark.body.clock * dt));
  lead.up.addScaledVector(lead.fwd, -lead.up.dot(lead.fwd)).normalize();
  frameQuat(lead.quat, lead.fwd, lead.up);
}

// ---------------------------------------------------------------- bones
function applyBones() {
  const { body, bones, restQ, driven } = shark;
  for (const name of driven) {
    const bone = bones[name], parent = body.rest[name].parent;
    if (!parent) {
      bone.position.copy(body.headPos[name]);
      bone.quaternion.copy(body.out[name]).multiply(restQ[name]);
    } else {
      if (name === 'Jaw') {  // the goblin shark's jaws shoot out: place the jaw where the body puts it
        tmpQ.copy(body.out[parent]).multiply(restQ[parent]).invert();
        bone.position.subVectors(body.headPos.Jaw, body.headPos[parent]).applyQuaternion(tmpQ);
      }
      // local = rest(p)⁻¹ · delta(p)⁻¹ · delta(b) · rest(b)
      tmpQ.copy(restQ[parent]).invert().multiply(tmpQ2.copy(body.out[parent]).invert()).multiply(body.out[name]).multiply(restQ[name]);
      bone.quaternion.copy(tmpQ);
    }
  }
}

// ---------------------------------------------------------------- camera and snow
function frameCamera() {
  const w = canvas.clientWidth || 1, h = canvas.clientHeight || 1;
  camera.aspect = w / h;
  const fovV = THREE.MathUtils.degToRad(camera.fov), fovH = 2 * Math.atan(Math.tan(fovV / 2) * camera.aspect);
  const r = 0.78 * (shark ? shark.total : 30);
  view.dist = r / Math.sin(Math.min(fovV, fovH) / 2) * view.zoom;
  view.el = THREE.MathUtils.clamp(view.el, -1.25, 1.25);
  camera.position.set(Math.sin(view.az) * Math.cos(view.el), Math.sin(view.el), Math.cos(view.az) * Math.cos(view.el))
    .multiplyScalar(view.dist).add(view.target);
  camera.near = view.dist * 0.02; camera.far = view.dist * 12;
  camera.lookAt(view.target);
  camera.updateProjectionMatrix();
}

function resetSnow(total) {
  const a = snowGeo.attributes.position.array, R = total * 2.6;
  for (let i = 0; i < SNOW; i++) {
    a[3 * i] = (Math.random() * 2 - 1) * R; a[3 * i + 1] = (Math.random() * 2 - 1) * R; a[3 * i + 2] = (Math.random() * 2 - 1) * R;
  }
  snowGeo.attributes.position.needsUpdate = true;
  snow.material.size = total * 0.018;
}

function driftSnow(dt) {
  if (!shark) return;
  const a = snowGeo.attributes.position.array, R = shark.total * 2.6, fall = shark.total * 0.02 * dt;
  for (let i = 0; i < SNOW; i++) {
    let y = a[3 * i + 1] - fall * (0.5 + (i % 7) / 7);
    if (y < -R) y += 2 * R;
    a[3 * i + 1] = y;
  }
  snowGeo.attributes.position.needsUpdate = true;
}

// ---------------------------------------------------------------- input
function pointerTarget(e) {
  const rect = canvas.getBoundingClientRect();
  ndc.set(((e.clientX - rect.left) / rect.width) * 2 - 1, -((e.clientY - rect.top) / rect.height) * 2 + 1);
  ray.setFromCamera(ndc, camera);
  camera.getWorldDirection(tmpV);
  plane.setFromNormalAndCoplanarPoint(tmpV, view.target);
  if (!ray.ray.intersectPlane(plane, input.target)) return;
  const lim = 1.15 * (shark ? shark.total : 30);
  input.target.sub(view.target);
  if (input.target.length() > lim) input.target.setLength(lim);
  input.target.add(view.target);
}

function orbitBy(dx, dy) {
  view.az -= dx * 0.008; view.el += dy * 0.008;
}

canvas.addEventListener('contextmenu', (e) => e.preventDefault());
canvas.addEventListener('pointerdown', (e) => {
  canvas.setPointerCapture(e.pointerId);
  pointers.set(e.pointerId, { x: e.clientX, y: e.clientY, orbit: e.button === 2 || e.shiftKey || e.ctrlKey || e.altKey });
  hintEl.classList.add('gone'); store.set('tank.hinted', '1');
  if (pointers.size === 1 && !pointers.get(e.pointerId).orbit) { input.leading = true; pointerTarget(e); }
  else { input.leading = false; pinch = null; }
});
canvas.addEventListener('pointermove', (e) => {
  const p = pointers.get(e.pointerId);
  if (!p) return;
  const dx = e.clientX - p.x, dy = e.clientY - p.y;
  p.x = e.clientX; p.y = e.clientY;
  if (pointers.size === 1) {
    if (p.orbit) orbitBy(dx, dy);
    else if (input.leading) pointerTarget(e);
  } else if (pointers.size === 2) {
    const [a, b] = [...pointers.values()];
    const d = Math.hypot(a.x - b.x, a.y - b.y);
    if (pinch) view.zoom = THREE.MathUtils.clamp(view.zoom * pinch / Math.max(d, 1), 0.35, 2.5);
    pinch = d;
    orbitBy(dx / 2, dy / 2);
  }
});
const lift = (e) => {
  pointers.delete(e.pointerId);
  if (pointers.size === 0) input.leading = false;
  pinch = null;
};
canvas.addEventListener('pointerup', lift);
canvas.addEventListener('pointercancel', lift);
canvas.addEventListener('wheel', (e) => {
  e.preventDefault();
  view.zoom = THREE.MathUtils.clamp(view.zoom * Math.exp(e.deltaY * 0.0012), 0.35, 2.5);
}, { passive: false });
canvas.addEventListener('keydown', (e) => {
  if (e.key === 'ArrowRight') select(index + 1);
  if (e.key === 'ArrowLeft') select(index - 1);
  const b = movesEl.children[Number(e.key) - 1];  // 1-7 play the moves, in the buttons' order
  if (b) b.click();
});

// The move buttons: the shark's signature first, then the moves every shark has.
const movesEl = $('moves');
function buildMoves(profile) {
  movesEl.textContent = '';
  const list = BASIC_MOVES.includes(profile.special) ? BASIC_MOVES : [profile.special, ...BASIC_MOVES];
  for (const name of list) {
    const b = document.createElement('button');
    b.textContent = MOVE_LABEL[name] ?? name;
    b.dataset.move = name;
    if (name === profile.special) { b.classList.add('special'); b.title = 'This shark’s signature move'; }
    b.onclick = () => { if (shark) shark.body.play(name); hintEl.classList.add('gone'); };
    movesEl.append(b);
  }
}
function showMove() {
  for (const b of movesEl.children) b.classList.toggle('playing', !!shark && shark.body.isPlaying(b.dataset.move));
}

$('prev').onclick = () => select(index - 1);
$('next').onclick = () => select(index + 1);
$('pick').onchange = (e) => select(Number(e.target.value));
function setMode(mode) {
  input.mode = mode;
  $('mode-drag').setAttribute('aria-pressed', String(mode === 'drag'));
  $('mode-swim').setAttribute('aria-pressed', String(mode === 'swim'));
  $('look').hidden = mode !== 'drag';
  $('boost').hidden = mode !== 'swim';
  hintEl.textContent = mode === 'drag'
    ? 'Drag the shark around, or tap a move. Two fingers or right-drag turn the view; pinch or scroll to zoom.'
    : 'Hold a finger where the shark should swim, hold Boost to speed up, and tap a move.';
}
$('mode-drag').onclick = () => setMode('drag');
$('mode-swim').onclick = () => setMode('swim');
$('look').onclick = (e) => { input.look = !input.look; e.currentTarget.setAttribute('aria-pressed', String(input.look)); };
$('bones').onclick = (e) => {
  const on = e.currentTarget.getAttribute('aria-pressed') !== 'true';
  e.currentTarget.setAttribute('aria-pressed', String(on));
  if (shark) shark.helper.visible = on;
};
const boostBtn = $('boost');
const boostOn = (e) => { e.preventDefault(); input.boostHeld = true; boostBtn.classList.add('held'); };
const boostOff = () => { input.boostHeld = false; boostBtn.classList.remove('held'); };
boostBtn.addEventListener('pointerdown', boostOn);
boostBtn.addEventListener('pointerup', boostOff);
boostBtn.addEventListener('pointercancel', boostOff);
boostBtn.addEventListener('pointerleave', boostOff);
if (store.get('tank.hinted')) setTimeout(() => hintEl.classList.add('gone'), 2500);

// ---------------------------------------------------------------- the loop
function resize() {
  const w = canvas.clientWidth, h = canvas.clientHeight;
  if (canvas.width !== Math.round(w * renderer.getPixelRatio()) || canvas.height !== Math.round(h * renderer.getPixelRatio())) {
    renderer.setSize(w, h, false);
  }
}

// As in the game (src/client/Look/SharkLooks.luau): starting a boost rolls the shark, at most once every 3 seconds,
// and not over a move that's playing.
const BOOST_ROLL = { move: 'roll', cooldown: 3 };
const boostRoll = { was: false, at: -Infinity, t: 0 };

function tick(dt) {
  if (!shark) return;
  boostRoll.t += dt;
  const boosting = input.mode === 'swim' && input.boostHeld;
  if (boosting && !boostRoll.was && !shark.body.isPlaying(BOOST_ROLL.move) && boostRoll.t - boostRoll.at >= BOOST_ROLL.cooldown) {
    boostRoll.at = boostRoll.t;
    shark.body.play(BOOST_ROLL.move);
  }
  boostRoll.was = boosting;
  updateLead(dt);
  // Swim mode: the camera keeps the shark in view. Drag mode: it eases back to the tank's middle while you let go.
  if (input.mode === 'swim') view.target.lerp(tmpV.copy(lead.fwd).multiplyScalar(-0.45 * shark.body.length).add(lead.pos), 1 - Math.exp(-1.6 * dt));
  else if (!input.leading) view.target.multiplyScalar(Math.exp(-0.8 * dt));
  shark.body.step(dt, lead.pos, lead.quat, lead.vel.length() / shark.body.length, lead.boost);
  applyBones();
  showMove();
}

function frame(now) {
  const dt = Math.min(Math.max((now - (frame.last ?? now)) / 1000, 0), 1 / 15);
  frame.last = now;
  if (!frame.paused) tick(dt);
  driftSnow(dt);
  resize();
  frameCamera();
  renderer.render(scene, camera);
  requestAnimationFrame(frame);
}

// A small hook for automated checks: run the tank on a fixed clock with a scripted finger, then draw one frame.
window.__tank = {
  select: (name) => select(manifest.findIndex((s) => s.name === name)),
  ready: () => !!shark && statusEl.hidden,
  run(seconds, script = null, fps = 60) {
    frame.paused = true;
    const dt = 1 / fps;
    for (let t = 0; t < seconds; t += dt) {
      if (script) {
        const s = script(t, shark.total);
        input.mode = s.mode ?? input.mode; input.look = s.look ?? input.look; input.boostHeld = !!s.boost;
        input.leading = !!s.target;
        if (s.target) input.target.set(s.target[0], s.target[1], s.target[2]);
      }
      tick(dt);
    }
    resize(); frameCamera(); renderer.render(scene, camera);
    return { pos: lead.pos.toArray(), length: shark.body.length, total: shark.total };
  },
  resume() { frame.paused = false; input.leading = false; },
  play(name) { shark.body.play(name); },
  view, lead, input, SWIM, get shark() { return shark; },
  reload() { if (shark) setShark(shark.entry, cache.get(shark.entry.name)); },
};

setMode('drag');
requestAnimationFrame(frame);
start();
