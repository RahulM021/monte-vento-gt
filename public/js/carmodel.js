// Builds drawable cars from the Blender GLBs: merges parts, paints liveries, animates wheels and body.
import * as THREE from 'three';
import { toFloat, SPONSORS, now } from './world.js';



const LOOK = { black: [.012, .012, .013], carbon: [.022, .023, .026], rubber: [.017, .017, .018], tyremark: [.75, .60, .05], caliper: [.62, .03, .02], rim: [.075, .078, .085], disc: [.30, .29, .28], chrome: [.75, .76, .78], lampglass: [.05, .055, .06], glass: [.006, .008, .010], led: [.9, .95, 1], tail: [.30, 0, .004], paint: [1, 1, 1], white: [.72, .72, .70], canopy: [.80, .47, .012], seat: [.22, .012, .02], skin: [.34, .17, .09], khaki: [.33, .24, .12], suita: [1, 1, 1], suitb: [1, 1, 1], denim: [.035, .06, .13], tan: [.24, .11, .04] };
const GROUP = { black: 'solid', carbon: 'solid', rubber: 'solid', tyremark: 'solid', caliper: 'solid', white: 'solid', rim: 'metal', disc: 'metal', chrome: 'metal', glass: 'glass', lampglass: 'glass', clear: 'clear', led: 'led', tail: 'tail', paint: 'paint', suita: 'suita', suitb: 'suitb' };

function merge(list) {
  let nv = 0, ni = 0; for (const [g] of list) { nv += g.attributes.position.count; ni += g.index.count; } const P = new Float32Array(nv * 3), N = new Float32Array(nv * 3), U = new Float32Array(nv * 2), C = new Float32Array(nv * 3), I = new Uint32Array(ni); let v = 0, k = 0;
  for (const [g, c] of list) { const n = g.attributes.position.count; P.set(g.attributes.position.array, v * 3); N.set(g.attributes.normal.array, v * 3); if (g.attributes.uv) U.set(g.attributes.uv.array, v * 2); for (let i = 0; i < n; i++) C.set(c, (v + i) * 3); for (let i = 0; i < g.index.count; i++) I[k++] = g.index.getX(i) + v; v += n; }
  const o = new THREE.BufferGeometry(); o.setAttribute('position', new THREE.BufferAttribute(P, 3)); o.setAttribute('normal', new THREE.BufferAttribute(N, 3)); o.setAttribute('uv', new THREE.BufferAttribute(U, 2)); o.setAttribute('color', new THREE.BufferAttribute(C, 3)); o.setIndex(new THREE.BufferAttribute(I, 1)); return o;
}

export function prepCar(gltf) { // -> { body:{solid,metal,..}, body_lod:{..}, wheelF:{..}, ... }
  const out = {}; gltf.scene.updateMatrixWorld(true);
  gltf.scene.traverse(o => { if (!o.isMesh) return; let p = o; while (p && !/^(body|wheel[FR]|caliper|fork|rider)(_lod)?$/.test(p.name)) p = p.parent; if (!p) return; const low = p.name.endsWith('_lod'), wheel = p.name.startsWith('wheel'); const g = toFloat(o.geometry.clone()); g.applyMatrix4(o.matrixWorld); const m = o.material.name.replace(/\.\d+$/, ''); let k = GROUP[m] || 'solid'; if (low && (k == 'metal' || k == 'led')) k = 'solid'; if (low && wheel) k = 'solid'; ((out[p.name] ||= {})[k] ||= []).push([g, LOOK[m] || [.1, .1, .1]]); });
  for (const p in out) for (const k in out[p]) out[p][k] = merge(out[p][k]); return out;
}

export const SCHEMES = [
  { a: '#b80f16', b: '#f4f3ef', c: '#17181b', n: 7 }, { a: '#0d3f9e', b: '#f0c400', c: '#0a1430', n: 21 }, { a: '#f1f1ee', b: '#d4141c', c: '#17223a', n: 44 }, { a: '#e9b500', b: '#16171a', c: '#ffffff', n: 88 }, { a: '#1b1d21', b: '#d9601a', c: '#e8e6df', n: 5 }, { a: '#0a6b52', b: '#e9e2cf', c: '#c99a2e', n: 33 }, { a: '#d9560c', b: '#0f2a55', c: '#f3f3f0', n: 12 }, { a: '#8f9aa5', b: '#b80f16', c: '#1a1c20', n: 63 }];

