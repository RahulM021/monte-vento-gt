// All sound is synthesised: engine loops are built from firing-order harmonics, then crossfaded by rpm.
const VOICE = {
  flat8: { ord: 4, half: .10, bright: 1.05, form: [[170, 1.0, 120], [520, .9, 260], [1500, .55, 700], [3300, .28, 1400]] },
  cross8: { ord: 4, half: .55, bright: .70, form: [[95, 1.5, 70], [260, 1.0, 160], [820, .5, 420], [2100, .18, 900]] },
  v6t: { ord: 3, half: .16, bright: .95, form: [[150, 1.1, 110], [430, 1.0, 220], [1250, .55, 600], [2900, .30, 1500]] },
  v10: { ord: 5, half: .06, bright: 1.7, form: [[260, .7, 180], [900, 1.0, 420], [2600, .95, 1100], [5200, .55, 1900]] },
  i4t: { ord: 2, half: .20, bright: .85, form: [[120, 1.2, 90], [360, 1.1, 200], [1050, .7, 480], [2600, .32, 1200]] },
  flat6: { ord: 3, half: .22, bright: 1.2, form: [[210, .9, 130], [640, 1.0, 300], [1900, .7, 800], [4200, .34, 1700]] },
};
const RPMS = [1200, 2300, 3600, 5000, 6500, 8200, 10400];

