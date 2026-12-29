// World: sky, lighting, circuit, scenery. Models come from Blender (assets/*.glb).
import * as THREE from 'three';

// turn quantised attributes back into floats so geometry can be merged or baked
export function toFloat(g) {
  for (const k of Object.keys(g.attributes)) { const a = g.attributes[k], s = a.itemSize, f = new Float32Array(a.count * s); for (let i = 0; i < a.count; i++) for (let j = 0; j < s; j++) f[i * s + j] = a.getComponent(i, j); g.setAttribute(k, new THREE.BufferAttribute(f, s)); } return g;
}
export const now = { india: false }; // which theme is showing
export const SPONSORS = ['VENTO OIL', 'Kaltra Tyres', 'NORDHAUS', 'Lumeo', 'Altura Air', 'PISTA 33', 'Ferrovia', 'Quill & Co', 'Halden Tools', 'ORBITEL', 'Sorella Caffè', 'Tarn Watches', 'MONTE VENTO GP'];

export function makeTrack(J) {
  const n = J.n, T = { ...J };
  T.nx = new Float32Array(n); T.ny = new Float32Array(n); T.h = new Float32Array(n); T.grade = new Float32Array(n); T.k = new Float32Array(n);
  for (let i = 0; i < n; i++) {
    const a = (i + n - 1) % n, b = (i + 1) % n, dx = J.x[b] - J.x[a], dy = J.y[b] - J.y[a], l = Math.hypot(dx, dy);
    T.nx[i] = -dy / l; T.ny[i] = dx / l; T.h[i] = Math.atan2(dy, dx); T.grade[i] = (J.z[b] - J.z[a]) / l;
  }
  for (let i = 0; i < n; i++) { const d = T.h[(i + 1) % n] - T.h[(i + n - 1) % n]; T.k[i] = Math.atan2(Math.sin(d), Math.cos(d)) / (2 * J.ds); }
  T.kl_ = Float32Array.from(J.kerbL, c => +c); T.kr_ = Float32Array.from(J.kerbR, c => +c);
  // nearest point on the centre line, searched around a hint
  T.locate = (x, y, hint, out) => {
    let best = 1e9, bi = 0;
    if (hint < 0) { for (let i = 0; i < n; i++) { const d = (J.x[i] - x) ** 2 + (J.y[i] - y) ** 2; if (d < best) { best = d; bi = i; } } }
    else for (let k = -14; k <= 14; k++) { const i = (hint + k + n) % n, d = (J.x[i] - x) ** 2 + (J.y[i] - y) ** 2; if (d < best) { best = d; bi = i; } }
    const tx = T.ny[bi], ty = -T.nx[bi], ex = x - J.x[bi], ey = y - J.y[bi];
    let f = (ex * tx + ey * ty) / J.ds; let i = bi; if (f < 0) { i = (bi + n - 1) % n; f += 1; } f = Math.max(0, Math.min(1, f));
    const j = (i + 1) % n, cx = J.x[i] + (J.x[j] - J.x[i]) * f, cy = J.y[i] + (J.y[j] - J.y[i]) * f;
    const nx = T.nx[i] + (T.nx[j] - T.nx[i]) * f, ny = T.ny[i] + (T.ny[j] - T.ny[i]) * f;
    out.i = i; out.f = f; out.near = bi; out.s = (i + f) * J.ds; out.d = (x - cx) * nx + (y - cy) * ny; out.nx = nx; out.ny = ny; return out;
  };
  const mix = (a, i, f) => a[i] + (a[(i + 1) % n] - a[i]) * f; T.mix = mix;
  T.surfZ = (i, f, d) => {
    const hw = J.hw, a = Math.abs(d), dd = Math.max(-hw - 1.5, Math.min(hw + 1.5, d));
    let z = mix(J.z, i, f) + mix(J.bank, i, f) * dd - .018 * Math.max(a - hw - 1.5, 0);
    if (a > hw && a < hw + 1.3 && (d > 0 ? T.kl_ : T.kr_)[i]) z += .05 * Math.min(1, (a - hw) / .35);
    return z;
  };
  T.surface = (i, d) => { // 0 road 1 kerb 2 grass 3 gravel
    const a = Math.abs(d); if (a <= J.hw + .1) return 0; 
    if (a < J.hw + 1.3 && (d > 0 ? T.kl_ : T.kr_)[i]) return 1;
    if (T.pit[i] > .5 || J.map == 'porto') return 0;
    return (d > 0 ? J.gl : J.gr)[i] > .5 && a > J.hw + 2.6 ? 3 : 2;
  };
  T.dh = (i, f) => { let a = T.h[(i + 1) % n] - T.h[i]; a = Math.atan2(Math.sin(a), Math.cos(a)); return T.h[i] + a * f; };
  T.pos = (s, d, o) => { s = ((s % J.L) + J.L) % J.L; const q = s / J.ds, i = Math.floor(q) % n, f = q - Math.floor(q); o.x = mix(J.x, i, f) + mix(T.nx, i, f) * d; o.y = mix(J.y, i, f) + mix(T.ny, i, f) * d; o.i = i; o.f = f; return o; };
  return T;
}

// ---------- look of each map
const C3 = (r, g, b) => new THREE.Color(r, g, b);
export const THEMES = {
  monte: { ground: [.075, .09, .045], fog: [.46, .60, .80, .00036], sun: [1, .90, .74, 6.6], env: 1.12, expo: .92, kerb: [[.72, .72, .70], [.55, .022, .02]], disc: [1, .86, .62], g: 0, surf: { mu: .66, drag: 1.2 }, dust: [.30, .27, .16, .26] },
  mesa: { ground: [.30, .17, .09], fog: [.80, .46, .26, .00062], sun: [1, .62, .32, 7.4], env: 1.0, expo: .90, kerb: [[.74, .68, .58], [.62, .16, .03]], disc: [1, .62, .28], g: 1, surf: { mu: .62, drag: 2.0 }, dust: [.66, .42, .24, .46] },
  porto: { ground: [.03, .035, .05], fog: [.045, .050, .085, .0011], sun: [.80, .88, 1, 1.5], env: 1.0, expo: 1.18, kerb: [[.70, .72, .74], [.02, .30, .42]], disc: [0, 0, 0], g: 2, night: true, surf: { mu: .96, drag: .15 }, dust: [.4, .4, .4, .1] },
  fjell: { ground: [.72, .76, .84], fog: [.80, .72, .78, .00085], sun: [1, .78, .60, 5.6], env: 1.05, expo: .90, kerb: [[.75, .77, .80], [.03, .14, .42]], disc: [1, .74, .52], g: 3, surf: { mu: .58, drag: 1.7 }, dust: [.92, .94, .98, .50] },
  isla: { ground: [.06, .16, .19], fog: [.62, .76, .86, .00042], sun: [1, .93, .80, 6.8], env: 1.10, expo: .90, kerb: [[.74, .74, .70], [.01, .34, .40]], disc: [1, .92, .78], g: 0, v: 1, at: [-60, 38], sea: 1, surf: { mu: .66, drag: 1.2 }, dust: [.62, .54, .40, .34] },
  kaede: { ground: [.09, .075, .045], fog: [.72, .66, .58, .00046], sun: [1, .84, .62, 6.8], env: 1.08, expo: .94, kerb: [[.74, .72, .68], [.48, .05, .02]], disc: [1, .82, .54], g: 0, v: 2, rot: 118, at: [145, 31], surf: { mu: .66, drag: 1.2 }, dust: [.36, .24, .13, .30] },
  ring: { ground: [.08, .11, .08], fog: [.64, .73, .82, .00040], sun: [1, .93, .82, 6.6], env: 1.08, expo: .90, kerb: [[.76, .76, .76], [.02, .10, .50]], disc: [1, .92, .78], g: 0, v: 3, at: [-60, 38], surf: { mu: .68, drag: 1.1 }, dust: [.34, .30, .20, .24] },
};