// where the number and the sponsor names go on bodies that differ from the usual shape: num [along, up, size], ad [name, along, up, height, width, background], top [along, size, facing]
const SPOT = {
  goliath: { num: [1.32, .56, 1.0], sy: .55, ad: [[3, -.35, .47, .17, .95, 'a'], [5, 1.32, .33, .13, .8, 'a']], top: [] },
  rusty: { flames: 1, num: [-.62, .74, .74], ad: [], top: [] }, skarab: { num: [-.22, .55, .52], ad: [[3, .95, .62, .09, .55, 'a']], top: [[1.0, .55, -1], [-.2, .9, 1]] },
  pixie: { num: [.02, .55, .72], ad: [[3, -.98, .74, .08, .55, 'a']], top: [[1.08, .62, -1]] }, bolide: { num: [.45, .58, .80], ad: [[3, -.95, .62, .09, .6, 'a']], top: [[1.15, .60, -1]] },
  kivi: { num: [.02, .62, .86], ad: [[3, -1.60, .78, .075, .4, 'a'], [5, 0, .30, .085, .8, 'w']], top: [[1.35, .9, -1], [.0, 1, 1]] }, cuneo: { num: [.12, .52, .84], ad: [[3, -1.62, .66, .09, .6, 'a'], [5, .05, .33, .08, .8, 'w']], top: [[1.75, .9, -1], [-.25, .7, 1]] },
  voltra: { num: [-.05, .57, .60], ad: [[3, -1.42, .52, .10, .6, 'a'], [5, 1.42, .66, .06, .5, 'a']], top: [[1.80, .85, -1]] }, serafina: { num: [-.14, .56, .80], ad: [[3, -1.50, .74, .085, .6, 'a'], [5, .05, .25, .09, .8, 'w']], top: [[1.55, .8, -1], [-1.55, .7, 1]] } };
