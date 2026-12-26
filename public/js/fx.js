// Post-processing, tyre smoke, sparks, skid marks and the racing-line guide.
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';

export class Post {
  constructor(r, scene, cam, q) {
    const rt = new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType, samples: q.msaa }); this.c = new EffectComposer(r, rt); this.c.renderTarget1.samples = 0; /* only the scene buffer needs MSAA */ this.c.addPass(this.rp = new RenderPass(scene, cam));
    if (q.bloom) { this.bloom = new UnrealBloomPass(new THREE.Vector2(256, 256), .22, .55, 1.6); this.c.addPass(this.bloom); }
    this.f = new ShaderPass(new THREE.ShaderMaterial({
      uniforms: { tDiffuse: { value: null }, blur: { value: 0 }, expo: { value: .92 }, asp: { value: 1.6 }, tm: { value: 0 }, fade: { value: 0 }, ctr: { value: new THREE.Vector2(.5, .5) } },
      vertexShader: 'varying vec2 u; void main(){u=uv; gl_Position=vec4(position.xy,0.,1.);}',
      fragmentShader: `varying vec2 u; uniform sampler2D tDiffuse; uniform float blur,expo,asp,tm,fade; uniform vec2 ctr;
      vec3 aces(vec3 c){ c=mat3(.59719,.07600,.02840,.35458,.90834,.13383,.04823,.01566,.83777)*c; vec3 a=c*(c+.0245786)-.000090537, b=c*(.983729*c+.4329510)+.238081; c=a/b; return clamp(mat3(1.60475,-.10208,-.00327,-.53108,1.10813,-.07276,-.07367,-.00605,1.07602)*c,0.,1.); }
      float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233))+tm)*43758.5453);}
      void main(){ vec2 d=u-ctr; float r=length(d*vec2(asp,1.)); vec3 c=texture2D(tDiffuse,u).rgb;
        float k=blur*smoothstep(.22,1.,r)*.075; if(k>.0005){ float j=h(u)*.8; vec3 s=c; for(int i=1;i<8;i++) s+=min(texture2D(tDiffuse,u-d*k*(float(i)-j)/7.).rgb,vec3(12.)); c=s/8.; }
        c*=expo*(1.-.30*smoothstep(.45,1.15,r)); c=aces(c); float l=dot(c,vec3(.2126,.7152,.0722)); c=mix(vec3(l),c,1.10); c=mix(c*12.92,1.055*pow(c,vec3(1./2.4))-.055,step(.0031308,c)); c+=(h(u+.3)-.5)*.012; gl_FragColor=vec4(c*(1.-fade),1.); }` }));
    this.f.needsSwap = false; /* otherwise the two buffers trade places and every second frame is drawn without edge smoothing */ this.c.addPass(this.f); this.u = this.f.uniforms;
  }
  size(w, h, pr) { this.c.setPixelRatio(pr); this.c.setSize(w, h); this.u.asp.value = w / h; }
  render(cam) { this.rp.camera = cam; this.c.render(); }
}

export class Particles {
  constructor(scene, N = 420) {
    this.N = N; this.i = 0; this.p = Array.from({ length: N }, () => ({ l: 0 })); const g = this.g = new THREE.BufferGeometry(); this.P = new Float32Array(N * 3); this.C = new Float32Array(N * 4); this.S = new Float32Array(N * 2);
    g.setAttribute('position', new THREE.BufferAttribute(this.P, 3).setUsage(35048)); g.setAttribute('col', new THREE.BufferAttribute(this.C, 4).setUsage(35048)); g.setAttribute('sz', new THREE.BufferAttribute(this.S, 2).setUsage(35048));
    this.m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { vh: { value: 800 } }, vertexShader: 'attribute vec4 col; attribute vec2 sz; varying vec4 c; varying float a; uniform float vh; void main(){ c=col; a=sz.y; vec4 p=modelViewMatrix*vec4(position,1.); c.a*=a<0.?1.:smoothstep(1.2,4.5,-p.z);  gl_Position=projectionMatrix*p; gl_PointSize=min(vh*.45,sz.x*vh*projectionMatrix[1][1]*.5/max(.3,-p.z)); }',
      fragmentShader: `varying vec4 c; varying float a; float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5);} float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
      void main(){ vec2 p=gl_PointCoord*2.-1.; float r=dot(p,p); if(r>1.||c.a<.004) discard; float s; if(a<0.){ s=pow(1.-r,2.);} else { float q=n(p*2.3+a*17.)*.6+n(p*5.1+a*31.)*.4; s=smoothstep(1.,.05,r+q*.75-.15);} gl_FragColor=vec4(c.rgb*(a<0.?1.:(.86+.22*-p.y)),c.a*s); }` });
    const o = new THREE.Points(g, this.m); o.frustumCulled = false; o.renderOrder = 5; scene.add(o);
  }
  add(x, y, z, vx, vy, vz, size, grow, life, r, g, b, a, spark) { const q = this.p[this.i = (this.i + 1) % this.N]; Object.assign(q, { x, y, z, vx, vy, vz, size, grow, l: life, L: life, r, g, b, a, k: spark ? -1 : Math.random() + .01 }); }
  step(dt) {
    for (let i = 0; i < this.N; i++) { const q = this.p[i]; if (q.l <= 0) { this.C[i * 4 + 3] = 0; this.S[i * 2] = 0; continue; } q.l -= dt; const f = Math.exp(-(q.k < 0 ? .6 : 1.9) * dt); q.vx *= f; q.vz *= f; q.vy = q.k < 0 ? q.vy - 9.8 * dt : q.vy * f; q.x += q.vx * dt; q.y += q.vy * dt; q.z += q.vz * dt; q.size += q.grow * dt; const t = Math.max(0, q.l / q.L), a = q.a * (q.k < 0 ? t : Math.min(1, (1 - t) * 9) * t * t); this.P.set([q.x, q.y, q.z], i * 3); this.C.set([q.r, q.g, q.b, a], i * 4); this.S.set([q.size, q.k], i * 2); }
    for (const k of ['position', 'col', 'sz']) this.g.attributes[k].needsUpdate = true;
  }
}

