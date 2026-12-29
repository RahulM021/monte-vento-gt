// Car dynamics (player) and rival drivers. Plane coordinates: x east, y north, heading counter-clockwise.
const G = 9.81, clamp = (v, a, b) => v < a ? a : v > b ? b : v, lerp = (a, b, t) => a + (b - a) * t;
const SURF = [ // grip, rolling drag (N per kg), bump
  { mu: 1, drag: 0, bump: 0 }, { mu: .96, drag: .15, bump: .45 }, { mu: .66, drag: 1.2, bump: .22 }, { mu: .60, drag: 5.0, bump: .35 }];
export const HUG = [1, 1.6, 2.1]; // how much extra grip a held corner may use, by Driving help setting
const GEO = { ax: 1.36, trk: .845, nose: 2.25, half: .93, rf: .345, rr: .358 }; // axle, track and body sizes, overridden per car

// menu groups; rivals come from the same group where they can
export const GROUPS = { super: ['falcata', 'cuneo', 'velora', 'voltra', 'brannock', 'serafina', 'sable'], race: ['stiletto', 'goliath', 'kivi', 'bolide', 'umbra', 'rhinox'], fun: ['rusty', 'skarab', 'pixie', 'auto', 'marchesa', 'bronson'], bike: ['tempesta', 'kaze', 'mistral', 'zanzara', 'baron'] };
const BIKE = { ax: .715, trk: .09, nose: 1.02, half: .36, rf: .30, rr: .32, bike: 1, iz: .74 };