export function livery(sc, size, style, kind, key) {
  const c = document.createElement('canvas'); c.width = c.height = size; const g = c.getContext('2d'), S = size; const X = x => (x + 2.5) / 5 * S, T = y => (1.1 - y) / 2.2 * .5 * S, L = z => S - z / 1.35 * .25 * S, R = z => .75 * S - z / 1.35 * .25 * S, F = '"Saira Extra Condensed", "Baloo 2", "Arial Narrow", sans-serif', px = m => m * S / 5;
  g.fillStyle = sc.a; g.fillRect(0, 0, S, S); const poly = (P, f, col) => { g.fillStyle = col; g.beginPath(); P.forEach(([x, y], i) => i ? g.lineTo(X(x), f(y)) : g.moveTo(X(x), f(y))); g.closePath(); g.fill(); };
  if (kind == 'bike') return bikePaint(c, g, sc, S, style, F, key);
  if (kind == 'auto') return autoPaint(c, g, sc, poly, { X, T, L, R, px, F });
  // top
  if (style == 0) { for (const s of [1, -1]) { poly([[2.5, .07 * s], [2.5, .30 * s], [-2.5, .34 * s], [-2.5, .09 * s]], T, sc.b); poly([[2.5, .33 * s], [2.5, .355 * s], [-2.5, .395 * s], [-2.5, .37 * s]], T, sc.b); } }
  if (style == 1) { poly([[2.5, 1.1], [2.5, -1.1], [2.02, -1.1], [1.5, 0], [2.02, 1.1]], T, sc.b); poly([[1.99, 1.1], [1.47, 0], [1.99, -1.1], [1.90, -1.1], [1.38, 0], [1.90, 1.1]], T, sc.c); poly([[-1.5, 1.1], [-1.9, 0], [-1.5, -1.1], [-2.5, -1.1], [-2.5, 1.1]], T, sc.b); }
  if (style == 2) { poly([[2.5, -.15], [2.5, -1.1], [-2.5, -1.1], [-2.5, .35], [-.4, .05]], T, sc.b); poly([[2.5, -.15], [-.4, .05], [-2.5, .35], [-2.5, .43], [-.4, .12], [2.5, -.10]], T, sc.c); }
  // sides
  for (const f of [L, R]) {
    if (style == 0) { poly([[2.5, .0], [2.5, .20], [-2.5, .36], [-2.5, 0]], f, sc.c); poly([[2.5, .215], [2.5, .235], [-2.5, .42], [-2.5, .38]], f, sc.b); }
    if (style == 1) { poly([[1.2, 0], [.55, 1.35], [.15, 1.35], [.8, 0]], f, sc.b); poly([[.74, 0], [.09, 1.35], [0, 1.35], [.65, 0]], f, sc.c); poly([[-1.35, 0], [-1.95, 1.35], [-2.5, 1.35], [-2.5, 0]], f, sc.b); poly([[2.5, 0], [2.5, .28], [1.9, .28], [1.7, 0]], f, sc.c); }
    if (style == 2) { poly([[2.5, 0], [2.5, .34], [.6, .30], [-1.2, .62], [-2.5, .95], [-2.5, 0]], f, f == R ? sc.b : sc.c); poly([[2.5, .34], [.6, .30], [-1.2, .62], [-2.5, .95], [-2.5, 1.0], [-1.2, .66], [.6, .33], [2.5, .37]], f, f == R ? sc.c : sc.b); }
  }
  const txt = (s, x, y, h, col, rot, mir, w) => { g.save(); g.translate(x, y); g.rotate(rot); if (mir) g.scale(-1, 1); g.font = `800 ${h}px ${F}`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = col; g.fillText(s, 0, h * .05, w); g.restore(); };
  const plate = (x, y, w, h, rot, mir, big) => { g.save(); g.translate(x, y); g.rotate(rot); if (mir) g.scale(-1, 1); g.fillStyle = '#f7f7f4'; g.beginPath(); g.roundRect ? g.roundRect(-w / 2, -h / 2, w, h, h * .12) : g.rect(-w / 2, -h / 2, w, h); g.fill(); g.fillStyle = '#c8161d'; g.fillRect(-w / 2, h * .33, w, h * .17); g.fillStyle = '#111'; g.font = `800 ${big}px ${F}`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(sc.n, 0, -h * .055); g.restore(); };
  if (kind == 'formula') { // slim bodywork: small numbers on the nose and engine cover, sponsors on the sidepods
    for (const [f, m] of [[L, 1], [R, 0]]) { txt(SPONSORS[(sc.n * 3) % 12], X(-.42), f(.33), px(.17), luma(style == 1 ? sc.a : sc.c) ? '#16171a' : '#fff', 0, m, px(.85)); txt(sc.n, X(-.98), f(.68), px(.20), luma(sc.a) ? '#16171a' : '#fff', 0, m); txt(SPONSORS[(sc.n + 4) % 12], X(-2.22), f(.80), px(.10), '#fff', 0, m, px(.46)); } plate(X(1.12), T(0), px(.26), px(.22), -Math.PI / 2, 0, px(.20));
  } else {
  const q = SPOT[key] || {}, [nx, nz, ns] = q.num || [.08, .56, 1], sy = q.sy || 1, ink = v => luma(v) ? '#16171a' : '#fff';
  if (q.flames) for (const f of [L, R]) for (const [k, col] of [[1, sc.b], [.72, '#ffd23f'], [.42, sc.c]]) { g.fillStyle = col; g.beginPath(); g.moveTo(X(.75), f(.40)); for (let i = 0; i < 5; i++) { const z = .46 + i * .105, tip = .75 - (1.05 + .35 * Math.sin(i * 2.4)) * k, d = .05 * k; g.quadraticCurveTo(X(.45), f(z - d), X(tip), f(z + .03)); g.quadraticCurveTo(X(.48), f(z + d * .6), X(.62), f(z + .052)); } g.lineTo(X(.75), f(1.0)); g.fill(); }
  for (const [f, m] of [[L, 1], [R, 0]]) { g.save(); g.translate(X(nx), f(nz)); g.scale(1, sy); plate(0, 0, px(.50 * ns), px(.42 * ns), 0, m, px(.40 * ns)); g.restore(); for (const [k, x, z, h, w, on] of q.ad || [[3, -1.45, .79, .085, .7, 'a'], [5, .05, .245, .10, .9, 'w'], [1, 1.95, .50, .075, .42, 'a']]) { g.save(); g.translate(X(x), f(z)); g.scale(1, sy); txt(SPONSORS[(sc.n * k + (k == 5 ? 1 : k == 1 ? 4 : 0)) % 12], 0, 0, px(h), on == 'w' ? '#fff' : ink(sc[on]), 0, m, px(w)); g.restore(); } }
  for (const [x, s, r] of q.top || [[1.82, .78, -1], [-.30, 1, 1]]) plate(X(x), T(0), px(.46 * s), px(.37 * s), r * Math.PI / 2, 0, px(.36 * s));
  }
  const t = new THREE.CanvasTexture(c); t.flipY = false; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}