// ---------- time of day and rain: each map has its own usual light, and every other one is built from it here
export const NATIVE = { monte: 'day', mesa: 'sunset', porto: 'night', fjell: 'sunset', isla: 'day', kaede: 'day', ring: 'day' }, TIMES = ['day', 'sunset', 'night'];
const DAY = { monte: 'sky.jpg', mesa: 'sky_mesa_day.jpg', fjell: 'sky_fjell_day.jpg', porto: 'sky_porto_day.jpg', isla: 'sky_porto_day.jpg', kaede: 'sky.jpg', ring: 'sky_porto_day.jpg' }, LOW = { monte: 'sky_monte_sunset.jpg', mesa: 'mesa_sky.jpg', fjell: 'fjell_sky.jpg', porto: 'sky_porto_sunset.jpg', isla: 'sky_porto_sunset.jpg', kaede: 'sky_monte_sunset.jpg', ring: 'sky_porto_sunset.jpg' }; // the newer maps share these pictures; makeSky turns them or puts the sea on the horizon
export const skyFile = (id, tod) => tod == 'day' ? DAY[id] : tod == 'sunset' ? LOW[id] : id == 'porto' ? 'porto_sky.jpg' : DAY[id];
const MOON = { fog: [.030, .040, .072, .00075], sun: [.60, .74, 1, 1.25], env: 1.1, expo: 1.22, disc: [.95, 1, 1.1], night: true, grade: 1 };
const ALT = {
  monte: { sunset: { at: [145, 9], fog: [.84, .56, .44, .00046], sun: [1, .56, .30, 7.4], env: 1.45, expo: 1.02, disc: [1, .56, .26] }, night: { ...MOON, ground: [.006, .008, .010] } },
  mesa: { day: { at: [168, 44], fog: [.72, .76, .82, .00042], sun: [1, .92, .80, 6.6], env: 1.05, expo: .86, disc: [1, .92, .78] }, night: { ...MOON, at: [168, 44], ground: [.014, .012, .016] } },
  porto: { day: { at: [-60, 38], ground: [.09, .15, .18], fog: [.62, .72, .84, .00055], sun: [1, .93, .82, 6.2], env: 1.05, expo: .88, disc: [1, .92, .78], night: false }, sunset: { at: [-60, 7], ground: [.18, .11, .11], fog: [.78, .48, .40, .00070], sun: [1, .58, .34, 6.0], env: 1.0, expo: .95, disc: [1, .56, .26], night: false } },
  fjell: { day: { at: [200, 27], fog: [.70, .80, .92, .00060], sun: [1, .94, .84, 6.0], env: 1.0, expo: .82, disc: [1, .92, .78] }, night: { ...MOON, at: [200, 27], ground: [.040, .048, .070], fog: [.050, .062, .100, .00085] } },
  isla: { sunset: { at: [-60, 7], ground: [.20, .13, .13], fog: [.86, .56, .44, .00050], sun: [1, .58, .34, 6.8], env: 1.25, expo: 1.0, disc: [1, .56, .26] }, night: { ...MOON, at: [-60, 38], ground: [.006, .012, .020] } },
  kaede: { sunset: { at: [145, 9], fog: [.84, .54, .40, .00050], sun: [1, .54, .28, 7.4], env: 1.45, expo: 1.02, disc: [1, .56, .26] }, night: { ...MOON, at: [145, 31], ground: [.008, .008, .009] } },
  ring: { sunset: { at: [-60, 7], ground: [.12, .09, .09], fog: [.74, .52, .46, .00038], sun: [1, .66, .42, 8.2], env: 1.12, expo: 1.06, disc: [1, .58, .28] }, night: { ...MOON, at: [-60, 38], ground: [.010, .010, .014], env: 1.3, expo: 1.3 } } };
export function themeFor(id, tod, rain) {
  const t = { ...THEMES[id], ...(tod == NATIVE[id] ? {} : ALT[id][tod]) }; t.tod = tod; t.rain = !!rain; t.grade = t.grade || 0; t.grey = [0, 0, 0]; if (t.at) { const [a, e] = [t.at[0] + (t.rot || 0), t.at[1]].map(v => v * Math.PI / 180); t.dir = [Math.cos(e) * Math.cos(a), Math.cos(e) * Math.sin(a), Math.sin(e)]; }
  if (rain) { const g = t.grey = tod == 'night' ? (id == 'porto' ? [.060, .054, .070] : [.034, .040, .056]) : tod == 'sunset' ? [.42, .34, .35] : [.42, .46, .51], S = id == 'fjell'; t.fog = [...g.map(v => v * (S ? 1.12 : .92)), tod == 'night' ? .0016 : S ? .0030 : .0020]; t.sun = [.86, .92, 1, tod == 'night' ? .5 : 1.1]; t.env = t.env * (tod == 'night' ? 1.15 : 1.25); t.expo *= 1.06; }
  return t;
}

// ---------- canvas textures
function bannerAtlas(title) {
  const c = document.createElement('canvas'); c.width = 2048; c.height = 1024; const g = c.getContext('2d');
  const st = [['#0f1115', '#ffffff'], ['#e8c600', '#111'], ['#ffffff', '#0a2a66'], ['#0b6e4f', '#fff'], ['#0a3a8c', '#fff'], ['#c8161d', '#fff'], ['#f2f2f0', '#b3131a'], ['#2b2e34', '#e9e4d6'], ['#d8600a', '#fff'], ['#0d1b33', '#7fd0ff'], ['#efe6d2', '#5b2a12'], ['#111', '#d9c48b'], ['#c8161d', '#fff']];
  g.textAlign = 'center'; g.textBaseline = 'middle';
  for (let k = 0; k < 13; k++) {
    const x = (k % 2) * 1024, y = (k >> 1) * 128; g.fillStyle = st[k][0]; g.fillRect(x, y, 1024, 128); g.fillStyle = st[k][1];
    g.globalAlpha = .9; g.fillRect(x + 26, y + 18, 14, 92); g.fillRect(x + 48, y + 18, 5, 92); g.fillRect(x + 984, y + 18, 14, 92); g.fillRect(x + 971, y + 18, 5, 92); g.globalAlpha = 1;
    g.font = `${k % 3 == 1 ? 'italic ' : ''}800 92px "Saira Semi Condensed", "Baloo 2", Arial Narrow, sans-serif`; g.fillText(k == 12 && title ? title.toUpperCase() + ' GP' : SPONSORS[k], x + 512, y + 68, 860);
  }
  g.fillStyle = '#fff'; g.fillRect(0, 896, 1024, 128); g.fillStyle = '#111'; g.font = '800 104px "Saira Semi Condensed", "Baloo 2", Arial Narrow, sans-serif';
  ['150', '100', '50', ''].forEach((t, k) => g.fillText(t, 128 + k * 256, 966));
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.flipY = false; t.anisotropy = 8; return t;
}
function fenceTex() {
  const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d'); g.strokeStyle = 'rgba(150,156,160,.95)'; g.lineWidth = 3;
  for (let i = -4; i < 9; i++) { g.beginPath(); g.moveTo(i * 32, 0); g.lineTo(i * 32 + 128, 128); g.moveTo(i * 32 + 128, 0); g.lineTo(i * 32, 128); g.stroke(); }
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(1.6, 1.6); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}
const NOISE = `
float h21(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y);}
float fb(vec2 p){return vn(p)*.55+vn(p*2.7+7.)*.3+vn(p*6.1+3.)*.15;}`;

let RAIN = false, NIGHT = false; // set while a night map is being built: adds pools of lamp light along the road
function patch(m, uniforms, vert, frag, id) {
  const night = NIGHT, rain = RAIN; if (rain) frag += id == 'road' ? 'float pud_=smoothstep(.47,.64,fb(vM*vec2(.30,.06)+5.)); diffuseColor.rgb*=.60-.16*pud_; rMul*=mix(.42,.09,pud_); WP=mix(.35,.94,pud_);' : 'diffuseColor.rgb*=.66; rMul*=.62;'; m.onBeforeCompile = s => {
    Object.assign(s.uniforms, uniforms);
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec2 vM; varying vec3 vC, vW; attribute vec4 color;').replace('#include <begin_vertex>', '#include <begin_vertex>\n vM=uv; vC=color.rgb; vW=(modelMatrix*vec4(position,1.)).xyz;' + (vert || ''));
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec2 vM; varying vec3 vC, vW; float LAMP=0., WP=0.;' + Object.keys(uniforms).map(k => `uniform ${uniforms[k].t} ${k};`).join('') + NOISE)
      .replace('#include <map_fragment>', frag).replace('#include <roughnessmap_fragment>', 'float roughnessFactor=clamp(roughness*rMul,0.04,1.);'); if (rain) s.fragmentShader = s.fragmentShader.replace('#include <normal_fragment_maps>', 'vec3 nB_=normal;\n#include <normal_fragment_maps>\nnormal=normalize(mix(normal,nB_,WP));');
    if (night) s.fragmentShader = s.fragmentShader.replace('#include <emissivemap_fragment>', id == 'road' ? 'float L0=1.-vM.y, L1=mod(L0,60.); vec2 e0=vec2(min(L1,60.-L1)/9.,(vM.x-4.6)/4.2), e1=vec2((L1-30.)/9.,(vM.x+4.6)/4.2); totalEmissiveRadiance+=diffuseColor.rgb*(vec3(1.,.80,.55)*(.55+2.6*(exp(-dot(e0,e0))+exp(-dot(e1,e1)))));' : 'totalEmissiveRadiance+=diffuseColor.rgb*vec3(1.,.82,.60)*LAMP*1.3;');
  };
  m.customProgramCacheKey = () => 'p' + id + night + rain;
}