export const CARS = {
  falcata: { name: 'Falcata GT', kind: 'Mid-engine V8', mass: 1270, power: 405, mu: 1.82, mu0: 1.62, aero: 5.39, drag: .60, bias: .455, gears: [2.92, 2.12, 1.66, 1.36, 1.14, .97], final: 4.0, red: 8400, idle: 1300, snd: 'flat8', stat: [84, 92, 90] },
  brannock: { name: 'Brannock V8', kind: 'Front-engine V8', mass: 1330, power: 448, mu: 1.82, mu0: 1.57, aero: 5.59, drag: .56, bias: .49, gears: [2.75, 2.0, 1.55, 1.26, 1.05, .89], final: 3.75, red: 7300, idle: 1000, snd: 'cross8', stat: [95, 91, 84] },
  sable: { name: 'Sable RS', kind: 'Rear-engine flat-six', mass: 1215, power: 378, mu: 1.83, mu0: 1.66, aero: 5.16, drag: .58, bias: .42, gears: [3.05, 2.2, 1.72, 1.41, 1.19, 1.02], final: 4.15, red: 9000, idle: 1400, snd: 'flat6', stat: [76, 94, 94] },
  umbra: { name: 'Umbra LMH', kind: 'Le Mans prototype', mass: 1080, power: 470, mu: 1.84, mu0: 1.74, aero: 4.79, drag: .62, bias: .45, gears: [2.75, 2.02, 1.60, 1.30, 1.08, .92], final: 3.85, red: 8800, idle: 1500, snd: 'v6t', stat: [96, 97, 92], geo: { ax: 1.42, trk: .835, nose: 2.3, half: .94, rf: .35, rr: .355 } },
  stiletto: { name: 'Stiletto FR', kind: 'Open-wheel formula car', mass: 790, power: 460, mu: 1.86, aero: 3.7, drag: .74, bias: .455, gears: [2.75, 2.05, 1.62, 1.33, 1.12, .96], final: 4.0, red: 11500, idle: 2600, snd: 'v10', cls: 'formula', stat: [98, 100, 100], geo: { ax: 1.56, trk: .80, nose: 2.4, half: .92, rf: .345, rr: .35 } },
  bronson: { name: 'Bronson 440', kind: 'Classic muscle car', mass: 1540, power: 392, mu: 1.79, mu0: 1.36, aero: 6.24, drag: .62, bias: .535, gears: [2.55, 1.88, 1.46, 1.18, .99, .84], final: 3.55, red: 6200, idle: 800, snd: 'cross8', stat: [80, 84, 70], geo: { ax: 1.40, trk: .80, nose: 2.4, half: .93, rf: .348, rr: .355 } },
  velora: { name: 'Velora V12', kind: 'Mid-engine V12 supercar', mass: 1340, power: 468, mu: 1.83, mu0: 1.63, aero: 5.69, drag: .59, bias: .45, gears: [2.80, 2.04, 1.61, 1.31, 1.09, .93], final: 3.92, red: 9000, idle: 1100, snd: 'v12', stat: [94, 93, 89], geo: { ax: 1.36, trk: .845, nose: 2.36, half: .95 } },
  cuneo: { name: 'Cuneo SV', kind: 'Seventies show wedge, V12', mass: 1460, power: 520, mu: 1.82, mu0: 1.60, aero: 6.22, drag: .64, bias: .465, gears: [2.78, 2.02, 1.59, 1.30, 1.08, .92], final: 3.90, red: 8600, idle: 1000, snd: 'v12r', awd: .34, stat: [100, 92, 83], geo: { ax: 1.36, trk: .84, nose: 2.34, half: .96, rf: .315, rr: .355 } },
  serafina: { name: 'Serafina Spyder', kind: 'Open-top turbo V8', mass: 1255, power: 436, mu: 1.83, mu0: 1.67, aero: 5.36, drag: .59, bias: .445, gears: [2.86, 2.08, 1.64, 1.34, 1.12, .95], final: 3.95, red: 8200, idle: 1200, snd: 'v8t', stat: [89, 94, 94], geo: { ax: 1.36, trk: .845, nose: 2.36, half: .95 } },
  auto: { name: 'Toofan Auto', kind: 'Tuned auto-rickshaw', mass: 470, power: 41, mu: 1.56, mu0: 1.12, aero: 1.37, drag: .72, bias: .46, gears: [5.6, 3.75, 2.75, 2.15, 1.80, 1.58], final: 4.35, red: 7000, idle: 1100, snd: 'putput', cls: 'auto', stat: [24, 62, 86], geo: { ax: .90, trk: .56, nose: 1.40, half: .70, rf: .25, rr: .25, dx: -.15, tri: 1, lean: 3.4, shake: 1 } },
  voltra: { name: 'Voltra E9', kind: 'Electric bubble-top, 4WD', mass: 1480, power: 545, mu: 1.83, mu0: 1.60, aero: 6.4, drag: .68, bias: .48, gears: [.95], final: 4.0, red: 9500, idle: 260, snd: 'ev', ev: 1, awd: .42, stat: [100, 94, 90], geo: { ax: 1.42, trk: .80, trf: .84, nose: 2.38, half: .95, rf: .345, rr: .345 } },
  marchesa: { name: 'Marchesa 62', kind: 'Sixties V12 racer', mass: 1060, power: 268, mu: 1.80, mu0: 1.34, aero: 4.5, drag: .50, bias: .49, gears: [2.65, 1.95, 1.53, 1.25, 1.05, .91], final: 3.95, red: 8000, idle: 900, snd: 'v12c', stat: [66, 86, 90], geo: { ax: 1.28, trk: .775, nose: 2.22, half: .89, rf: .335, rr: .345, lean: 1.5 } },
  rhinox: { name: 'Rhinox 4x4', kind: 'Desert rally truck', mass: 1720, power: 455, mu: 1.79, mu0: 1.36, aero: 7.4, drag: .90, bias: .52, gears: [3.0, 2.2, 1.72, 1.40, 1.17, 1.0], final: 3.75, red: 6800, idle: 850, snd: 'v8d', awd: .5, off: 1, stat: [70, 84, 86], geo: { ax: 1.36, trk: .83, nose: 2.12, half: .97, rf: .41, rr: .41, lean: 1.9 } },
  // race bikes: they lean into corners (carmodel.js) and otherwise follow the same tyre model as the cars
  tempesta: { name: 'Tempesta V4', kind: 'Grand prix bike, V4', mass: 240, power: 176, mu: 1.86, mu0: 1.50, aero: 1.18, drag: .25, bias: .49, gears: [2.75, 2.08, 1.66, 1.38, 1.17, 1.02], final: 6.2, red: 15800, idle: 2600, snd: 'v4b', cls: 'bike', stat: [100, 98, 95], geo: { ...BIKE, ax: .72, rr: .325 } },
  kaze: { name: 'Kaze RR', kind: 'Eighties endurance racer, four', mass: 236, power: 152, mu: 1.88, mu0: 1.54, aero: 1.12, drag: .245, bias: .50, gears: [2.72, 2.06, 1.65, 1.37, 1.16, 1.01], final: 5.2, red: 13000, idle: 1900, snd: 'i4b', cls: 'bike', stat: [90, 97, 92], geo: { ...BIKE, ax: .745, rf: .315, rr: .32 } },
  mistral: { name: 'Mistral 3', kind: 'Naked streetfighter, triple', mass: 228, power: 150, mu: 1.86, mu0: 1.46, aero: 1.10, drag: .235, bias: .50, gears: [2.70, 2.05, 1.64, 1.36, 1.15, 1.0], final: 5.6, red: 13800, idle: 2200, snd: 'i3b', cls: 'bike', stat: [89, 96, 100], geo: { ...BIKE, ax: .70 } },
  zanzara: { name: 'Zanzara 450', kind: 'Supermoto, single', mass: 188, power: 66, mu: 1.90, mu0: 1.36, aero: .95, drag: .235, bias: .50, gears: [2.55, 1.98, 1.60, 1.34, 1.15, 1.0], final: 6.5, red: 11800, idle: 1900, snd: 'single', riv: .82, cls: 'bike', off: 1, stat: [58, 100, 100], geo: { ...BIKE, ax: .735, rr: .305 } },
  baron: { name: 'Baron 1800', kind: 'V-twin cruiser', mass: 390, power: 118, mu: 1.80, mu0: 1.34, aero: 1.8, drag: .34, bias: .50, gears: [2.50, 1.90, 1.52, 1.27, 1.10, .97], final: 3.45, red: 6200, idle: 850, snd: 'vtwin', riv: .89, cls: 'bike', stat: [55, 84, 74], geo: { ...BIKE, ax: .86, rf: .34, rr: .335, nose: 1.18, half: .42, trail: 1 } },
  goliath: { name: 'Goliath 18T', kind: 'Racing truck, 1,200 hp', mass: 4300, power: 900, mu: 1.74, mu0: 1.28, aero: 18.5, drag: 3.1, bias: .54, gears: [3.2, 2.35, 1.82, 1.47, 1.22, 1.04], final: 1.75, red: 3000, idle: 650, snd: 'diesel', cls: 'truck', stat: [50, 74, 64], geo: { ax: 1.62, trk: .84, trf: .90, nose: 2.52, half: 1.10, rf: .49, rr: .49, lean: 2.2 } },
  rusty: { name: 'Rusty 32', kind: 'Blown V8 hot rod', mass: 1090, power: 430, mu: 1.80, mu0: 1.30, aero: 4.9, drag: .80, bias: .47, gears: [2.60, 1.92, 1.50, 1.22, 1.03, .88], final: 3.65, red: 6600, idle: 900, snd: 'blown8', stat: [84, 84, 80], geo: { ax: 1.36, trk: .80, trf: .72, nose: 1.72, half: .94, rf: .315, rr: .40, lean: 1.4, shake: 1 } },
  skarab: { name: 'Skarab', kind: 'Dune buggy, flat-four', mass: 720, power: 196, mu: 1.82, mu0: 1.30, aero: 3.2, drag: .56, bias: .43, gears: [2.95, 2.15, 1.68, 1.37, 1.15, .99], final: 3.95, red: 7200, idle: 950, snd: 'flat4', off: 1, stat: [62, 88, 98], geo: { ax: 1.26, trk: .82, trf: .80, nose: 1.80, half: .98, rf: .35, rr: .42, lean: 2.6 } },
  pixie: { name: 'Pixie 60', kind: 'Tiny city car, tuned', mass: 610, power: 98, mu: 1.80, mu0: 1.24, aero: 2.5, drag: .42, bias: .52, gears: [3.4, 2.5, 1.95, 1.60, 1.35, 1.17], final: 4.35, red: 7800, idle: 1000, snd: 'i4p', riv: .86, stat: [40, 84, 100], geo: { ax: .95, trk: .60, nose: 1.50, half: .72, rf: .262, rr: .262, lean: 2.6 } },
  bolide: { name: 'Bolide 57', kind: 'Fifties grand prix car', mass: 640, power: 214, mu: 1.81, mu0: 1.30, aero: 2.95, drag: .42, bias: .48, gears: [2.70, 1.98, 1.55, 1.27, 1.07, .93], final: 3.85, red: 7800, idle: 1000, snd: 'i6c', cls: 'cigar', stat: [68, 88, 94], geo: { ax: 1.26, trk: .70, nose: 2.0, half: .80, rf: .335, rr: .35, lean: 1.6 } },
  kivi: { name: 'Kivi R4', kind: 'Eighties box rally car, 4WD', mass: 1190, power: 330, mu: 1.81, mu0: 1.52, aero: 4.94, drag: .66, bias: .54, gears: [3.1, 2.25, 1.75, 1.42, 1.19, 1.01], final: 4.3, red: 7600, idle: 1200, snd: 'i4t', awd: .45, stat: [68, 88, 97], geo: { ax: 1.20, trk: .80, nose: 2.02, half: .95, rf: .32, rr: .32 } },
};