// auto-rickshaw: plain body with a waistband, number, and painted borders in the Indian theme
function autoPaint(c, g, sc, poly, { X, T, L, R, px, F }) {
  const txt = (s, x, y, h, col, mir, w) => { g.save(); g.translate(x, y); if (mir) g.scale(-1, 1); g.font = `800 ${h}px ${F}`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = col; g.fillText(s, 0, h * .05, w); g.restore(); }, dot = (x, y, r, col) => { g.fillStyle = col; g.beginPath(); g.arc(x, y, r, 0, 6.3); g.fill(); };
  for (const [f, m] of [[L, 1], [R, 0]]) {
    poly([[2.5, .90], [2.5, .985], [-2.5, .985], [-2.5, .90]], f, sc.b); poly([[2.5, .30], [2.5, .40], [-2.5, .40], [-2.5, .30]], f, sc.c);
    dot(X(-.62), f(.72), px(.15), '#f7f7f4'); txt(sc.n, X(-.62), f(.715), px(.22), '#111', m); txt(now.india ? 'TOOFAN' : 'MV TAXI', X(-1.03), f(.74), px(.10), luma(sc.a) ? '#16171a' : '#fff', m, px(.42));
  }
  poly([[2.5, .10], [2.5, -.10], [.6, -.10], [.6, .10]], T, sc.b); const t = new THREE.CanvasTexture(c); t.flipY = false; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}