export function makeSky(tex, sun, th = THEMES.monte) {
  const mat = new THREE.ShaderMaterial({
    side: THREE.BackSide, depthWrite: false, depthTest: false, fog: false,
    uniforms: { t: { value: tex }, sun: { value: sun }, disc: { value: 1 }, gnd: { value: C3(...th.ground) }, dc: { value: C3(...th.disc) }, N: { value: th.grade || 0 }, R: { value: th.rain ? 1 : 0 }, gy: { value: C3(...(th.grey || [0, 0, 0])) }, rot: { value: (th.rot || 0) / 360 }, sea: { value: th.sea ? 1 : 0 }, hz: { value: C3(...th.fog.slice(0, 3)) } },
    vertexShader: 'varying vec3 d; void main(){ d=position; vec4 p=projectionMatrix*mat4(mat3(modelViewMatrix))*vec4(position,1.); gl_Position=p.xyww; }',
    fragmentShader: `varying vec3 d; uniform sampler2D t; uniform vec3 sun, gnd, dc, gy, hz; uniform float disc, N, R, rot, sea; ${NOISE}
    void main(){ vec3 q=normalize(d); float v=.5-asin(clamp(q.y,-1.,1.))/3.14159265; float u=atan(q.z,q.x)/6.2831853+.5+rot; float v0=v; if(sea>.5&&v>.425) v=.425-(v-.425)*.55;
      vec3 c=texture2D(t,vec2(u,1.-min(v,.508)/.515)).rgb; c=4.*c*c; float el=q.y; if(sea>.5) c=mix(c,hz,smoothstep(.435,.5,v0)*.80); v=v0;
      if(N>.5){ float blue=smoothstep(1.35,2.1,c.b/max(.02,c.r))*smoothstep(.05,.22,el); float lm=dot(c,vec3(.2,.7,.1)); c=mix(vec3(lm),c,.55)*vec3(.044,.054,.082); vec2 g=vec2(atan(q.z,q.x)*90.*(1.-.55*el),asin(el)*90.), id=floor(g), f=fract(g)-.5; float r=h21(id+3.1), r2=h21(id+17.7); vec2 o=(vec2(r2,h21(id+8.3))-.5)*.6; c+=blue*step(.80,r)*(.15+1.5*pow(r2,6.))*smoothstep(.10,.02,length(f-o))*vec3(.85,.93,1.1); }
      if(R>.5){ vec2 p=q.xz/(max(el,0.)+.16); float cl=fb(p*1.1+3.)*.7+fb(p*2.9)*.3; vec3 grey=gy*(.62+.85*cl)*mix(1.12,.80,smoothstep(0.,.8,el)); c=mix(c*.55+gy*.30,grey,mix(.55,.97,smoothstep(.06,.26,el))); }
      c=mix(c,gnd,smoothstep(.505,.53,v));
      float s=max(dot(q,sun),0.); if(N>.5) c+=disc*(1.-R)*dc*(smoothstep(.99962,.99972,s)*2.2*(.75+.35*fb(q.xy*160.))+pow(s,260.)*.10+pow(s,24.)*.02); else c+=disc*(1.-R)*dc*(smoothstep(.99985,.99995,s)*60.+pow(s,900.)*2.2+pow(s,60.)*.22+pow(s,8.)*.05);
      gl_FragColor=vec4(c,1.); }` });
  const m = new THREE.Mesh(new THREE.SphereGeometry(1, 48, 32), mat); m.frustumCulled = false; m.renderOrder = -10; return m;
}

function rainField(scene, q, th, time) { // streaks of rain in a box around the camera; they lean with the speed of the car
  const N = Math.round(q.snow * 1.7), p = new Float32Array(N * 12), c = new Float32Array(N * 8), ix = new Uint32Array(N * 6); for (let i = 0; i < N; i++) { const a = [Math.random(), Math.random(), Math.random()]; for (let k = 0; k < 4; k++) { p.set(a, i * 12 + k * 3); c.set([k & 1, k >> 1], i * 8 + k * 2); } ix.set([i * 4, i * 4 + 1, i * 4 + 2, i * 4 + 2, i * 4 + 1, i * 4 + 3], i * 6); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(p, 3)); g.setAttribute('k', new THREE.BufferAttribute(c, 2)); g.setIndex(new THREE.BufferAttribute(ix, 1));
  const u = { t: time, c: { value: new THREE.Vector3() }, cv: { value: new THREE.Vector3() }, col: { value: new THREE.Vector4(...(th.night ? [.34, .37, .46] : [.80, .85, .92]), th.night ? .30 : .26) } }, m = new THREE.Mesh(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, uniforms: u, vertexShader: `uniform float t; uniform vec3 c, cv; attribute vec2 k; varying float a; varying vec2 w;
    void main(){ vec3 B=vec3(26.,14.,26.); vec3 V=vec3(1.6,-10.5-2.*position.x,.9); vec3 q=mod(position*B+V*t-c,B)-B*.5; vec3 r=V-cv; float ln=length(r); vec3 e=q+r*min(.050,1.1/ln)*k.y; vec3 s=normalize(cross(r,q)+1e-4); float ds=length(q); e+=s*(k.x-.5)*(.007+.0011*ds); a=smoothstep(.7,2.2,ds)*(1.-smoothstep(9.,13.,ds)); w=k; gl_Position=projectionMatrix*viewMatrix*vec4(c+e,1.); }`, fragmentShader: 'uniform vec4 col; varying float a; varying vec2 w; void main(){ gl_FragColor=vec4(col.rgb,col.a*a*(1.-abs(w.x*2.-1.))*sin(w.y*3.1416)); }' })); m.frustumCulled = false; m.renderOrder = 6; scene.add(m);
  const L = new THREE.Vector3(), v = new THREE.Vector3(); let has = 0; return (dt, cam) => { if (has && dt > 0) { v.copy(cam.position).sub(L).divideScalar(dt); if (v.length() > 110) v.set(0, 0, 0); u.cv.value.lerp(v, Math.min(1, dt * 8)); } has = 1; L.copy(cam.position); u.c.value.copy(L); };
}