export class Sound {
  constructor() { this.ok = false; this.muted = false; }
  start() {
    if (this.ok) { this.ctx.resume(); return; } const C = window.AudioContext || window.webkitAudioContext; if (!C) return;
    const x = this.ctx = new C(); this.out = x.createGain(); this.out.gain.value = .0; const cp = x.createDynamicsCompressor(); cp.threshold.value = -14; cp.ratio.value = 5; this.out.connect(cp); cp.connect(x.destination); this.out.gain.linearRampToValueAtTime(this.muted ? 0 : .8, x.currentTime + .6);
    this.sfx = x.createGain(); this.sfx.connect(this.out); this.noise = this.mkNoise(2.5); this.loops = {}; this.skid = this.loopNoise('bandpass', 1050, 2.2, 0); this.skid2 = this.loopNoise('bandpass', 1720, 7, 0); this.wind = this.loopNoise('lowpass', 620, .4, 0); this.dirt = this.loopNoise('lowpass', 190, .1, 0); this.crowd = this.loopNoise('bandpass', 720, .7, 0); this.scr = this.loopNoise('bandpass', 2900, 1.5, 0);
    const k = x.createOscillator(), kg = x.createGain(); k.type = 'triangle'; k.frequency.value = 30; const kf = x.createBiquadFilter(); kf.frequency.value = 95; k.connect(kf); kf.connect(kg); kg.gain.value = 0; kg.connect(this.sfx); k.start(); this.kerb = { o: k, g: kg.gain }; this.ok = true; this.loadFun();
  }
  mkNoise(sec) { const x = this.ctx, b = x.createBuffer(1, x.sampleRate * sec | 0, x.sampleRate), d = b.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1; return b; }
  loopNoise(type, f, q, g) { const x = this.ctx, s = x.createBufferSource(), fl = x.createBiquadFilter(), gn = x.createGain(); s.buffer = this.noise; s.loop = true; fl.type = type; fl.frequency.value = f; fl.Q.value = q; gn.gain.value = g; s.connect(fl); fl.connect(gn); gn.connect(this.sfx); s.start(0, Math.random() * 2); return { g: gn.gain, f: fl.frequency, s }; }
  engineLoop(kind, rpm, load) {
    const key = kind + rpm + load; if (this.loops[key]) return this.loops[key]; const x = this.ctx, V = VOICE[kind], sr = x.sampleRate, f0 = rpm / 120, cyc = Math.max(4, Math.round(f0 * .55)), len = Math.round(cyc / f0 * sr), b = x.createBuffer(1, len, sr), d = b.getChannelData(0); let seed = rpm + kind.length * 77; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
    const HM = Math.min(220, Math.floor(8500 / f0)), step = 2 * Math.PI * cyc / len;
    for (let k = 1; k <= HM; k++) {
      const f = k * f0, fire = V.ord * 2, on = k % fire == 0 ? 1 : k % V.ord == 0 ? .30 + V.half * .4 : V.half * .42 * (.5 + rnd()); let amp = 0; for (const [c, a, w] of V.form) amp += a * Math.exp(-(((f - c) / w) ** 2)); amp += .20 / (1 + f / 700); amp *= on * (load ? 1 / (1 + f / (3000 * V.bright)) : 1 / (1 + (f / 650) ** 1.7)); if (amp < .002) continue;
      const ph = rnd() * 6.283, w = step * k; let s = Math.sin(ph), c = Math.cos(ph); const sw = Math.sin(w), cw = Math.cos(w); for (let i = 0; i < len; i++) { d[i] += s * amp; const t = s * cw + c * sw; c = c * cw - s * sw; s = t; }
    }
    // intake / exhaust rasp locked to the firing pulses
    let lp = 0; const fl = V.ord * 2 * cyc; for (let i = 0; i < len; i++) { const p = (i / len * fl) % 1, e = Math.exp(-p * 5); lp += ((Math.random() * 2 - 1) - lp) * .35; d[i] += lp * e * (load ? .9 : .35); }
    let m = 0; for (let i = 0; i < len; i++) m = Math.max(m, Math.abs(d[i])); const drv = load ? 2.3 : 1.2; for (let i = 0; i < len; i++) d[i] = Math.tanh(d[i] / m * drv) * .75; for (let i = 0; i < 64; i++) { const t = i / 64; d[len - 64 + i] = d[len - 64 + i] * (1 - t) + d[i] * t * 0 + d[len - 64 + i] * t; } return this.loops[key] = b;
  }
  engine(kind, full) {
    const x = this.ctx, g = x.createGain(), f = x.createBiquadFilter(), p = x.createStereoPanner ? x.createStereoPanner() : null; g.gain.value = 0; f.type = 'lowpass'; f.frequency.value = 9000; f.connect(g); if (p) { g.connect(p); p.connect(this.sfx); } else g.connect(this.sfx); const L = [];
    const set = full ? RPMS : [2300, 5000, 7600, 10400]; for (const r of set) for (const ld of full ? [1, 0] : [1]) { const s = x.createBufferSource(), gg = x.createGain(); s.buffer = this.engineLoop(kind, r, ld); s.loop = true; gg.gain.value = 0; s.connect(gg); gg.connect(f); s.start(0, Math.random() * .2); L.push({ s, g: gg.gain, r, ld }); }
    return { set: (rpm, thr, vol, pan, dop = 1) => { const t = x.currentTime, n = set.length; let i = 0; while (i < n - 2 && rpm > set[i + 1]) i++; const u = Math.max(0, Math.min(1, (rpm - set[i]) / (set[i + 1] - set[i]))); for (const l of L) { const w = l.r == set[i] ? Math.cos(u * 1.5708) : l.r == set[i + 1] ? Math.sin(u * 1.5708) : 0, q = full ? (l.ld ? .18 + .82 * thr : .95 * (1 - thr)) : 1; l.g.setTargetAtTime(w * q, t, .025); if (w) l.s.playbackRate.setTargetAtTime(rpm / l.r * dop, t, .018); } g.gain.setTargetAtTime(vol, t, .04); f.frequency.setTargetAtTime(full ? 2600 + 9000 * thr * (.4 + rpm / 9000) : 700 + 5200 * Math.min(1, vol * 4), t, .05); if (p) p.pan.setTargetAtTime(pan || 0, t, .05); }, stop: () => { L.forEach(l => l.s.stop()); g.disconnect(); } };
  }
  burst(f, q, dur, vol, type = 'bandpass', f2) { if (!this.ok) return; const x = this.ctx, t = x.currentTime, s = x.createBufferSource(), fl = x.createBiquadFilter(), g = x.createGain(); s.buffer = this.noise; fl.type = type; fl.frequency.setValueAtTime(f, t); if (f2) fl.frequency.exponentialRampToValueAtTime(f2, t + dur); fl.Q.value = q; g.gain.setValueAtTime(vol, t); g.gain.exponentialRampToValueAtTime(.0008, t + dur); s.connect(fl); fl.connect(g); g.connect(this.sfx); s.start(t, Math.random() * 2, dur + .05); }
  tone(f, dur, vol, type = 'sine', f2) { if (!this.ok) return; const x = this.ctx, t = x.currentTime, o = x.createOscillator(), g = x.createGain(); o.type = type; o.frequency.setValueAtTime(f, t); if (f2) o.frequency.exponentialRampToValueAtTime(f2, t + dur); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(vol, t + .008); g.gain.setValueAtTime(vol, t + dur * .7); g.gain.exponentialRampToValueAtTime(.0008, t + dur); o.connect(g); g.connect(this.sfx); o.start(t); o.stop(t + dur + .05); }
  // Indian theme: a dhol beat with a plucked melody in the menu, a drum roll at the start and finish, and a lorry horn
  dhol(t, k, v, out = this.sfx) { const x = this.ctx, lo = k == 'dha' || k == 'ge', hi = k != 'ge'; if (lo) { const o = x.createOscillator(), g = x.createGain(); o.frequency.setValueAtTime(128, t); o.frequency.exponentialRampToValueAtTime(62, t + .16); g.gain.setValueAtTime(v, t); g.gain.exponentialRampToValueAtTime(.001, t + .34); o.connect(g); g.connect(out); o.start(t); o.stop(t + .36); }
    if (hi) { const s = x.createBufferSource(), f = x.createBiquadFilter(), g = x.createGain(), o = x.createOscillator(), h = x.createGain(); s.buffer = this.noise; f.type = 'bandpass'; f.frequency.value = 2100; f.Q.value = 1.3; g.gain.setValueAtTime(v * .55, t); g.gain.exponentialRampToValueAtTime(.001, t + .055); s.connect(f); f.connect(g); g.connect(out); s.start(t, Math.random() * 2, .08); o.type = 'triangle'; o.frequency.setValueAtTime(410, t); o.frequency.exponentialRampToValueAtTime(330, t + .08); h.gain.setValueAtTime(v * .4, t); h.gain.exponentialRampToValueAtTime(.001, t + .1); o.connect(h); h.connect(out); o.start(t); o.stop(t + .12); } }
  pluck(t, f, v, out) { // string model rendered once per pitch
    const x = this.ctx, sr = x.sampleRate; this.str ||= {}; let b = this.str[f]; if (!b) { const n = Math.round(sr / f), len = sr * 1.5 | 0; b = this.str[f] = x.createBuffer(1, len, sr); const d = b.getChannelData(0); for (let i = 0; i < n; i++) d[i] = Math.random() * 2 - 1; for (let i = n; i < len; i++) d[i] = (d[i - n] * .52 + d[i - n + (i > n ? -1 : 0)] * .48) * .9965; for (let i = 0; i < len; i++) d[i] = Math.tanh(d[i] * 2.2 * (1 + .5 * Math.sin(i / sr * 6.3 * 5))) * .6 * Math.min(1, (len - i) / 4000); }
    const s = x.createBufferSource(), g = x.createGain(); s.buffer = b; g.gain.value = v; s.connect(g); g.connect(out); s.playbackRate.setValueAtTime(.965, t); s.playbackRate.linearRampToValueAtTime(1, t + .07); s.start(t); }
  music(on) {
    if (!this.ok || !!this.mt == !!on) return; const x = this.ctx; if (!on) { clearInterval(this.mt); this.mt = 0; const g = this.mg; g.gain.cancelScheduledValues(x.currentTime); g.gain.setTargetAtTime(0, x.currentTime, .12); setTimeout(() => g.disconnect(), 900); return; }
    const g = this.mg = x.createGain(); g.gain.value = 0; g.gain.setTargetAtTime(.42, x.currentTime, .5); g.connect(this.out); const BEAT = 60 / 104 / 3, PAT = ['dha', 0, 'ti', 'ge', 0, 'ti', 'ta', 0, 'ti', 'ge', 0, 'dha'], SA = 220, R = [1, 9 / 8, 5 / 4, 3 / 2, 5 / 3, 2, 9 / 4, 5 / 2]; let n = 0, t = x.currentTime + .1;
    const TUNE = [[5, 4, 3, 4, 5, -1, 6, 5], [4, 3, 2, 3, 4, -1, 3, 2], [0, 1, 2, 3, 2, -1, 1, 0], [2, 3, 4, 5, 7, 6, 5, -1]];
    const drone = [SA / 2, SA * .75, SA].map((f, i) => { const o = x.createOscillator(), a = x.createGain(), l = x.createBiquadFilter(); o.type = 'sawtooth'; o.frequency.value = f * (1 + (i - 1) * .0012); l.frequency.value = 620; a.gain.value = .035; o.connect(l); l.connect(a); a.connect(g); o.start(); return o; });
    const tick = () => { if (x.state != 'running') return; if (t < x.currentTime) t = x.currentTime + .05; while (t < x.currentTime + .3) { const p = PAT[n % 12]; if (p) this.dhol(t + (Math.random() - .5) * .006, p, (n % 12 == 0 ? .75 : .5), g); if (n % 3 == 0) { const q = n / 3, ph = TUNE[(q >> 3) % 4][q % 8]; if (ph >= 0 && (q >> 5) % 4 != 3) this.pluck(t, Math.round(SA * R[ph] * 100) / 100, .34, g); } n++; t += BEAT; } };
    this.mt = setInterval(tick, 90); const d = this.mg.disconnect.bind(this.mg); this.mg.disconnect = () => { drone.forEach(o => o.stop()); d(); }; tick();
  }
  roll(big) { if (!this.ok) return; const t = this.ctx.currentTime + .02, P = big ? ['dha', 'ti', 'ta', 'ti', 'dha', 'ti', 'ta', 'ti', 'dha', 0, 'dha', 0, 'dha'] : ['ti', 'ta', 'ti', 'ta', 'dha', 0, 'dha']; P.forEach((p, i) => p && this.dhol(t + i * .115, p, .85)); }
  horn() { // the musical air horn of a highway lorry
    if (!this.ok || this.ctx.currentTime < (this.hn || 0)) return; const x = this.ctx, t0 = x.currentTime, N = [[523, .12], [659, .12], [784, .12], [659, .12], [523, .12], [784, .34]]; let t = t0; for (const [f, d] of N) { for (const m of [1, 1.006, 1.5]) { const o = x.createOscillator(), g = x.createGain(), l = x.createBiquadFilter(); o.type = 'sawtooth'; o.frequency.value = f * m; l.type = 'bandpass'; l.frequency.value = 1500; l.Q.value = .6; g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(.13, t + .012); g.gain.setValueAtTime(.13, t + d - .03); g.gain.linearRampToValueAtTime(0, t + d); o.connect(l); l.connect(g); g.connect(this.sfx); o.start(t); o.stop(t + d + .02); } t += d + .012; } this.hn = t; }
  // recorded clips for crashes and defeats: one at a time, so a messy corner does not turn into noise
  loadFun() { this.fun = {}; for (const k of ['wall', 'car', 'lose', 'first', 'win']) fetch('assets/fun_' + k + '.mp3').then(r => { if (!r.ok) throw 0; return r.arrayBuffer(); }).then(b => this.ctx.decodeAudioData(b)).then(b => { this.fun[k] = b; }).catch(() => { }); }
  clip(k, wait = 0, rate = 1) {
    const b = this.ok && this.fun[k], x = this.ctx; if (!b) return false; const t = x.currentTime; if (k != 'lose' && k != 'win' && rate == 1 && t < (this.funT || 0) && (this.funK != 'first' || k == 'first')) return false; // the leader's tune gives way to a crash
    const over = rate != 1 && this.funS && this.funK == 'win'; if (over) { const w = this.funG.gain; w.setTargetAtTime(.12, t, .08); w.setTargetAtTime(.8, t + wait + b.duration / rate - .5, .25); } else this.stopClip(); // the replay's scream plays over the winner's song
    const s = x.createBufferSource(), g = x.createGain(); s.buffer = b; g.gain.value = k == 'first' ? .7 : k == 'win' ? .8 : .95; s.playbackRate.value = rate; s.connect(g); g.connect(this.out); s.start(t + wait); this.played = (this.played || []).concat(k).slice(-20); if (over) { s.onended = () => g.disconnect(); return true; } this.funS = s; this.funG = g; this.funK = k; this.funT = t + wait + b.duration / rate + (k == 'first' ? 0 : 1.2); s.onended = () => { g.disconnect(); if (this.funS === s) this.funS = null; }; return true;
  }
  fadeClip(k) { if (this.funS && this.funK == k) { const s = this.funS, t = this.ctx.currentTime; this.funG.gain.setTargetAtTime(0, t, .12); try { s.stop(t + .6); } catch { } this.funS = null; this.funT = t + .3; } }
  stopClip() { if (this.funS) { try { this.funS.stop(); } catch { } this.funS = null; } this.funT = 0; }
  hit(v) { const nw = performance.now(); if (nw - (this.lastHit || 0) < 220) return; this.lastHit = nw; const a = Math.min(1, v / 14); this.burst(420, .7, .28 + a * .3, .22 + a * .7, 'lowpass', 90); this.burst(2300, 1.2, .16 + a * .2, .05 + a * .24); this.tone(82, .2, .3 * a + .04, 'sine', 40); }
  shift(up) { this.burst(up ? 1500 : 900, 1, .06, .22); if (up) this.burst(210, 1.2, .13, .55, 'lowpass', 90); }
  pop() { this.burst(300 + Math.random() * 300, .9, .09, .8, 'lowpass', 120); }
  beep(hi) { this.tone(hi ? 1046 : 523, hi ? .7 : .22, .22, 'triangle'); }
  set(k, v, f, slow = .05) { const t = this.ctx.currentTime, o = this[k]; o.g.setTargetAtTime(v, t, slow); if (f) (o.f || o.o.frequency).setTargetAtTime(f, t, slow); }
  mute(m) { this.muted = m; if (this.ok) this.out.gain.setTargetAtTime(m ? 0 : .8, this.ctx.currentTime, .05); }
  pause(p) { if (this.ok) p ? this.ctx.suspend() : this.ctx.resume(); }
}