// race bike: the texture holds one side view above the other, about 2.2 m long and 1.2 m high
function bikePaint(c, g, sc, S, style, F, key) {
  const X = x => (x + 1.2) / 2.4 * S, L = z => S - z / 2.4 * S, R = z => S / 2 - z / 2.4 * S, px = m => m * S / 2.4, ink = h => luma(h) ? '#16171a' : '#ffffff';
  for (const [f, m] of [[L, 1], [R, 0]]) {
    g.save(); g.beginPath(); g.rect(0, m ? S / 2 : 0, S, S / 2); g.clip(); const poly = (P, col) => { g.fillStyle = col; g.beginPath(); P.forEach(([x, y], i) => i ? g.lineTo(X(x), f(y)) : g.moveTo(X(x), f(y))); g.closePath(); g.fill(); };
    const txt = (s, x, z, h, col, w, edge, rot = 0, it = 'italic ') => { g.save(); g.translate(X(x), f(z)); g.rotate(m ? -rot : rot); if (m) g.scale(-1, 1); g.font = `${it}800 ${px(h)}px ${F}`; g.textAlign = 'center'; g.textBaseline = 'middle'; if (edge) { g.lineWidth = px(h) * .16; g.lineJoin = 'round'; g.strokeStyle = edge; g.strokeText(s, 0, px(h) * .05, w && px(w)); } g.fillStyle = col; g.fillText(s, 0, px(h) * .05, w && px(w)); g.restore(); };
    const oval = (x, z, rx, rz, col) => { g.fillStyle = col; g.beginPath(); g.ellipse(X(x), f(z), px(rx), px(rz), 0, 0, 6.3); g.fill(); }, ad = k => SPONSORS[k % 12];
    if (key == 'kaze') { // square fairing: broad level bands and a number on an oval
      poly([[1.2, 0], [1.2, .72], [-1.2, .72], [-1.2, 0]], sc.b); poly([[1.2, .72], [1.2, .765], [-1.2, .765], [-1.2, .72]], sc.c); poly([[1.2, .79], [1.2, .81], [-1.2, .81], [-1.2, .79]], sc.c); if (style == 1) poly([[.62, 0], [.50, 1.2], [.42, 1.2], [.54, 0]], sc.c);
      oval(.42, .90, .125, .095, '#f7f7f4'); txt(sc.n, .42, .90, .17, '#111', .2, 0, 0, ''); oval(-.76, .885, .085, .062, '#f7f7f4'); txt(sc.n, -.76, .885, .11, '#111', .14, 0, 0, ''); txt(ad(sc.n * 3), .47, .645, .065, ink(sc.b), .34); txt(ad(sc.n + 4), -.25, .55, .045, ink(sc.b), .18);
    } else if (key == 'mistral') { poly([[.02, 1.2], [.20, .55], [.32, .55], [.14, 1.2]], sc.b); poly([[-.03, 1.2], [.15, .55], [.18, .55], [.0, 1.2]], sc.c); poly([[-.50, .7], [-.42, 1.2], [-1.2, 1.2], [-1.2, .7]], style == 1 ? sc.c : sc.b); txt(sc.n, -.50, .895, .085, '#fff', .12, '#111'); txt(ad(sc.n * 3), .10, .195, .05, ink(sc.a), .24);
    } else if (key == 'zanzara') { poly([[.45, 0], [.45, .88], [.05, 1.02], [-.10, .86], [-.10, 0]], style == 2 ? sc.c : sc.b); poly([[.45, .88], [.05, 1.02], [.05, 1.05], [.45, .92]], sc.c); poly([[-.55, .7], [-.42, 1.2], [-1.2, 1.2], [-1.2, .7]], sc.b); poly([[1.2, .7], [1.2, .9], [.78, .9], [.72, .7]], sc.b); oval(-.45, .905, .095, .068, '#f7f7f4'); txt(sc.n, -.45, .905, .115, '#111', .16); txt(ad(sc.n * 3), .20, .93, .055, ink(style == 2 ? sc.c : sc.b), .28, 0, .28);
    } else if (key == 'baron') { poly([[.40, 0], [.40, .745], [.10, .775], [-.30, .735], [-.30, 0]], sc.b); poly([[.40, .745], [.10, .775], [-.30, .735], [-.30, .748], [.10, .790], [.40, .760]], sc.c); txt(now.india ? 'Nawab' : 'Baron', .04, .838, .085, ink(sc.a) == '#ffffff' ? '#ffd98a' : '#5a1a10', .24, 0, -.04); for (const x0 of [.86, -.86]) for (const r of [.392, .405]) { g.strokeStyle = sc.b; g.lineWidth = px(r == .392 ? .012 : .004); g.beginPath(); g.arc(X(x0), f(.33), px(r), 0, 6.3); g.stroke(); }
    } else {
      if (style == 0) { poly([[1.2, 0], [1.2, .62], [.42, .52], [.0, .30], [-.6, .20], [-.6, 0]], sc.c); poly([[1.2, .64], [.42, .55], [.0, .33], [-.6, .23], [-.6, .30], [.0, .40], [.40, .62], [1.2, .72]], sc.b); poly([[1.2, 1.0], [.55, 1.04], [.2, .92], [.2, .96], [.55, 1.2], [1.2, 1.2]], sc.b); poly([[-.45, .72], [-1.2, .92], [-1.2, 1.0], [-.45, .80]], sc.b); }
      if (style == 1) { poly([[1.2, 0], [1.2, 1.2], [.62, 1.2], [.44, .72], [.60, 0]], sc.b); poly([[.59, 1.2], [.41, .72], [.57, 0], [.49, 0], [.33, .72], [.51, 1.2]], sc.c); poly([[.10, 0], [-.10, .42], [-.6, .42], [-.6, 0]], sc.c); poly([[-.74, 0], [-.66, 1.2], [-1.2, 1.2], [-1.2, 0]], sc.b); }
      if (style == 2) { poly([[1.2, .90], [.4, .72], [-.1, .46], [-.6, .36], [-.6, 0], [1.2, 0]], sc.b); poly([[1.2, .90], [.4, .72], [-.1, .46], [-.6, .36], [-.6, .41], [-.1, .52], [.4, .78], [1.2, .95]], sc.c); poly([[-.35, .72], [-1.2, .92], [-1.2, 1.2], [-.62, 1.2]], sc.c); }
      txt(sc.n, .565, .875, .19, '#fff', .26, '#111'); txt(ad(sc.n * 3), .10, .30, .085, style == 1 ? ink(sc.a) : ink(style == 0 ? sc.c : sc.b), .40); txt(sc.n, -.72, .92, .10, '#fff', .16, '#111'); txt(ad(sc.n + 4), .72, .795, .045, '#fff', .13);
    }
    g.restore();
  }
  const t = new THREE.CanvasTexture(c); t.flipY = false; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}