export class CarSim {
  constructor(T, spec) {
    this.T = T; this.c = spec; this.g = { ...GEO, ...spec.geo }; this.x = this.y = this.h = 0; this.vx = this.vy = this.r = 0; this.loc = { i: 0, f: 0, s: 0, d: 0, nx: 0, ny: 1, near: -1 };
    this.gear = 1; this.rpm = spec.idle; this.shift = 0; this.steer = 0; this.sIn = this.sE = 0; this.thr = 0; this.brk = 0; this.hb = 0; this.assist = 2; this.auto = true;
    this.slipF = this.slipR = 0; this.surf = [0, 0, 0, 0]; this.hit = 0; this.hitX = 0; this.lapS = 0; this.spin = 0; this.spinR = 0; this.ax = this.ay = 0; this.z = 0; this.pitch = this.roll = 0; this.grade = 0; this.bank = 0; this.wheelLock = 0; this.hbv = 0; this.drift = 0; this.clutch = 1; this.aF = this.aR = 0; this.fb = 0; this.hug = 1; this.upshifted = 0; this.slide = 0;
  }
  place(s, d, v = 0) {
    const o = this.T.pos(s, d, {}); this.x = o.x; this.y = o.y; this.h = this.T.dh(o.i, o.f); this.vx = v; this.vy = this.r = 0; this.steer = this.sIn = this.sE = 0; this.gear = 1; this.shift = 0; this.hbv = this.drift = this.aF = this.aR = this.fb = this.brk = this.thr = 0; this.hug = 1; this.clutch = 1; this.loc.near = -1;
    this.T.locate(this.x, this.y, -1, this.loc); this.track(); if (v > 5) { while (this.gear < this.c.gears.length && this.rpmAt(this.gear) > this.c.red * .8) this.gear++; } this.rpm = Math.max(this.c.idle, this.rpmAt(this.gear));
  }
  rpmAt(g) { return Math.abs(this.vx) / .352 * this.c.gears[g - 1] * this.c.final * 9.549; }
  torque(rpm) { // normalised so that peak power matches the spec
    const c = this.c, x = rpm / c.red, pk = c.power * 1000 / (c.red * .9 / 9.549); if (c.ev) return x < 1 ? pk * Math.min(2.9, .9 / Math.max(x, .05)) : 0; // an electric motor pulls hardest from standstill
    const t = x < .25 ? .62 + x * 1.2 : x < .6 ? .92 + (x - .25) * .55 : x < .9 ? 1.112 - (x - .6) * .37 : x < 1 ? 1 - (x - .9) * 2.2 : 0; return pk * t;
  }
  track() {
    const L = this.loc, T = this.T; T.locate(this.x, this.y, L.near, L); this.z = T.surfZ(L.i, L.f, L.d); const rel = this.h - T.dh(L.i, L.f), c = Math.cos(rel), s = Math.sin(rel);
    const gr = T.grade[L.i] + (T.grade[(L.i + 1) % T.n] - T.grade[L.i]) * L.f, bk = T.mix(T.bank, L.i, L.f) * (Math.abs(L.d) < 8 ? 1 : 0); this.grade = gr * c + bk * s; this.bank = -gr * s + bk * c;
  }
  controls(inp, dt) { // smooth keyboard steering, speed-aware lock
    const v = Math.abs(this.vx), c = this.c, tgt = inp.steer, an = inp.analog, help = this.help = this.assist == 2 ? 1 + .18 * (1 - Math.min(1, Math.max(this.drift, this.hbv) * 1.6)) : 1, grip = Math.min(1, this.T.grip || 1) * help, aBase = c.mu * grip * (G + c.aero * v * v / c.mass), aLat = aBase * this.hug;
    // buttons: a tap is a small nudge and holding builds to full lock; cars with a lot of grip build up more gently, so all of them answer alike
    const q = clamp((v - 9) / 16, 0, 1), calm = Math.sqrt(clamp(19 / aBase, .55, 1)), build = (4.6 - 2.2 * q + 4.2 * q * Math.abs(this.sIn)) * (1 - q + q * calm);
    const rate = an ? 12 : (tgt && this.sIn * tgt < 0 ? 8 : tgt ? build : 7);
    this.sIn += clamp(tgt - this.sIn, -rate * dt, rate * dt);
    // lining up: with the buttons let go, the car turns itself back along the road instead of running on to one side. Strength follows the Driving help setting
    const L = this.loc, T = this.T, on = [0, .5, 1][this.assist] * clamp((this.vx - 4) / 8, 0, 1) * (1 - Math.min(1, Math.max(this.drift, this.hbv) * 1.6)); let e = this.h - T.dh(L.i, L.f); e = Math.atan2(Math.sin(e), Math.cos(e)); this.sE = this.sIn;
    let hug = 1; if (on > 0 && Math.abs(e) < 1.1) {
      const road = v * T.mix(T.k, (L.i + Math.round(v * .12 / T.ds)) % T.n, L.f), edge = -Math.sign(L.d) * .07 * clamp((Math.abs(L.d) - T.hw + 1.8) / 2, 0, 1), top = aLat * .96 / Math.max(v, 6), back = clamp((road * .9 + (edge - e) * 3.2) / top, -.8, .8);
      // holding a button means "go to that side of the road": the car follows the bend, moves across, and settles near the edge instead of running off it
      const s = Math.sign(this.sIn), room = T.hw - this.g.half - .5 - s * L.d, go = s * clamp(room * .07, .02, Math.min(.36, 11 / Math.max(v, 1))), move = clamp((go - e) * 4, -.75 * aBase / Math.max(v, 6), .75 * aBase / Math.max(v, 6)), rate = road + move;
      // and the tyres find the extra grip that the bend needs, so it is not washed wide at speed
      hug = 1 + (clamp(v * Math.abs(rate) / (aBase * .92), 1, HUG[this.assist]) - 1) * Math.min(1, Math.abs(this.sIn) * 1.6) * on; const side = clamp(rate / top, -1, 1), raw = this.sIn;
      const p = Math.abs(this.sIn), full = side * p + back * (1 - p); this.sE = raw * (1 - on) + full * on;
    }
    this.hug += (hug - this.hug) * Math.min(1, dt * (hug > this.hug || this.hbv > .1 ? 16 : 5));
    const lock = Math.min(.56, 2 * this.g.ax * aLat / Math.max(v * v, 1) + .085);
    const beta = v > 6 ? Math.atan2(this.vy, Math.abs(this.vx)) : 0; let st = this.sIn * lock + clamp(beta, -.7, .7) * [.22, .36, .62][this.assist] * (1 - .35 * this.hbv); // handbrake turns: plain lock plus countersteer help
    // normal driving: the wheels follow the way the nose is travelling and add just enough angle for the front tyres' best grip, so they never wash out
    const a = this.g.ax * 2 * (1 - c.bias), K = [.45, .62, .80][this.assist], nose = Math.atan2(this.vy + a * this.r, Math.max(v, 3)), best = [.135, .13, .125][this.assist], own = Math.min(.56, K * nose + this.sE * (best + (1 - K) * a * aLat / Math.max(v * v, 1)) - clamp(this.r - (this.rWant || 0), -.6, .6) * (this.r * (this.r - (this.rWant || 0)) > 0 ? [.25, .50, .36 + 1.04 * clamp((32 - aLat) / 14, 0, 1)][this.assist] : [.13, .25, .36][this.assist])), w = clamp((v - 7) / 9, 0, 1) * (1 - Math.min(1, Math.max(this.drift, this.hbv) * 1.6)) * (this.vx > 0 ? 1 : 0);
    if (w > 0) st += (own - st) * w;
    this.steer = clamp(st, -.6, .6);
    // pedals travel like real ones: the brake bites progressively and releases quickly, the handbrake pulls in and lets go gradually
    const ta = inp.analogT ? 20 : 4.2, ba = inp.analogT ? 20 : 2.4 + 4.6 * this.brk; this.thr += clamp(inp.thr - this.thr, -9 * dt, ta * dt); this.brk += clamp(inp.brk - this.brk, -6.5 * dt, ba * dt);
    this.hb = inp.hb; this.hbv += clamp((inp.hb && v > .3 ? 1 : inp.hb ? .4 : 0) - this.hbv, -dt / .5, dt / .24); this.drift += (this.hbv - this.drift) * Math.min(1, dt * (this.hbv > this.drift ? 7 : 1.6));
  }
  step(dt) {
    const c = this.c, T = this.T, L = this.loc, wb = this.g.ax * 2, a = wb * (1 - c.bias), b = wb * c.bias, m = c.mass, I = m * (this.g.iz || 1.52), sp = Math.hypot(this.vx, this.vy);
    // surface under each wheel
    const rel = this.h - T.dh(L.i, L.f), cr = Math.cos(rel), sr = Math.sin(rel); let muF = 0, muR = 0, dragS = 0, bump = 0;
    for (let k = 0; k < 4; k++) { const lx = k < 2 ? this.g.ax : -this.g.ax, ly = k % 2 ? -this.g.trk : this.g.trk, d = L.d + lx * sr + ly * cr, q = T.surface(L.i, d), S = q == 2 && T.grass ? T.grass : SURF[q]; this.surf[k] = q; if (k < 2) muF += S.mu / 2; else muR += S.mu / 2; dragS += S.drag / 4; bump += S.bump / 4; }
    if (c.off) { dragS *= .45; bump *= .6; } this.bump = bump; { const sl = Math.max(this.drift, this.hbv), hg = (T.grip || 1) * (this.help || 1) * this.hug * (1 - (1 - (c.mu0 || c.mu) / c.mu) * sl); muF *= c.mu * hg; muR *= c.mu * 1.10 * hg; } if (c.awd) { const lose = muF < c.mu * .85 ? c.off ? 1.42 : 1.22 : 1; muF *= lose; muR *= lose; } // four-wheel drive digs in on loose ground
    // loads
    const down = c.aero * sp * sp, W = m * G, tr = m * this.ax * .43 / wb; const Ff = Math.max(400, W * b / wb + down * .43 - tr), Fr = Math.max(400, W * a / wb + down * .57 + tr);
    // drivetrain
    let g = this.gear; if (this.shift > 0) { this.shift -= dt; this.clutch = 0; } else this.clutch = Math.min(1, this.clutch + dt / .13); const rw = this.rpmAt(Math.max(1, g)), dir = g < 0 ? -1 : 1; let target = Math.max(rw, c.idle);
    if (g >= 1 && this.vx < 16 && !c.ev) target = Math.max(target, Math.min(c.red * .62, c.idle + this.thr * c.red * .5)); if (this.spinR > .05) target *= 1 + this.spinR * .35;
    this.rpm += (Math.min(target, c.red * 1.02) - this.rpm) * Math.min(1, dt * 18);
    let drive = 0; if (this.shift <= 0) { const ratio = (g < 0 ? 3.0 : c.gears[g - 1]) * c.final; drive = this.rpm < c.red * 1.0 || g < 0 ? this.torque(this.rpm) * this.thr * ratio / .352 * .93 * dir : 0; if (g < 0 && this.vx < -14) drive = 0; if (this.thr < .05 && Math.abs(this.vx) > 3) drive -= Math.sign(this.vx) * 260 * (c.cls == 'bike' ? .42 : 1) * ratio / 8 * (this.rpm / c.red) * 1.6; } drive *= this.clutch * (1 - .9 * this.hbv);
    if (this.auto && g >= 1 && this.shift <= 0) {
      if (rw > c.red * .965 && g < c.gears.length) { this.gear++; this.shift = .09; this.upshifted = 1; } else if (g > 1 && rw < c.red * (this.brk > .2 ? .60 : .52) && this.rpmAt(g - 1) < c.red * .90) { this.gear--; this.shift = .07; this.upshifted = -1; }
    }
    // brakes: pressure follows speed and downforce, and fades out over the last metre per second so the car settles instead of jerking
    const press = this.brk * this.brk * (3 - 2 * this.brk) * .35 + this.brk * .65, soft = Math.min(1, Math.abs(this.vx) / 1.6), bt = press * (m * 19.5 + down * .62) * (this.vx > 0 ? 1 : -1) * soft; const bal = .60 + .05 * Math.min(1, this.slipR * 6); let bf = -bt * bal, br = -bt * (1 - bal);
    const limF = muF * Ff, limR = muR * Fr; // traction and brake control leave enough grip for cornering
    const uF = Math.min(.98, (this.latF || 0) / limF), uR = Math.min(.98, (this.latR || 0) / limR), eas = this.assist == 2 ? 1 : 1.12; if (this.assist) { const l = limF * Math.min(.93, .93 * Math.sqrt(1 - uF * uF * .85) * eas); this.abs = Math.abs(bf) > l; bf = clamp(bf, -l, l); }
    const over = Math.abs(bf) / limF, lockF = clamp((over - 1) * 4, 0, 1); bf = clamp(bf, -limF * (1 - .14 * lockF), limF * (1 - .14 * lockF));
    if (c.awd && drive > 0) { bf += Math.min(drive * c.awd, limF * .8 * Math.sqrt(Math.max(.05, 1 - uF * uF))); drive *= 1 - c.awd; } let xr = drive + br; this.spinR = 0; if (this.assist) { const l = limR * (Math.min(.93, .90 * Math.sqrt(1 - uR * uR) * eas) + .05); xr = clamp(xr, -l * .82, l); } if (Math.abs(xr) > limR) { this.spinR = Math.min(1, Math.abs(xr) / limR - 1); xr = Math.sign(xr) * limR * .90; }
    // handbrake: the rear tyres slide progressively rather than snapping loose
    const hb = this.hbv; xr += (-Math.sign(this.vx) * limR * .46 * Math.min(1, Math.abs(this.vx) / 3) - xr) * hb;
    this.fb += (bf - this.fb) * Math.min(1, dt * 40); bf = this.fb;
    // tyres: slip builds up over a short rolling distance (relaxation), which removes the twitch
    const vx = Math.max(Math.abs(this.vx), 2.2), sgn = this.vx < -.5 ? -1 : 1, rlx = Math.min(1, dt * (12 + sp / .55)); this.aF += (Math.atan2(this.vy + a * this.r, vx) - this.steer * sgn - this.aF) * rlx; this.aR += (Math.atan2(this.vy - b * this.r, vx) - this.aR) * rlx; const aF = this.aF, aR = this.aR;
    const curve = (al, B, C) => Math.sin(C * Math.atan(B * al)), kF = Math.sqrt(Math.max(.12, 1 - (bf / limF) ** 2)), kR = Math.sqrt(Math.max(.16, 1 - (xr / limR) ** 2)) * (1 - .40 * hb) * (this.spinR ? .72 : 1);
    const lo = Math.min(1, sp / 2.5), FyF = -limF * curve(aF, 11.5, 1.38) * kF * (1 - .55 * lockF) * lo, FyR = -limR * curve(aR, 13.5, 1.30) * kR * lo;
    this.slipF = Math.abs(aF); this.slipR = Math.abs(aR); this.latF = Math.abs(FyF); this.latR = Math.abs(FyR);
    const cs = Math.cos(this.steer), sn = Math.sin(this.steer), roll = Math.abs(this.vx) > .15 ? Math.sign(this.vx) * (150 + dragS * m * (.12 + .88 * Math.min(1, (sp / 20) ** 2))) * Math.min(1, Math.abs(this.vx) / 2) : 0, air = c.drag * sp * this.vx * (1 - (this.draft || 0));
    const Fx = xr + bf * cs - FyF * sn - air - roll - m * G * this.grade, Fy = FyF * cs + bf * sn + FyR - m * G * this.bank * (sp > 2 ? 1 : 0);
    let Mz = a * (FyF * cs + bf * sn) - b * FyR; const dr = this.drift, sf = Math.min(1, sp / 15); Mz -= this.r * I * ([.5, .5, .4][this.assist] + 1.7 * dr) * sf;
    if (this.vx > 7) { const aL = (limF + limR) / m * .96, want = this.sE * Math.min(aL / this.vx, this.vx * .34 / wb); this.rWant = want; const past = this.r * (this.r - want) > 0 ? [1.5, 2.0, 2.6][this.assist] : 1; Mz += I * past * [2.4, 4.6, 8.0][this.assist] * clamp(want - this.r, -.7, .7) * Math.min(1, (this.vx - 7) / 9) * (1 - Math.min(1, Math.max(dr, hb) * 1.6)); } // the car turns at the rate its grip allows and settles there, without overshoot
    const ex = Math.abs(aR) - ([.20, .15, .10][this.assist] + .50 * dr); if (ex > 0 && this.vx > 5) Mz += Math.sign(aR) * Math.min(ex, .4) * Math.min(1, ex * 14 + .25) * I * [12, 26, 58][this.assist] * (1 - .55 * dr); // stability control, eased off during a drift
    if (dr > .02 && this.vx > 4) { const beta = Math.atan2(this.vy, this.vx), want = -this.sIn * .55 * Math.min(1, sp / 14); Mz += I * dr * sf * 5.2 * clamp(beta - want, -.5, .5); } // steer sets the drift angle
    const ax = Fx / m, ay = Fy / m; this.ax += (ax - this.ax) * Math.min(1, dt * 9); this.ay += (ay - this.ay) * Math.min(1, dt * 14);
    this.vx += (ax + this.vy * this.r) * dt; this.vy += (ay - this.vx * this.r) * dt; this.r += Mz / I * dt;
    if (sp < 5) { const t = Math.min(1, dt * 9 * (1 - sp / 5) + dt * 1.2); this.r += (this.vx * Math.tan(this.steer) / wb - this.r) * t; this.vy += (-this.vy) * t; } // kinematic blend when crawling
    if (sp < .35 && this.thr < .05) { this.vx *= 1 - Math.min(1, dt * 6); this.vy *= .9; this.r *= .9; }
    this.h += this.r * dt; const ch = Math.cos(this.h), sh = Math.sin(this.h); this.x += (this.vx * ch - this.vy * sh) * dt; this.y += (this.vx * sh + this.vy * ch) * dt; this.spin += this.vx / .35 * dt;
    this.slide = clamp((Math.max(this.slipR - .10, (this.slipF - .13) * .7) * 5.5) * Math.min(1, sp / 8) + this.spinR * .7 + lockF * .6 + (sp > 4 ? hb * .75 : 0) + (this.abs && this.brk > .8 && sp > 9 ? .12 : 0), 0, 1); this.wheelLock = lockF > .3 || (hb > .3 && sp > 3);
    this.track(); this.walls();
  }
  walls() { // barrier contact in track space
    const T = this.T, L = this.loc, wl = T.mix(T.wl, L.i, L.f) - .12, wr = -T.mix(T.wr, L.i, L.f) + .12, rel = this.h - T.dh(L.i, L.f), cr = Math.cos(rel), sr = Math.sin(rel); let pen = 0, lx0 = 0, ly0 = 0;
    for (let k = 0; k < 4; k++) { const lx = k < 2 ? this.g.nose : -this.g.nose + .05, ly = k % 2 ? -this.g.half : this.g.half, d = L.d + lx * sr + ly * cr, p = d > wl ? d - wl : d < wr ? d - wr : 0; if (Math.abs(p) > Math.abs(pen)) { pen = p; lx0 = lx; ly0 = ly; } }
    if (!pen) return; const nx = L.nx, ny = L.ny; this.x -= nx * pen; this.y -= ny * pen; const s = Math.sign(pen);
    const ch = Math.cos(this.h), sh = Math.sin(this.h); let vx = this.vx * ch - this.vy * sh, vy = this.vx * sh + this.vy * ch; const vn = (vx * nx + vy * ny) * s; const tx = ny, ty = -nx; const vt = vx * tx + vy * ty;
    if (vn > 0) {
      const nv = -vn * .22, t2 = vt - Math.sign(vt) * Math.min(Math.abs(vt), vn * .34 + .003); vx = nx * s * nv + tx * t2; vy = ny * s * nv + ty * t2; this.vx = vx * ch + vy * sh; this.vy = -vx * sh + vy * ch;
      const al = Math.atan2(Math.sin(rel), Math.cos(rel)), par = Math.abs(al) < Math.PI / 2 ? -al : Math.sign(al) * Math.PI - al; this.r = this.r * .35 + clamp(par * 2.2, -1.6, 1.6) * Math.min(1, vn / 3 + .25);
      if (vn > 1.1) { this.hit = Math.max(this.hit, vn); this.hitS = s; this.hitL = [lx0, ly0]; } this.scrape = Math.min(1, Math.abs(vt) / 30);
    }
    this.track();
  }
}