export class Skids {
  constructor(scene, N = 1400) { this.N = N; this.i = 0; const g = this.g = new THREE.BufferGeometry(), ix = new Uint32Array(N * 6); this.P = new Float32Array(N * 12); this.A = new Float32Array(N * 4); for (let i = 0; i < N; i++) ix.set([i * 4, i * 4 + 1, i * 4 + 2, i * 4 + 2, i * 4 + 1, i * 4 + 3], i * 6); g.setAttribute('position', new THREE.BufferAttribute(this.P, 3).setUsage(35048)); g.setAttribute('a', new THREE.BufferAttribute(this.A, 1).setUsage(35048)); g.setIndex(new THREE.BufferAttribute(ix, 1)); const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3, side: THREE.DoubleSide, vertexShader: 'attribute float a; varying float v; void main(){v=a; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'varying float v; void main(){gl_FragColor=vec4(.010,.010,.011,v);}' })); m.frustumCulled = false; m.renderOrder = 1; scene.add(m); this.last = {}; }
  put(id, x, y, z, nx, nz, w, a) { const l = this.last[id]; if (a < .04) { this.last[id] = null; return; } if (l) { const d = Math.hypot(x - l.x, z - l.z); if (d < .28) return; if (d < 3) { const i = this.i = (this.i + 1) % this.N; this.P.set([l.x - l.nx * w, l.y, l.z - l.nz * w, l.x + l.nx * w, l.y, l.z + l.nz * w, x - nx * w, y, z - nz * w, x + nx * w, y, z + nz * w], i * 12); this.A.set([l.a, l.a, a, a], i * 4); this.g.attributes.position.needsUpdate = this.g.attributes.a.needsUpdate = true; } } this.last[id] = { x, y, z, nx, nz, a }; }
}

export class Guide { // braking guide painted on the racing line
  constructor(scene, T, M = 90) { this.T = T; this.M = M; const g = this.g = new THREE.BufferGeometry(); this.P = new Float32Array(M * 6); this.C = new Float32Array(M * 8); const ix = []; for (let i = 0; i < M - 1; i++) ix.push(i * 2, i * 2 + 1, i * 2 + 2, i * 2 + 2, i * 2 + 1, i * 2 + 3); g.setAttribute('position', new THREE.BufferAttribute(this.P, 3)); g.setAttribute('c', new THREE.BufferAttribute(this.C, 4)); g.setIndex(ix); this.m = new THREE.Mesh(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -5, polygonOffsetUnits: -5, vertexShader: 'attribute vec4 c; varying vec4 v; void main(){v=c; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'varying vec4 v; void main(){ float d=step(.35,fract(v.a*1.0)); gl_FragColor=vec4(v.rgb*1.1, d*.62*min(1.,floor(v.a)/12.)); }' })); this.m.frustumCulled = false; this.m.renderOrder = 2; scene.add(this.m); }
  update(i0, v, prof) { const T = this.T, n = T.n; for (let k = 0; k < this.M; k++) { const i = (i0 + 3 + k) % n, d = T.line[i], over = v - prof[(i + Math.round(v * .17 / T.ds)) % n] * .985, r = over > 0 ? 1 : 0, y = Math.max(0, Math.min(1, 1 + over / 7)); const z = T.surfZ(i, 0, d) + .02; for (let s = 0; s < 2; s++) { const e = d + (s ? .28 : -.28); this.P.set([T.x[i] + T.nx[i] * e, z, -(T.y[i] + T.ny[i] * e)], (k * 2 + s) * 3); const seg = Math.min(k, this.M - 1 - k) + ((i0 + 3 + k) % 2 ? .0 : .7); this.C.set(r ? [1.3, .05, .03, seg] : [.1 + 1.1 * y, .85 - .15 * y, .12, seg], (k * 2 + s) * 4); } } this.g.attributes.position.needsUpdate = this.g.attributes.c.needsUpdate = true; }
}