function signs(sc) { // tailboard slogan and number plate
  const c = document.createElement('canvas'); c.width = 512; c.height = 160; const g = c.getContext('2d'), F = '"Saira Extra Condensed", "Baloo 2", sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle';
  g.fillStyle = '#14171c'; g.fillRect(0, 80, 512, 80); g.fillStyle = '#ffc21a'; g.font = `800 66px ${F}`; g.fillText(now.india ? 'HORN  OK  PLEASE' : 'HIGH SPEED TAXI', 256, 124, 490);
  g.fillStyle = '#f7c600'; g.fillRect(0, 0, 512, 80); g.fillStyle = '#111'; g.font = `800 70px ${F}`; g.fillText('MV ' + String(sc.n).padStart(2, '0') + ' GT', 256, 44, 470); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}
const luma = h => { const n = parseInt(h.slice(1), 16); return ((n >> 16) * .3 + ((n >> 8) & 255) * .59 + (n & 255) * .11) > 120; };

let shared; function common() {
  if (shared) return shared; const S = THREE.MeshStandardMaterial; const c = document.createElement('canvas'); c.width = 128; c.height = 64; const g = c.getContext('2d'); const im = g.createImageData(128, 64); for (let y = 0; y < 64; y++) for (let x = 0; x < 128; x++) { const u = Math.abs(x - 63.5) / 63.5, v = Math.abs(y - 31.5) / 31.5, d = Math.max(0, 1 - Math.pow(Math.pow(u, 5) + Math.pow(v, 4), .5)); im.data[(y * 128 + x) * 4 + 3] = 215 * Math.min(1, d * 1.5) ** 1.3; } g.putImageData(im, 0, 0);
  return shared = { solid: new S({ vertexColors: true, roughness: .5, metalness: .05 }), metal: new S({ vertexColors: true, roughness: .28, metalness: .92, envMapIntensity: 1.3 }), glass: new S({ vertexColors: true, roughness: .035, metalness: .15, envMapIntensity: 1.25 }), led: new S({ color: 0xffffff, emissive: 0xdfeaff, emissiveIntensity: 2.6, roughness: .3 }), clear: new S({ color: 0x8fa6b2, transparent: true, opacity: .20, roughness: .04, metalness: .3, depthWrite: false, side: THREE.DoubleSide, envMapIntensity: 1.6 }), blob: new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(c), transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4, toneMapped: false }) };
}