// speed the car can carry at every point of the racing line
export function speedProfile(T, spec, k, hug = 1) { // hug: extra grip in bends
  const n = T.n, v = new Float32Array(n), mu = spec.mu * .93 * k * (T.grip || 1), ae = spec.aero / spec.mass;
  for (let i = 0; i < n; i++) { let q = 0; for (let j = -2; j <= 2; j++) q += T.kl[(i + j + n) % n] / 5; const c = Math.abs(q), den = c - mu * hug * ae; v[i] = den > 1e-5 ? Math.min(86, Math.sqrt(mu * hug * G / den)) : 86; }
  for (let p = 0; p < 3; p++) for (let i = n - 1; i >= 0; i--) { const w = v[(i + 1) % n], dec = (mu * (G + ae * w * w)) * .80 - T.grade[i] * -G; v[i] = Math.min(v[i], Math.sqrt(w * w + 2 * T.ds * dec)); }
  return v;
}

// the speed a rival aims for: a flat-out lap with this car (its own power, bends taken with the same extra grip as the player), times a skill factor
export function rivalProfile(T, spec, skill, hug) {
  const v = speedProfile(T, spec, 1, hug), n = T.n, P = spec.power * 1000 * (spec.riv || .93), o = new Float32Array(n);
  for (let p = 0; p < 2; p++) for (let i = 0; i < n; i++) { const w = v[i], a = Math.min(spec.mu * .8 * (G + spec.aero * w * w / spec.mass), P / spec.mass / Math.max(w, 6)) - spec.drag * w * w / spec.mass - .15 - G * T.grade[i], j = (i + 1) % n; v[j] = Math.min(v[j], Math.sqrt(Math.max(64, w * w + 2 * T.ds * a))); }
  for (let i = 0; i < n; i++) o[i] = v[i] * skill; return o;
}