export function buildWorld({ scene, J, T, gltf, treesGltf, floraGltf, tex, q, time, aniso, theme: th, map, title, india }) {
  const SNOW = map == 'fjell', MESA = map == 'mesa', CITY = map == 'porto', LIT = CITY && !!th.night, DUSK = CITY && th.tod == 'sunset', flora = J.flora || ['spruce', 'broad'];
  const rep = (t, srgb) => { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.anisotropy = aniso; t.needsUpdate = true; return t; };
  rep(tex.asphalt, 1); rep(tex.grass, 1); rep(tex.gravel, 1); rep(tex.asphalt_n); rep(tex.grass_n); rep(tex.gravel_n); rep(tex.bark, 1);
  tex.asphalt_n.repeat.set(1 / 3, 1 / 3); tex.grass_n.repeat.set(1 / 4, 1 / 4);
  NIGHT = !!th.night; RAIN = !!th.rain && !SNOW; const mats = {}, S = THREE.MeshStandardMaterial, U = v => ({ value: v, t: v && v.isTexture ? 'sampler2D' : 'float' });
  // --- road
  mats.road = new S({ roughness: .86, normalMap: tex.asphalt_n, normalScale: new THREE.Vector2(.55, .55) });
  patch(mats.road, { tA: U(tex.asphalt), sf: U(J.sf * J.ds), hw: U(J.hw), G: U(th.g) }, '', `
    float d=vM.x, s=1.-vM.y; float rMul=1.; vec2 w=fwidth(vM);
    vec3 a=texture2D(tA,vM/3.).rgb; vec3 a2=texture2D(tA,vM/11.3+.37).rgb; vec3 col=a*(.62+a2*11.);
    float big=fb(vM*vec2(.23,.035)); col*=.80+.42*big;
    float streak=fb(vec2(d*3.1,s*.02)); col*=.90+.2*streak;
    float rub=vC.r*smoothstep(.15,.75,vC.r*.7+streak*.55); col=mix(col,vec3(.017,.017,.018),rub*.62); rMul-=rub*.22;
    float seam=1.-smoothstep(.01,.03+w.x,abs(d-.12-.04*sin(s*.7))); col*=1.-.35*seam;
    float patchy=step(.80,vn(vec2(floor(s/23.),floor((d+20.)/6.6))*1.7)); col*=1.-patchy*.16;
    float e=abs(d); float ln=smoothstep(hw-.36-w.x,hw-.36,e)-smoothstep(hw-.19,hw-.19+w.x,e);
    float wear=smoothstep(.12,.45,fb(vM*vec2(5.,2.))); vec3 paint=vec3(.66,.66,.64)*(.75+.25*wear)*(G>1.5&&G<2.5?${LIT ? '.5' : '.8'}:1.); col=mix(col,paint,ln*(.62+.38*wear)); rMul-=ln*.25;
    float ds=s-sf; float ck=step(abs(ds),.8)*step(e,hw-.4); float cc=mod(floor((ds+.8)/.4)+floor((d+10.)/.4),2.); col=mix(col,mix(vec3(.03),paint,cc),ck*.92);
    col*=smoothstep(hw+.6,hw-.9,e)*.18+.82;
    if(G>.5&&G<1.5){ float sd=smoothstep(.52,.80,fb(vM*vec2(.35,.06))+.22*smoothstep(2.,hw,e)); col=mix(col,vec3(.30,.155,.075),sd*.55*(1.-rub)); rMul+=sd*.2; }
    if(G>1.5&&G<2.5){ float wet=${LIT ? '1.' : '0.'}*smoothstep(.44,.60,fb(vM*vec2(.30,.05)+9.)); rMul*=1.-.62*wet; col*=1.-.30*wet; col*=1.15; }
    if(G>2.5){ float sn=smoothstep(${th.rain ? '.34,.66' : '.50,.78'},fb(vM*vec2(.9,.12)+3.)*.75+.42*smoothstep(hw-2.6,hw+.1,e)-.30*vC.r); col=mix(col,vec3(.74,.78,.86),sn*.85); rMul=mix(rMul,1.,sn); }
    if(G>.5) col*=G>2.5?1.55:1.3; diffuseColor.rgb=col; LAMP=1.0;`, 'road');
  // --- ground shared code
  const gU = { V: U(th.v || 0), tG: U(tex.grass), tR: U(tex.gravel), tA: U(tex.asphalt), G: U(th.g) };
  const grass = `vec3 g1=texture2D(tG,vM/4.).rgb; vec3 g2=texture2D(tG,vM/13.7+.31).rgb; float m1=fb(vM/42.), m2=fb(vM/9.+4.);
    vec3 grassC=mix(g1,g2,.42)*(.72+.62*m1); grassC=mix(grassC,grassC*vec3(1.45,1.2,.72),smoothstep(.42,.75,m2)*.55); float rMul=1.;
    if(V>.5&&V<1.5){ grassC*=vec3(.92,1.12,.80); float ds_=vW.y+(m2-.5)*1.1, sd_=smoothstep(-1.25,-2.0,ds_); vec3 bs_=mix(vec3(.52,.41,.27),vec3(.66,.55,.38),m1)*(.92+.16*fb(vM/2.)); bs_*=mix(1.,.52,smoothstep(-2.75,-3.15,ds_)); grassC=mix(grassC,bs_,sd_); }
    if(V>1.5&&V<2.5){ float lf_=vn(vM*3.1)*.6+vn(vM*7.3)*.4, k_=smoothstep(.40,.72,m2*.7+lf_*.45); grassC*=vec3(1.35,1.02,.72); vec3 lc_=mix(vec3(.30,.060,.012),vec3(.42,.20,.025),vn(vM*5.7+9.)); grassC=mix(grassC,lc_*(.5+.9*lf_),k_*.72); }
    if(V>2.5) grassC*=vec3(1.05,1.25,.92);
    if(G>.5&&G<1.5){ float glm=dot(texture2D(tR,vM/5.).rgb,vec3(.4)); float rp=sin(vM.x*2.6+vM.y*1.1+fb(vM/5.)*9.); vec3 sand=mix(vec3(.36,.185,.090),vec3(.50,.285,.150),m1)*(.86+.10*rp*smoothstep(.35,.7,m2)+.35*(glm-.14)); grassC=mix(sand,grassC*vec3(1.2,.95,.6),smoothstep(.66,.80,m2)*.35); }
    if(G>1.5&&G<2.5){ vec2 tl=abs(fract(vM/1.5)-.5); float jn=smoothstep(.475,.495,max(tl.x,tl.y)); grassC=texture2D(tA,vM/2.4).rgb*2.1*vec3(.95,1.,1.08)*(1.-.45*jn)*(.8+.4*m1); }
    if(G>2.5){ float tr_=vn(vM*vec2(1.1,1.1))*.5+vn(vM*4.)*.25; grassC=mix(vec3(.66,.72,.84),vec3(.90,.92,.96),clamp(m1*1.1+tr_*.35-.05,0.,1.)); grassC=mix(grassC,g1*vec3(1.1,.95,.8),smoothstep(.70,.82,m2+.1*tr_)*.55); rMul=.85; }`;
  mats.verge = new S({ roughness: 1, normalMap: tex.grass_n, normalScale: new THREE.Vector2(.7, .7) });
  patch(mats.verge, gU, '', grass + `
    float stripe=sin(vM.x*.62+vM.y*.35); if(G<.5) grassC*=1.+.10*smoothstep(-.25,.25,stripe)-.05;
    vec3 gr=texture2D(tR,vM/3.).rgb*(.8+.45*fb(vM/6.)); gr*=.86+.2*sin(vM.x*2.2+sin(vM.y*.4)*1.4+vM.y*1.3)*.6;
    vec3 as=texture2D(tA,vM/3.).rgb*(1.05+.7*fb(vM/8.)); float nz=fb(vM*1.3)-.5; if(G>2.5) gr=mix(gr,grassC,.55+.4*nz); if(G>.5&&G<1.5) gr*=vec3(1.35,.95,.70);
    float kg=smoothstep(.42,.58,vC.r+nz*.45), ka=smoothstep(.40,.60,vC.g+nz*.25);
    vec3 col=mix(grassC,gr,kg); col=mix(col,mix(G>2.5?vec3(.6,.64,.72):G>.5?vec3(.24,.14,.08):vec3(.10,.085,.055),(G>1.5&&G<2.5)?grassC:as,smoothstep(.5,.9,vC.g)),ka); diffuseColor.rgb=col; LAMP=G>2.5?.2:.5;`, 'verge');
  mats.terrain = new S({ roughness: 1, normalMap: tex.grass_n, normalScale: new THREE.Vector2(.6, .6) });
  patch(mats.terrain, gU, '', grass + `
    float f=smoothstep(.15,.7,vC.r+(m2-.5)*.4); vec3 soil=mix(vec3(.030,.032,.014),vec3(.060,.048,.026),m2)*(.6+g1.g*6.); if(G>.5) f=0.; if(G>2.5) soil=vec3(.42,.45,.52); if(V>.5) f*=V<1.5?smoothstep(-1.2,.6,vW.y)*.7:V<2.5?.35:.6; vec3 col=mix(grassC,soil,f*.86);
    float cl=smoothstep(.55,1.,vC.g+(m2-.5)*.5); if(G<.5) col=mix(col,vec3(.12,.10,.07)*(.6+m2),cl*.7);
    else if(G<1.5){ float zz=vW.y+3.*fb(vM/23.); float bd=vn(vec2(zz*.55,3.))*.6+vn(vec2(zz*1.7,9.))*.4; vec3 rk=mix(vec3(.20,.062,.028),vec3(.50,.215,.105),smoothstep(.25,.75,bd)); rk*=.62+.62*fb(vec2(dot(vM,vec2(.7,.7))/2.6,vW.y/6.)); rk=mix(rk,vec3(.60,.40,.26),smoothstep(.80,.86,bd)); col=mix(col,rk,smoothstep(.38,.72,vC.g+(m2-.5)*.3)); }
    else if(G>2.5) col=mix(col,vec3(.16,.15,.155)*(.6+m2),smoothstep(.80,1.,vC.g+(m2-.5)*.6)*.8);
    diffuseColor.rgb=col;`, 'terrain');
  mats.paddock = new S({ roughness: .9, normalMap: tex.asphalt_n, normalScale: new THREE.Vector2(.4, .4) });
  mats.paddock.onBeforeCompile = null;
  patch(mats.paddock, { tA: U(tex.asphalt), G: U(th.g) }, '', `float rMul=1.; vec3 col=texture2D(tA,vM/3.).rgb*(1.1+1.0*fb(vM/14.)); if(G>2.5) col=mix(col,vec3(.72,.76,.84),smoothstep(.45,.62,fb(vM/9.))*.8); if(G>.5&&G<1.5) col=mix(col,vec3(.36,.2,.1),smoothstep(.45,.7,fb(vM/9.))*.5); LAMP=.6; float y=1.-vM.y+225.; float w=fwidth(y);
    float l=smoothstep(.12+w,.12,abs(y-23.6))+smoothstep(.12+w,.12,abs(y-20.4)); col=mix(col,vec3(.62),clamp(l,0.,1.)*.85); diffuseColor.rgb=col;`, 'pad');
  mats.kerb = new S({ roughness: .55 });
  patch(mats.kerb, { tA: U(tex.asphalt), kA: { value: C3(...th.kerb[0]), t: 'vec3' }, kB: { value: C3(...th.kerb[1]), t: 'vec3' } }, '', `float rMul=1.; LAMP=.9; float s=1.-vM.y; float w=fwidth(s)*1.2; float p=abs(fract(s/3.)-.5)*3.; float k=smoothstep(.75-w,.75+w,p);
    vec3 col=mix(kA,kB,k); float dirt=fb(vec2(vM.x*6.,s*1.1)); col*=.62+.5*dirt; col*=.7+texture2D(tA,vec2(vM.x*.4,s/3.)).rgb*8.; col=mix(col,vec3(.03),smoothstep(.62,.9,dirt)*.55*(1.-vM.x)); diffuseColor.rgb=col;`, 'kerb');
  mats.vc = new S({ vertexColors: true, roughness: .62 }); mats.vcm = new S({ vertexColors: true, roughness: .38, metalness: .85 });
  mats.armco = new S({ color: 0xb4bac0, roughness: .46, metalness: .78, side: THREE.DoubleSide });
  mats.glassb = new S({ color: 0x0b1118, roughness: .06, metalness: .55, envMapIntensity: 1.3 });
  mats.banner = new S({ map: bannerAtlas(title), roughness: .6 });
  mats.fence = new S({ map: fenceTex(), transparent: true, depthWrite: false, side: THREE.DoubleSide, roughness: .6, opacity: .8 });
  mats.lamp = new S({ color: 0xffffff, emissive: 0xfff2dd, emissiveIntensity: th.night ? 5 : 1.6 });
  const snowCap = SNOW ? `float up_=smoothstep(.55,.85,vNW.y); diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.84,.88,.94),up_*smoothstep(.25,.5,vnS(vPW.xz*.35)+.25));` : '';
  if (SNOW) mats.vc.onBeforeCompile = s => { s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vNW, vPW;').replace('#include <begin_vertex>', '#include <begin_vertex>\n vNW=normalize(mat3(modelMatrix)*objectNormal); vPW=(modelMatrix*vec4(position,1.)).xyz;'); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vNW, vPW;' + NOISE + 'float vnS(vec2 p){return vn(p);}').replace('#include <color_fragment>', '#include <color_fragment>\n' + snowCap); };
  if (LIT) { mats.vc.emissive = new THREE.Color(0x2a2620); mats.vc.emissiveIntensity = 1; mats.vc.onBeforeCompile = s => { s.fragmentShader = s.fragmentShader.replace('#include <emissivemap_fragment>', 'totalEmissiveRadiance*=diffuseColor.rgb*7.;'); }; mats.banner.emissive = new THREE.Color(0xffffff); mats.banner.emissiveMap = mats.banner.map; mats.banner.emissiveIntensity = .55; mats.lamp.emissive.set(0xffd9a0); mats.lamp.emissiveIntensity = 7; }
  mats.neon = new S({ map: mats.banner.map, emissive: 0xffffff, emissiveMap: mats.banner.map, emissiveIntensity: LIT ? 2.4 : DUSK ? 1.1 : .25, roughness: .5 }); if (!CITY) mats.neon = new S({ color: 0x1a0d04, emissive: 0xffa040, emissiveIntensity: 1.7 });
  mats.rock = new S({ roughness: .96, normalMap: null }); patch(mats.rock, { tR: U(tex.gravel) }, '', `float rMul=1.; float zz=vW.y+2.*fb(vW.xz/6.); float bd=vn(vec2(zz*.75,3.))*.6+vn(vec2(zz*2.1,9.))*.4; vec3 col=mix(vec3(.21,.066,.030),vec3(.50,.215,.105),smoothstep(.25,.75,bd)); col=mix(col,vec3(.60,.40,.26),smoothstep(.80,.86,bd)); col*=.45+.75*fb(vec2(vW.x+vW.z,vW.y*1.4)/1.7)+.9*dot(texture2D(tR,vec2(vW.x+vW.z,vW.y)/5.).rgb,vec3(.33)); diffuseColor.rgb=col;`, 'rock');
  // lit office windows, drawn in the shader from wall coordinates in metres
  mats.bld = new S({ roughness: .55, metalness: .1 }); patch(mats.bld, {}, '', `float rMul=1.; vec2 p=vec2(vM.x,1.-vM.y); vec3 bs=floor(vC*255.+.5); float sd=bs.r, sty=bs.g/255., tone=bs.b/255.; vec2 cell=sty<.35?vec2(2.6,3.3):sty<.7?vec2(1.7,3.6):vec2(4.2,3.4); vec2 id=floor(p/cell), q=fract(p/cell); vec2 w=fwidth(p/cell);
    float mx=smoothstep(.13-w.x,.13+w.x,q.x)*smoothstep(.13-w.x,.13+w.x,1.-q.x), my=sty<.7&&sty>.35?smoothstep(.10,.12+w.y,q.y)*smoothstep(.04,.06+w.y,1.-q.y):smoothstep(.28,.30+w.y,q.y)*smoothstep(.14,.16+w.y,1.-q.y); float win=mx*my*step(4.2,p.y); float far=clamp(max(w.x,w.y)*1.4-.25,0.,1.); win=mix(win,.55*step(4.2,p.y),far);
    float hh=h21(id+sd*3.7), fl=h21(vec2(id.y,sd*1.3)); float on=step(1.-(.22+.36*tone),hh*.75+fl*.35); on=mix(on,.34,far); vec3 lc=mix(vec3(1.,.66,.34),vec3(.70,.88,1.),step(.62,h21(id.yx+sd*.7))); lc=mix(lc,vec3(1.,.74,.46),far); vec3 wall=mix(vec3(.055,.060,.072),vec3(.16,.13,.11),tone); 
    float shop=step(p.y,4.)*step(.6,p.y); vec3 sc=mix(vec3(1.,.55,.25),mix(vec3(.2,.9,1.),vec3(1.,.25,.65),step(.5,h21(vec2(sd*2.9,floor(p.x/9.))))),step(.45,h21(vec2(floor(p.x/9.),sd*2.1)))); 
    diffuseColor.rgb=mix(wall,vec3(.02,.025,.035),win); rMul=mix(1.,.12,win); ${LIT ? '' : 'diffuseColor.rgb=mix(wall*2.6,vec3(.05,.07,.09),win);'} GLOW=${LIT ? '1.' : DUSK ? '.42' : '.06'}*(win*on*lc*(.35+.75*hh)+shop*sc*(.55+.5*step(.12,fract(p.x/9.)))*.8); GLOW+=smoothstep(.985,1.,sin(p.x*.7+sd*9.))*0.;`, 'bld'); { const f = mats.bld.onBeforeCompile; mats.bld.onBeforeCompile = s => { f(s); s.fragmentShader = s.fragmentShader.replace('float LAMP=0., WP=0.;', 'float LAMP=0., WP=0.; vec3 GLOW=vec3(0.);').replace(/totalEmissiveRadiance\+=diffuseColor.rgb\*vec3\(1.,.82,.60\)\*LAMP\*1.3;/, 'totalEmissiveRadiance+=GLOW*1.5+diffuseColor.rgb*vec3(1.,.8,.55)*.8*exp(-vW.y/9.);').replace('#include <emissivemap_fragment>', 'totalEmissiveRadiance+=GLOW*1.5;'); }; mats.bld.customProgramCacheKey = () => 'bld' + LIT + DUSK + RAIN; }
  const wn = tex.gravel_n.clone(); wn.wrapS = wn.wrapT = THREE.RepeatWrapping; wn.repeat.set(CITY || th.sea ? 420 : 26, CITY || th.sea ? 420 : 26); wn.needsUpdate = true;
  mats.water = SNOW ? new S({ color: 0x9fbcd0, roughness: .22, metalness: .0, normalMap: wn, normalScale: new THREE.Vector2(.05, .05), envMapIntensity: 1.1 }) : new S({ color: CITY ? 0x04080f : MESA ? 0x0c2320 : th.sea ? (th.night ? 0x03141c : th.tod == 'sunset' ? 0x123a40 : 0x04525c) : 0x0a1c1e, roughness: .07, metalness: .1, normalMap: wn, normalScale: new THREE.Vector2(.16, .16), envMapIntensity: 1.4 });
  { // planar uv for the lake
    const w = gltf.scene.getObjectByName('lake'); const g = w.geometry, p = g.attributes.position, uv = new Float32Array(p.count * 2); let r = 0; for (let i = 0; i < p.count; i++) r = Math.max(r, Math.abs(p.getX(i)), Math.abs(p.getZ(i)));
    for (let i = 0; i < p.count; i++) { uv[2 * i] = p.getX(i) / r / 2 + .5; uv[2 * i + 1] = p.getZ(i) / r / 2 + .5; } g.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
  }
  const world = gltf.scene, list = []; if (india) { const t = world.getObjectByName('torii_vc'); if (t) t.removeFromParent(); } // the Indian theme has its own gates
  world.traverse(o => { if (o.isMesh) list.push(o); });
  for (const o of list) {
    const k = o.material.name; o.material = mats[k] || mats.vc; o.receiveShadow = k != 'fence' && k != 'lamp';
    o.castShadow = ['armco', 'vc', 'vcm', 'glassb', 'banner', 'rock', 'bld'].includes(k); if (k == 'fence') o.renderOrder = 3;
  }
  world.updateMatrixWorld(true); world.traverse(o => { o.matrixAutoUpdate = false; }); scene.add(world);

  // --- trees
  const fol = (map, sway, imp) => {
    const m = new S({ map, emissive: 0x000000, vertexColors: !imp, alphaTest: imp ? .42 : .38, side: THREE.DoubleSide, roughness: .95, envMapIntensity: .9 });
    m.alphaToCoverage = q.msaa > 0; m.onBeforeCompile = s => {
      s.uniforms.time = time;
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nuniform float time;').replace('#include <begin_vertex>', `#include <begin_vertex>
        #ifdef USE_INSTANCING
        float ph=instanceMatrix[3].x*.13+instanceMatrix[3].z*.17; float swy=transformed.y*transformed.y*${sway}; transformed.x+=sin(time*1.3+ph)*swy; transformed.z+=cos(time*1.05+ph*1.3)*swy;
        #endif`);
      s.fragmentShader = s.fragmentShader.replace('#include <normal_fragment_begin>', '#define FLIPOFF\n#include <normal_fragment_begin>')
        .replace('#include <lights_fragment_end>', '#include <lights_fragment_end>\n reflectedLight.directDiffuse+=diffuseColor.rgb*vec3(.20,.24,.07);');
    }; if (SNOW) { const f = m.onBeforeCompile; m.onBeforeCompile = s => { f(s); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vSn;').replace('#include <project_vertex>', '#include <project_vertex>\n vSn=vec3(transformed.xz,normal.y);'); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vSn;' + NOISE).replace('#include <alphatest_fragment>', '#include <alphatest_fragment>\n float sn_=smoothstep(.30,.62,vn(vMapUv*vec2(9.,13.))*.62+vSn.z*.42); diffuseColor.rgb=mix(diffuseColor.rgb*.8,vec3(.80,.85,.93),sn_*.86);'); }; } m.customProgramCacheKey = () => 'fol' + sway + imp + SNOW; if (LIT) { m.emissive.set(0x35301c); m.emissiveMap = map; } return m;
  };
  // geometry normals already point outwards on both faces, so undo the back-face flip
  THREE.ShaderChunk.normal_fragment_begin = THREE.ShaderChunk.normal_fragment_begin.replace('float faceDirection = gl_FrontFacing ? 1.0 : - 1.0;', '#ifdef FLIPOFF\nfloat faceDirection=1.;\n#else\nfloat faceDirection = gl_FrontFacing ? 1.0 : - 1.0;\n#endif');
  for (const k of ['spruce', 'leaf', 'imp0', 'imp1', 'tuft', 'palm']) { tex[k].colorSpace = THREE.SRGBColorSpace; tex[k].flipY = k.startsWith('imp'); tex[k].anisotropy = 4; tex[k].needsUpdate = true; }
  const barkM = new S({ map: tex.bark, roughness: 1 }), folM = [fol(tex.spruce, '.0009'), fol(tex.leaf, '.0014')], impM = [fol(tex.imp0, '.0009', 1), fol(tex.imp1, '.0010', 1)];
  const parts = [[], []]; treesGltf.scene.updateMatrixWorld(true);
  treesGltf.scene.traverse(o => { if (o.isMesh) { const g = toFloat(o.geometry.clone()); g.applyMatrix4(o.matrixWorld); const root = (o.parent && /spruce|broad/.test(o.parent.name) ? o.parent.name : o.name); parts[/spruce/.test(root) ? 0 : 1].push([g, o.material.name == 'bark']); } });
  const kinds = { spruce: { near: parts[0], imp: 0 }, broad: { near: parts[1], imp: 1 } }; const solidM = new S({ vertexColors: true, roughness: .85 }), palmM = fol(tex.palm, '.0022'), shrubM = fol(tex.tuft, '.03'); let boulder;
  if (floraGltf) { floraGltf.scene.updateMatrixWorld(true); floraGltf.scene.traverse(o => { if (!o.isMesh) return; const g = toFloat(o.geometry.clone()); g.applyMatrix4(o.matrixWorld); const nm = /cactus|palm|shrub|boulder/.exec(o.name + ' ' + (o.parent && o.parent.name))[0], mt = o.material.name; if (nm == 'boulder') { boulder = g; return; } (kinds[nm] ||= { near: [] }).near.push([g, 0, mt == 'bark' ? barkM : mt == 'palm' ? palmM : mt == 'tuft' ? shrubM : solidM]); }); }
  const impG = [[10.4, 15.6], [12, 13]].map(([w, h]) => {
    const p = [], u = [], nn = [], ix = []; for (let k = 0; k < 2; k++) {
      const a = k * Math.PI / 2 + .4, c = Math.cos(a) * w / 2, s = Math.sin(a) * w / 2, b = p.length / 3; p.push(-c, 0, -s, c, 0, s, c, h, s, -c, h, -s); u.push(0, 0, 1, 0, 1, 1, 0, 1); nn.push(-c * .1, .5, -s * .1, c * .1, .5, s * .1, c * .1, 1, s * .1, -c * .1, 1, -s * .1); ix.push(b, b + 1, b + 2, b, b + 2, b + 3);
    }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(u, 2)); g.setAttribute('normal', new THREE.Float32BufferAttribute(nn, 3)); g.normalizeNormals(); g.setIndex(ix); return g;
  });
  const chunks = {}; for (const t of J.trees) { const near = kinds[flora[t[3]]].imp === undefined || t[6] < q.treeNear, sz = near ? 140 : 340, k = [near ? 1 : 0, t[3], Math.floor(t[0] / sz), Math.floor(t[1] / sz)].join(); (chunks[k] ||= []).push(t); }
  const mtx = new THREE.Matrix4(), qt = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0), col = new THREE.Color();
  const inst = (geo, mat, list, fn, shadow) => { const im = new THREE.InstancedMesh(geo, mat, list.length); list.forEach((t, i) => fn(im, t, i)); im.computeBoundingSphere(); im.castShadow = shadow; im.receiveShadow = shadow; im.matrixAutoUpdate = false; scene.add(im); return im; };
  const LEAF = map == 'kaede' ? [[4.6, .62, .30], [5.2, 1.05, .30], [5.0, 1.65, .30], [3.6, .42, .34], [1.6, 1.15, .6]] : null; // maple reds, oranges and golds
  const setTree = (im, t, i) => { qt.setFromAxisAngle(up, t[5]); mtx.compose(new THREE.Vector3(t[0], t[2], -t[1]), qt, new THREE.Vector3(t[4] * (.92 + .16 * ((i * 37) % 10) / 10), t[4], t[4])); im.setMatrixAt(i, mtx); const v = .78 + .4 * ((i * 53) % 17) / 17; col.setRGB(v * (1 + .16 * ((i * 29) % 7) / 7), v, v * .92); if (LEAF && /broad/.test(flora[t[3]])) { const c = LEAF[Math.abs(i * 31 + Math.floor(t[0] / 23) * 7 + Math.floor(t[1] / 31) * 3) % 5]; col.r *= c[0]; col.g *= c[1]; col.b *= c[2]; } im.setColorAt(i, col); };
  for (const k in chunks) { const [near, ty] = k.split(',').map(Number), K = kinds[flora[ty]]; if (near) for (const [g, bark, mt] of K.near) inst(g, mt || (bark ? barkM : folM[K.imp]), chunks[k], setTree, flora[ty] != 'shrub'); else inst(impG[K.imp], impM[K.imp], chunks[k], setTree, false); }
  if (J.rocks && J.rocks.length && boulder) { const rc = {}; J.rocks.forEach(r => (rc[Math.floor(r[0] / 260) + '_' + Math.floor(r[1] / 260)] ||= []).push(r)); for (const k in rc) inst(boulder, solidM, rc[k], (im, r, i) => { qt.setFromAxisAngle(up, r[4]); mtx.compose(new THREE.Vector3(r[0], r[2], -r[1]), qt, new THREE.Vector3(r[3], r[3] * .85, r[3])); im.setMatrixAt(i, mtx); im.setColorAt(i, col.setScalar(.85 + .3 * ((i * 13) % 7) / 7)); }, true); }

  // --- crowd
  const mkP = turban => { // small seated figure
    const g = [], add = (b, x, y, z, c) => { b.translate(x, y, z); const n = b.attributes.position.count, a = new Float32Array(n * 3); for (let i = 0; i < n; i++) a.set(c, i * 3); b.setAttribute('color', new THREE.BufferAttribute(a, 3)); g.push(b.index ? b.toNonIndexed() : b); };
    const skin = india ? [.34, .19, .11] : [.60, .40, .30], hair = turban ? [1, 1, 1] : [.06, .045, .035], tor = new THREE.CylinderGeometry(.21, .155, .50, 8, 1); tor.scale(1, 1, .62); add(tor, 0, .27, 0, [1, 1, 1]);
    for (const s of [-1, 1]) { const a = new THREE.BoxGeometry(.075, .40, .085); a.rotateX(-.5); a.rotateZ(s * .16); add(a, s * .235, .31, .07, [.9, .9, .9]); add(new THREE.BoxGeometry(.13, .12, .40), s * .09, .07, .21, [.09, .10, .15]); }
    add(new THREE.IcosahedronGeometry(.098, 1), 0, .645, .01, skin); add(turban ? new THREE.SphereGeometry(.15, 8, 5, 0, 6.3, 0, 1.9).scale(1, .82, 1) : new THREE.SphereGeometry(.108, 7, 4, 0, 6.3, 0, 1.7), 0, turban ? .69 : .66, -.012, hair);
    const n = g.reduce((a, b) => a + b.attributes.position.count, 0), out = new THREE.BufferGeometry(); for (const [k, s] of [['position', 3], ['normal', 3], ['color', 3]]) { const a = new Float32Array(n * s); let o = 0; for (const b of g) { a.set(b.attributes[k].array, o); o += b.attributes[k].array.length; } out.setAttribute(k, new THREE.BufferAttribute(a, s)); } return out;
  }; const pg = mkP(false), pgT = india ? mkP(true) : pg;
  const pm = new S({ vertexColors: true, roughness: .9 }); pm.onBeforeCompile = s => { s.uniforms.time = time; s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nuniform float time;').replace('#include <begin_vertex>', '#include <begin_vertex>\n float ph=instanceMatrix[3].x*7.3+instanceMatrix[3].y*3.1+instanceMatrix[3].z*5.7; transformed.y+=max(0.,sin(time*(2.+fract(ph)*3.)+ph))*.09*step(.55,fract(ph*1.7)); transformed.x+=sin(time*1.7+ph)*.02;'); };
  const cc = {}; J.crowd.forEach((p, i) => { if (i % q.crowdSkip) return; (cc[Math.floor(p[0] / 90) + '_' + Math.floor(p[1] / 90)] ||= []).push(p); });
  const shirts = (india ? [0xe8650a, 0xf6efe0, 0xd6246e, 0xf0b000, 0x0f7a48, 0x1246a0, 0xc41620, 0xffffff, 0x7d1f8a, 0xff8a1f] : [0xc8161d, 0xf2f2f0, 0x0a3a8c, 0xe8c600, 0x23262b, 0x7d8790, 0xd8600a, 0x2f8f5b, 0xb9c7d8, 0xe9e4d6]).map(c => new THREE.Color(c));
  for (const k in cc) for (const [h, geo] of india ? [[0, pg], [1, pgT]] : [[0, pg]]) inst(geo, pm, india ? cc[k].filter((_, i) => (i % 5 < 2) == !!h) : cc[k], (im, p, i) => { qt.setFromAxisAngle(up, p[3] + Math.PI + (((i * 31) % 10) - 5) * .05); mtx.compose(new THREE.Vector3(p[0], p[2], -p[1]), qt, new THREE.Vector3(1, .9 + ((i * 17) % 10) * .025, 1)); im.setMatrixAt(i, mtx); im.setColorAt(i, shirts[(i * 7 + (i >> 3)) % 10]); }, false);

  // --- tyre walls
  const pr = []; for (let k = 0; k < 4; k++) { const b = k * .27; pr.push([.27, b + .02], [.325, b + .07], [.325, b + .20], [.27, b + .25]); } pr.push([.16, 1.06], [.15, .9]);
  const tg = new THREE.LatheGeometry(pr.map(p => new THREE.Vector2(...p)), 12), tm = new S({ roughness: .85 }), tc = {}; J.tyres.forEach(t => (tc[Math.floor(t[0] / 80) + '_' + Math.floor(t[1] / 80)] ||= []).push(t));
  for (const k in tc) inst(tg, tm, tc[k], (im, t, i) => { mtx.makeTranslation(t[0], t[2], -t[1]); im.setMatrixAt(i, mtx); im.setColorAt(i, col.set(t[3] ? 0xb8b8b4 : 0x9c1016).multiplyScalar(.85)); }, true);

  // --- grass tufts along the barriers
  if (q.tufts && !CITY && !SNOW) {
    const g = impG[0].clone(), p = g.attributes.position; { const u = g.attributes.uv; for (let i = 0; i < u.count; i++) u.setY(i, 1 - u.getY(i)); } for (let i = 0; i < p.count; i++) p.setXYZ(i, p.getX(i) / 10.4, p.getY(i) / 15.6 * .5, p.getZ(i) / 10.4); const m = fol(tex.tuft, '.10', 1), tl = {}; if (MESA) m.color.setRGB(1.5, 1.05, .8); const o = {};
    for (let i = 0; i < q.tufts; i++) {
      const s = Math.random() * J.L, sd = Math.random() < .5 ? 1 : -1, ii = Math.floor(s / J.ds) % J.n; if (J.pit[ii] > .05) continue; const w = (sd > 0 ? J.wl : J.wr)[ii], r = Math.random(), d = (r < .6 ? w + .05 + (Math.random() - .35) * .7 : w + .6 + Math.random() * 6) * sd;
      T.pos(s, d, o); (tl[Math.floor(s / 90)] ||= []).push([o.x, o.y, T.surfZ(o.i, o.f, d) - .04 - Math.max(0, Math.abs(d) - w) * .02]);
    }
    for (const k in tl) inst(g, m, tl[k], (im, t, i) => { qt.setFromAxisAngle(up, Math.random() * 6.28); const sc = .55 + Math.random() * .75; mtx.compose(new THREE.Vector3(t[0], t[2], -t[1]), qt, new THREE.Vector3(sc, sc, sc)); im.setMatrixAt(i, mtx); const v = .7 + Math.random() * .5; im.setColorAt(i, col.setRGB(v * 1.1, v, v * .8)); }, false).receiveShadow = true;
  }

  // --- grid boxes painted on the track
  { const p = [], ix = [], o = {}; const strip = (s0, s1, d0, d1) => { const b = p.length / 3; for (const [s, d] of [[s0, d0], [s0, d1], [s1, d1], [s1, d0]]) { T.pos(s, d, o); p.push(o.x, T.surfZ(o.i, o.f, d) + .012, -o.y); } ix.push(b, b + 2, b + 1, b, b + 3, b + 2); };
    for (let k = 0; k < 8; k++) { const s = J.sf * J.ds - 8 - k * 8 + 2.9, d = k % 2 ? 2.6 : -2.6; strip(s, s + .15, d - 1.25, d + 1.25); strip(s - 1.6, s, d - 1.25, d - 1.13); strip(s - 1.6, s, d + 1.13, d + 1.25); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setIndex(ix); g.computeVertexNormals(); const m = new THREE.Mesh(g, new S({ color: 0xc9c9c4, roughness: .7, polygonOffset: true, polygonOffsetFactor: -2, side: THREE.DoubleSide })); m.receiveShadow = true; scene.add(m); }

  // --- harbour big wheel
  let wheelG = null; if (CITY) { const g = new THREE.Group(), st = new S({ color: 0x8d99a6, roughness: .5, metalness: .4 }), gl = c => new S({ color: 0x111111, emissive: c, emissiveIntensity: LIT ? 3.4 : DUSK ? 1.6 : .5 }); g.position.set(330, 0, 318); g.rotation.y = -.35; const w = wheelG = new THREE.Group(); w.position.y = 46;
    for (const [r, c, z] of [[40, 0x18c8ff, 2], [40, 0x18c8ff, -2], [27, 0xff3a8c, 0]]) { const m = new THREE.Mesh(new THREE.TorusGeometry(r, .28, 6, 90), gl(c)); m.position.z = z; w.add(m); } for (let k = 0; k < 18; k++) { const a = k / 18 * 6.2832, m = new THREE.Mesh(new THREE.BoxGeometry(80, .16, .16), k % 3 ? st : gl(0xffffff)); if (k < 9) { m.rotation.z = a / 2; w.add(m); } const c = new THREE.Mesh(new THREE.SphereGeometry(1.7, 10, 8), gl([0xffb03a, 0x9b5cff, 0x2fe0a0][k % 3])); c.position.set(Math.cos(a) * 41.6, Math.sin(a) * 41.6, 0); w.add(c); }
    g.add(w); for (const sx of [-1, 1]) for (const sz of [-1, 1]) { const m = new THREE.Mesh(new THREE.CylinderGeometry(.5, .8, 52, 8), st); m.position.set(sx * 9, 22, sz * 5); m.rotation.z = sx * .38; g.add(m); } const b = new THREE.Mesh(new THREE.BoxGeometry(46, 4, 22), new S({ color: 0x20262d })); b.position.y = -1.6; g.add(b); scene.add(g); }

  // --- falling snow or blowing sand that wraps around the camera
  let wx = null, rainM = null; if (th.rain && !SNOW) rainM = rainField(scene, q, th, time); if (SNOW || MESA && !th.rain) { const N = SNOW ? q.snow * (th.rain ? 2.4 : 1) | 0 : q.snow >> 2, p = new Float32Array(N * 3); for (let i = 0; i < N * 3; i++) p[i] = Math.random(); const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(p, 3)); wx = new THREE.Points(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { t: time, c: { value: new THREE.Vector3() }, vh: { value: 800 }, col: { value: SNOW ? (th.night ? new THREE.Vector4(.30, .33, .40, .85) : new THREE.Vector4(1, 1, 1.05, .85)) : new THREE.Vector4(.9, .6, .36, th.night ? .04 : .35) }, k: { value: SNOW ? (th.rain ? new THREE.Vector4(5.5, -3.2, 2.4, .060) : new THREE.Vector4(1.2, -1.7, .6, .055)) : new THREE.Vector4(7, -.2, 3, .05) } }, vertexShader: 'uniform float t,vh; uniform vec3 c; uniform vec4 k; varying float a; void main(){ vec3 B=vec3(38.,16.,38.); vec3 p=position*B+k.xyz*t+vec3(sin(t*.9+position.y*40.),0.,cos(t*.7+position.x*40.))*.5; p=mod(p-c,B)-B*.5+c; vec4 v=viewMatrix*vec4(p,1.); a=smoothstep(.6,2.5,-v.z)*(1.-smoothstep(12.,19.,-v.z)); gl_Position=projectionMatrix*v; gl_PointSize=clamp(k.w*vh/max(.5,-v.z)*(.6+position.x*.8),1.,14.); }', fragmentShader: 'uniform vec4 col; varying float a; void main(){ float r=length(gl_PointCoord*2.-1.); gl_FragColor=vec4(col.rgb,col.a*a*smoothstep(1.,.35,r)); }' })); wx.frustumCulled = false; wx.renderOrder = 6; scene.add(wx); }

  // --- lamp posts beside the road, standing where the pools of light are
  if (th.night && !CITY) { const pole = [], o = {}; for (let s = 0; s < J.L - 20; s += 30) { const sd = Math.round(s / 30) % 2 ? -1 : 1, ii = Math.floor(s / J.ds) % J.n, d = ((sd > 0 ? J.wl : J.wr)[ii] + .55) * sd; T.pos(s, d, o); pole.push([o.x, o.y, T.surfZ(o.i, o.f, d) - .8, T.dh(o.i, o.f) + (sd > 0 ? -Math.PI / 2 : Math.PI / 2)]); }
    const st = new S({ color: 0x5b6570, roughness: .5, metalness: .6 }), hd = new S({ color: 0xffffff, emissive: 0xffd9a0, emissiveIntensity: 9 }), set = (im, t, i) => { qt.setFromAxisAngle(up, t[3]); mtx.compose(new THREE.Vector3(t[0], t[2], -t[1]), qt, new THREE.Vector3(1, 1, 1)); im.setMatrixAt(i, mtx); }, ch = {}; pole.forEach(t => (ch[Math.floor(t[0] / 240) + '_' + Math.floor(t[1] / 240)] ||= []).push(t));
    const g1 = new THREE.CylinderGeometry(.06, .11, 9.2, 8).translate(0, 4.6, 0), g2 = new THREE.BoxGeometry(2.8, .09, .09).rotateZ(.07).translate(1.35, 9.2, 0), g3 = new THREE.BoxGeometry(.95, .10, .34).translate(2.75, 9.26, 0); for (const k in ch) { inst(g1, st, ch[k], set, false); inst(g2, st, ch[k], set, false); inst(g3, hd, ch[k], set, false); } }

  // --- wind turbines on the ridge
  const rotors = []; { const wm = new S({ color: 0xe9ecee, roughness: .5 }), tw = new THREE.CylinderGeometry(1.1, 2.1, 78, 14).translate(0, 39, 0), nc = new THREE.BoxGeometry(3, 3, 9).translate(0, 79, 1), bl = new THREE.BufferGeometry(); const v = [], ix = [];
    for (let b = 0; b < 3; b++) { const a = b * 2.0944, r = (x, y) => [x * Math.cos(a) - y * Math.sin(a), x * Math.sin(a) + y * Math.cos(a)]; const k = v.length / 3; for (const [x, y, z] of [[-.6, 0, 0], [.7, 0, .3], [1.7, 8, .2], [.25, 38, 0], [-.1, 38, 0], [-.7, 8, 0]]) v.push(...r(x, y), z); ix.push(k, k + 1, k + 2, k, k + 2, k + 5, k + 5, k + 2, k + 3, k + 5, k + 3, k + 4); }
    bl.setAttribute('position', new THREE.Float32BufferAttribute(v, 3)); bl.setIndex(ix); bl.computeVertexNormals(); const bm = wm.clone(); bm.side = THREE.DoubleSide;
    for (const t of J.turb) { const g = new THREE.Group(); g.position.set(t[0], t[2] - 1, -t[1]); g.rotation.y = -.5; g.add(new THREE.Mesh(tw, wm), new THREE.Mesh(nc, wm)); const r = new THREE.Mesh(bl, bm); r.position.set(0, 79, 6); r.rotation.z = t[0]; g.add(r); rotors.push(r); scene.add(g); } }

  // --- start lights on the gantry
  const lamps = []; { const i = J.sf, g = new THREE.Group(), o = {}; g.position.set(J.x[i], J.z[i] + 5.9, -J.y[i]); g.rotation.y = T.h[i]; const box = new THREE.Mesh(new THREE.BoxGeometry(.4, .78, 5.2), new S({ color: 0x0b0b0c, roughness: .5 })); box.castShadow = true; g.add(box);
    for (let k = 0; k < 5; k++) { const m = new THREE.Mesh(new THREE.CylinderGeometry(.27, .27, .1, 20).rotateZ(Math.PI / 2), new S({ color: 0x1a0303, emissive: 0xff1408, emissiveIntensity: 0, roughness: .35 })); m.position.set(-.22, 0, (k - 2) * -.95); g.add(m); lamps.push(m.material); } scene.add(g); }
  return { mats, lamps, rotors, wx, update(dt, t, cam, vh) { for (const r of rotors) r.rotation.z += dt * .9; if (rainM) rainM(dt, cam); if (wheelG) wheelG.rotation.z += dt * .05; if (wx) { wx.material.uniforms.c.value.copy(cam.position); wx.material.uniforms.vh.value = vh; } if (!SNOW) wn.offset.set(t * .011, t * .017); } };
}