export class CarModel {
  constructor(prep, scheme, opt = {}) {
    const C = common(), S = THREE.MeshStandardMaterial; this.root = new THREE.Group(); this.tilt = new THREE.Group(); this.root.add(this.tilt); this.wheels = []; const geo = this.geo = { ax: 1.36, trk: .845, rf: .345, rr: .358, nose: 2.25, half: .93, lean: 1, dx: 0, ...(opt.geo || {}) };
    this.tail = new S({ color: 0x5a0004, emissive: 0xff0a05, emissiveIntensity: .7, roughness: .25 });
    const P = opt.hero ? THREE.MeshPhysicalMaterial : THREE.MeshPhysicalMaterial; this.paint = new P({ map: livery(scheme, opt.size || 1024, opt.style || 0, opt.kind, opt.key), metalness: .22, roughness: .42, clearcoat: 1, clearcoatRoughness: .035, envMapIntensity: 1.12 });
    const M = { ...C, tail: this.tail, paint: this.paint }; if (geo.bike || prep.body.suita) { this.suit = [scheme.a, scheme.b].map(h => new S({ color: h, roughness: .46, envMapIntensity: .9 })); M.suita = this.suit[0]; M.suitb = this.suit[1]; }
    this.leanG = geo.bike ? new THREE.Group() : this.root; if (geo.bike) { this.root.add(this.leanG); this.leanG.add(this.tilt); this.lean = this.leanV = 0; } // bikes tip over as a whole, their shadow patch stays on the road
    const mk = (parts, par, low) => { for (const k in parts) { const m = new THREE.Mesh(parts[k], M[k]); m.castShadow = k != 'led' && k != 'clear'; m.receiveShadow = true; par.add(m); } };
    this.hi = new THREE.Group(); this.lo = new THREE.Group(); mk(prep.body, this.hi); mk(prep.body_lod, this.lo); this.tilt.add(this.hi, this.lo); this.hi.position.x = this.lo.position.x = geo.dx; if (opt.kind == 'auto') { this.sign = signs(scheme); for (const [w, h, y, v] of [[1.02, .15, .955, 0], [.42, .14, .76, .5]]) { const p = new THREE.PlaneGeometry(w, h), u = p.attributes.uv; for (let i = 0; i < 4; i++) u.setY(i, v + u.getY(i) * .5); const m = new THREE.Mesh(p, new S({ map: this.sign, roughness: .5, emissive: 0xffffff, emissiveMap: this.sign, emissiveIntensity: .12 })); m.rotation.y = -Math.PI / 2; m.position.set(-1.342 + geo.dx, y, 0); this.tilt.add(m); } }
    for (let k = 0; k < 4; k++) {
      if (geo.tri && k == 1 || geo.bike && k % 2) continue; // three-wheelers have a single front wheel in the middle, bikes one at each end
      const front = k < 2, left = k % 2 == 0, st = new THREE.Group(), fl = new THREE.Group(), sp = new THREE.Group(), hi = new THREE.Group(), lo = new THREE.Group(); st.position.set(front ? geo.ax : -geo.ax, front ? geo.rf : geo.rr, geo.bike || geo.tri && front ? 0 : (left ? -1 : 1) * (front && geo.trf || geo.trk)); fl.rotation.y = left ? 0 : Math.PI; mk(prep[front ? 'wheelF' : 'wheelR'], hi); mk(prep[front ? 'wheelF_lod' : 'wheelR_lod'], lo); sp.add(hi, lo); fl.add(sp); const cal = new THREE.Group(); if (prep.caliper) mk(prep.caliper, cal); fl.add(cal); st.add(fl); this.leanG.add(st); this.wheels.push({ st, sp, hi, lo, cal, front, s: left ? -1 : 1, y: st.position.y });
    }
    if (geo.bike) { const part = (n, x, y) => { const p = new THREE.Group(), a = new THREE.Group(), b = new THREE.Group(); mk(prep[n], a); mk(prep[n + '_lod'], b); a.position.set(-x, -y, 0); b.position.set(-x, -y, 0); p.add(a, b); return [p, a, b]; }; this.fork = part('fork', geo.ax, geo.rf); this.wheels[0].st.add(this.fork[0]); this.rider = part('rider', -.2, .8); this.rider[0].position.set(-.2, .8, 0); this.tilt.add(this.rider[0]); }
    const b = new THREE.Mesh(new THREE.PlaneGeometry(geo.nose * 2.44, geo.half * 2.96).rotateX(-Math.PI / 2), C.blob); b.position.y = .025; b.renderOrder = 1; this.root.add(b); this.lod(true); this.p = 0; this.q = 0; this.pv = 0; this.qv = 0; this.hv = 0; this.hh = 0;
  }
  dispose() { if (this.sign) this.sign.dispose(); if (this.suit) this.suit.forEach(m => m.dispose()); this.paint.map.dispose(); this.paint.dispose(); this.tail.dispose(); this.root.removeFromParent(); }
  setScheme(sc, size, style) { this.paint.map.dispose(); this.paint.map = livery(sc, size, style); }
  lod(h) { if (this.isHi === h) return; this.isHi = h; this.hi.visible = h; this.lo.visible = !h; for (const w of this.wheels) { w.hi.visible = h; w.lo.visible = !h; w.cal.visible = h; } for (const p of [this.fork, this.rider]) if (p) { p[1].visible = h; p[2].visible = !h; } }
  sync(o, dt, ay = 0) { // o: CarSim or Rival
    this.root.position.set(o.x, o.z, -o.y); this.root.rotation.set(0, o.h, 0, 'YXZ'); this.root.rotateZ(Math.atan(o.grade || 0)); this.root.rotateX(Math.atan(o.bank || 0));
    // sprung body
    const tp = Math.max(-.035, Math.min(.03, -(o.ax || 0) * .0024)), tr = Math.max(-.045, Math.min(.045, ay * .0024)) * this.geo.lean; const k = 78, d = 12.5; if (dt > 0) { const n = Math.min(3, Math.ceil(dt / .012)), h = Math.min(dt, .04) / n; for (let i = 0; i < n; i++) { this.pv += ((tp - this.p) * k - this.pv * d) * h; this.p += this.pv * h; this.qv += ((tr - this.q) * k - this.qv * d) * h; this.q += this.qv * h; const by = o.bump ? (Math.random() - .5) * o.bump * Math.min(1, Math.abs(o.vx || 0) / 25) * .10 : 0; this.hv += ((by - this.hh) * 420 - this.hv * 24) * h; this.hh += this.hv * h; } }
    this.tilt.rotation.set(this.q, 0, -this.p); this.tilt.position.y = this.hh - .004 + (this.geo.shake && dt > 0 ? (Math.random() - .5) * .007 : 0);
    if (this.geo.bike) { // lean: enough to balance the corner, reached smoothly; the rider hangs off to the inside
      const v = Math.abs(o.vx === undefined ? o.v || 0 : o.vx), want = Math.max(-1.0, Math.min(1.0, Math.atan(ay / 9.81) * 1.02)) * Math.min(1, v / 7 || (v ? 0 : 1)); if (dt > 0) { const n = Math.min(4, Math.ceil(dt / .012)), h = Math.min(dt, .05) / n; for (let i = 0; i < n; i++) { this.leanV += ((want - this.lean) * 95 - this.leanV * 18.5) * h; this.lean += this.leanV * h; } }
      const a = this.lean, R = this.rider[0]; this.leanG.rotation.x = -a; this.leanG.position.y = .085 * (1 - Math.cos(a)); this.tilt.rotation.x = 0; this.tilt.rotation.z = -this.p * .9; R.position.z = -Math.sin(a) * .17; R.rotation.x = -a * .26; R.position.y = .8 - Math.abs(a) * .03; R.rotation.z = o.brk > .1 && o.brk ? (R.rotation.z + (.10 - R.rotation.z) * Math.min(1, dt * 6)) : R.rotation.z * (1 - Math.min(1, dt * 6)); }
    this.wheels.forEach((w, i) => { if (w.front) w.st.rotation.y = this.geo.bike ? o.steer * .55 : o.steer; w.sp.rotation.z = (w.s * o.spin) % 6.28318; w.st.position.y = w.y + this.hh * .25; });
    this.tail.emissiveIntensity = o.brk > .1 ? 7 : .7;
  }
}