export class Rival {
  constructor(T, spec, skill, prof, geo) { this.g = { ...GEO, ...(geo || spec.geo) }; this.T = T; this.c = spec; this.skill = skill; this.prof = prof; this.s = 0; this.d = 0; this.v = 0; this.off = 0; this.offT = 0; this.kd = 0; this.dyaw = 0; this.kyaw = 0; this.lap = 0; this.x = this.y = this.h = this.z = 0; this.o = {}; this.spin = 0; this.brk = 0; this.steer = 0; this.ax = 0; this.vd = 0; this.seed = Math.random() * 100; this.rpm = 2000; this.gear = 1; this.grade = this.bank = 0; this.slide = 0; this.hold = 0; }
  place(s, d) { this.s = s; this.d = d; this.v = 0; this.off = d; this.launch = 1; this.sync(0); }
  sync(dt) {
    const T = this.T, o = T.pos(this.s, this.d, this.o); this.x = o.x; this.y = o.y; this.i = o.i; this.f = o.f; const hy = T.dh(o.i, o.f), sl = this.v > 1 ? Math.atan2(this.vd, this.v) : 0; const nh = hy + sl + this.dyaw; if (dt) { const dh = Math.atan2(Math.sin(nh - this.h), Math.cos(nh - this.h)); this.h += dh * Math.min(1, dt * 14); this.steer += (clamp(dh / dt * .02 + T.kl[o.i] * 3, -.4, .4) - this.steer) * Math.min(1, dt * 8); } else this.h = nh;
    this.z = T.surfZ(o.i, o.f, this.d); this.grade = T.mix(T.grade, o.i, o.f); this.bank = T.mix(T.bank, o.i, o.f);
  }
  step(dt, t, cars, go, adj) {
    const T = this.T, c = this.c, n = T.n, i = this.i, L = T.L; if (go) {
      // look ahead for traffic
      let lim = 99, want = 0, near = null, nd = 1e9;
      for (const q of cars) { if (q === this) continue; let ds = q.sNow - this.s; ds = ((ds + L * 1.5) % L) - L / 2; const dv = this.v - q.vNow; if (ds > .5 && ds < 7 + this.v * .55 && ds < nd && Math.abs(q.dNow - this.d) < 2.9) { nd = ds; near = q; }
        if (Math.abs(ds) < 5.4) { const gap = this.d - q.dNow; if (Math.abs(gap) < 2.45) { const push = (gap >= 0 ? 1 : -1) * (2.45 - Math.abs(gap)); want += push * 1.1; } } }
      if (near) { const dv = this.v - near.vNow; if (dv > -1.5) { const room = 6.1; const left = room - near.dNow, right = near.dNow + room; let side = this.side || (left > right ? 1 : -1); if (!this.side || (side > 0 ? left : right) < 1.9) side = left > right ? 1 : -1; this.side = side; this.offT = near.dNow + side * 2.55 - T.line[i]; this.hold = .9; } if (nd < 5.6 + Math.max(0, dv) * .8 && Math.abs(near.dNow - this.d) < 1.95) lim = near.vNow - .4; }
      this.hold -= dt; if (this.hold <= 0) { this.offT = Math.sin(t * .11 + this.seed) * .35; this.side = 0; }
      this.off += clamp(this.offT - this.off, -2.6 * dt, 2.6 * dt);
      const li = T.mix(T.line, i, this.f); let dt_ = clamp(li + this.off, -5.45, 5.45) + want; dt_ = clamp(dt_, -5.7, 5.7);
      if (this.launch > 0) { this.launch -= dt * .16; dt_ = lerp(dt_, this.d, clamp(this.launch * 1.1, 0, 1)); }
      const maxLat = Math.min(3.6, .5 + this.v * .09); const vd = clamp((dt_ - this.d) * 1.5, -maxLat, maxLat); this.vd += (vd - this.vd) * Math.min(1, dt * 5); this.d += (this.vd + this.kd) * dt;
      // speed
      const la = Math.floor(this.v * .06 / T.ds) + 1, tv = this.prof[(i + la) % n] * (adj || 1) * (1 + .012 * Math.sin(t * .23 + this.seed * 3)); const goal = Math.min(tv, lim), P = c.power * 1000 * (c.riv || .93) * clamp(adj || 1, .92, 1.30); let a;
      if (goal > this.v) { a = Math.min(c.mu * .80 * (G + c.aero * this.v * this.v / c.mass), P / c.mass / Math.max(this.v, 6)) - c.drag * this.v * this.v / c.mass - .15 - G * T.grade[i]; a = Math.min(a, (goal - this.v) * 6 + .5); this.brk = 0; } else { a = Math.max((goal - this.v) * 6, -c.mu * .92 * (G + c.aero * this.v * this.v / c.mass)); this.brk = a < -3 ? 1 : 0; }
      this.ax += (a - this.ax) * Math.min(1, dt * 10); this.v = Math.max(0, this.v + a * dt);
    }
    this.kd *= Math.exp(-3.2 * dt); this.kyaw += (-this.dyaw * 26 - this.kyaw * 7) * dt; this.dyaw += this.kyaw * dt; this.dyaw = clamp(this.dyaw, -.7, .7); this.d = clamp(this.d, -T.wr[i] + 1.1, T.wl[i] - 1.1);
    this.s += this.v * dt * (1 + this.d * T.k[i]); if (this.s >= L) this.s -= L;
    this.spin += this.v / .35 * dt; this.slide = clamp(Math.abs(this.dyaw) * 3 + Math.abs(this.kd) * .1, 0, 1); let g = 1; while (g < c.gears.length && this.v / .352 * c.gears[g - 1] * c.final * 9.549 > c.red * .95) g++; this.gear = g; const r = Math.max(c.idle, this.v / .352 * c.gears[g - 1] * c.final * 9.549); this.rpm += (r - this.rpm) * Math.min(1, dt * 14); this.sync(dt);
  }
  get sNow() { return this.s; } get dNow() { return this.d; } get vNow() { return this.v; }
}

// car-to-car contact, three circles per car
export function collide(A, B, onHit) { // A may be CarSim or Rival
  const dx = B.x - A.x, dy = B.y - A.y; if (dx * dx + dy * dy > 26) return; const la = A.g && A.g.nose < 1.6 ? .72 : 1.32, lb = B.g && B.g.nose < 1.6 ? .72 : 1.32, rr = (la < 1 ? .74 : 1) + (lb < 1 ? .74 : 1); const ca = Math.cos(A.h), sa = Math.sin(A.h), cb = Math.cos(B.h), sb = Math.sin(B.h); let best = 0, nx, ny, ra, rb;
  for (const p of [la, 0, -la]) for (const q of [lb, 0, -lb]) { const ex = B.x + cb * q - A.x - ca * p, ey = B.y + sb * q - A.y - sa * p, l = Math.hypot(ex, ey), pen = rr - l; if (pen > best) { best = pen; nx = ex / (l || 1); ny = ey / (l || 1); ra = p; rb = q; } }
  if (best <= 0) return; const mv = (o, k) => { if (o.net) return; const px = nx * best * k, py = ny * best * k; if (o.isP) { o.x += px; o.y += py; } else { const T = o.T, i = o.i; o.s += (px * T.ny[i] - py * T.nx[i]); o.d += px * T.nx[i] + py * T.ny[i]; if (o.s < 0) o.s += T.L; if (o.s >= T.L) o.s -= T.L; o.sync(0.0001); } };
  mv(A, -.5); mv(B, .5); const vel = o => o.isP || o.vx !== undefined ? [o.vx * Math.cos(o.h) - o.vy * Math.sin(o.h), o.vx * Math.sin(o.h) + o.vy * Math.cos(o.h)] : (() => { const T = o.T, i = o.i, w = o.vd + o.kd; return [o.v * T.ny[i] + w * T.nx[i], -o.v * T.nx[i] + w * T.ny[i]]; })();
  const va = vel(A), vb = vel(B), vn = (vb[0] - va[0]) * nx + (vb[1] - va[1]) * ny; if (vn > 0) return; const j = -(1.25) * vn / 2;
  const app = (o, s, lever) => { if (o.net) return; const ix = nx * j * s, iy = ny * j * s; if (o.isP) { const c = Math.cos(o.h), q = Math.sin(o.h); o.vx += ix * c + iy * q; const ly = -ix * q + iy * c; o.vy += ly * .8; o.r += clamp(lever * ly / 2.6, -.9, .9); } else { const T = o.T, i = o.i; o.v = Math.max(0, o.v + ix * T.ny[i] - iy * T.nx[i]); const l = ix * T.nx[i] + iy * T.ny[i]; o.kd += l; o.kyaw += clamp(lever * l * .55, -2.2, 2.2); } };
  app(A, -1, ra); app(B, 1, rb); if (onHit) onHit(-vn, (A.x + B.x) / 2, (A.y + B.y) / 2);
}
