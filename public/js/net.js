// Two-player rooms: joining by code, a shared clock, and the friend's car on this screen.
// Everything travels as "presence" (each player's latest state) over the connection in link.js.
import { CarSim, Rival } from './physics.js';
import { join } from './link.js';
const clamp = (v, a, b) => v < a ? a : v > b ? b : v, num = v => typeof v == 'number' && isFinite(v);
const ABC = 'ABCDEFGHJKMNPQRSTUVWXYZ23456789'; export const CODE = 5;
export const newCode = () => Array.from(crypto.getRandomValues(new Uint8Array(CODE)), b => ABC[b % ABC.length]).join('');
export const cleanCode = s => String(s || '').toUpperCase().replace(/[^A-Z0-9]/g, '').replace(/O/g, '0').slice(0, CODE);
export const r3 = v => Math.round(v * 1000) / 1000;

export class NetError extends Error { }
export class NetRoom {
  static async open(code, host, info, on) {
    let ch; try { ch = await join(code.toLowerCase()); } catch { throw new NetError('unavailable'); }
    const n = new NetRoom(ch, code, host, on); n.send({ p: info, ck: n.ck() });
    if (!host) { const t0 = performance.now(); while (!n.friend) { if (n.full) { n.leave(); throw new NetError('full'); } if (performance.now() - t0 > 10000) { n.leave(); throw new NetError('missing'); } await new Promise(r => setTimeout(r, 120)); } }
    return n;
  }
  constructor(ch, code, host, on) {
    this.ch = ch; this.code = code; this.host = host; this.on = on; this.friend = null; this.friendId = null; this.offset = 0; this.rtt = 0; this.samples = []; this.lastT = -1; this.lastAt = 0; this.closed = false; this.seen = 0;
    this.un = ch.onPeers(c => this.peers(c.peers), () => this.lost()); this.beat = setInterval(() => { if (this.closed) return; this.send({ ck: this.ck() }); if (this.friendId && this.racing && !this.away && performance.now() - this.seen > 6000) this.away = performance.now() - 5001; if (this.friendId && this.away && performance.now() - this.away > 5000) { this.friendId = null; this.friend = null; this.away = 0; this.send({ w: null }); this.on('left'); } }, 350);
  }
  // both players time the start and the race on the host's clock
  now() { return performance.now() + (this.host ? 0 : this.offset); }
  ck() { const t = performance.now(); return { t: r3(t), e: this.lastT, d: this.lastT < 0 ? 0 : r3(t - this.lastAt) }; }
  send(o) { if (!this.closed) { const p = this.ch.presence(o); p && p.catch && p.catch(() => { }); } }
  peers(list) {
    if (this.closed) return; const me = list.find(p => p.sameTab), others = list.filter(p => !p.sameTab && p.kind != 'agent' && p.presence && p.presence.p && typeof p.presence.p == 'object');
    let f = this.friendId && others.find(p => p.peer == this.friendId);
    if (!f && !this.friendId) { f = this.host ? others.find(p => !p.presence.p.host) : others.find(p => p.presence.p.host); if (f && !this.host && f.presence.w && me && f.presence.w != me.peer) { this.full = true; return; } if (f) { this.friendId = f.peer; this.last = null; if (this.host) this.send({ w: f.peer }); } }
    if (!f) { if (this.friendId && !this.away) this.away = performance.now(); return; } if (f.presence === this.last) return; this.away = 0; const first = !this.friend; this.last = this.friend = f.presence; this.clock(f.presence.ck); this.seen = performance.now(); if (first) this.on('joined'); this.on('update', f.presence);
  }
  clock(c) { // the quickest recent round trip gives the best estimate of the clock difference
    if (!c || !num(c.t) || c.t == this.lastT) return; const R = performance.now(); this.lastT = c.t; this.lastAt = R; if (!num(c.e) || !num(c.d) || c.e < 0) return; const rtt = R - c.e - c.d; if (rtt < 0 || rtt > 3000) return; this.samples.push([rtt, c.t - (R - rtt / 2)]); if (this.samples.length > 40) this.samples.shift(); const b = this.samples.reduce((a, x) => x[0] < a[0] ? x : a); this.rtt = b[0]; const want = b[1]; this.offset = this.samples.length < 6 || Math.abs(want - this.offset) > 250 ? want : this.offset + (want - this.offset) * .1;
  }
  lost() { if (!this.closed) { this.leave(); this.on('closed'); } }
  leave() { if (this.closed) return; this.closed = true; clearInterval(this.beat); try { this.un(); } catch { } try { const p = this.ch.leave(); p && p.catch && p.catch(() => { }); } catch { } }
}

// the friend's car: predicted forward from its last report, then eased onto the true path
export class Remote {
  constructor(T, spec) { const s = new CarSim(T, spec); Object.assign(this, s); this.net = true; this.v = 0; this.vd = this.kd = 0; this.s = this.d = this.i = 0; this.tgt = null; this.ghost = false; }
  place(s, d) { CarSim.prototype.place.call(this, s, d, 0); this.after(); }
  rpmAt(g) { return CarSim.prototype.rpmAt.call(this, g); }
  track() { CarSim.prototype.track.call(this); }
  after() { this.s = this.loc.s; this.d = this.loc.d; this.i = this.loc.i; this.v = Math.max(0, this.vx); }
  push(a) { if (Array.isArray(a) && a.length >= 19 && a.every(num) && (!this.tgt || a[0] > this.tgt[0])) this.tgt = a; }
  step(dt, now) {
    const a = this.tgt; if (!a) return; const age = clamp((now - a[0]) / 1000, 0, .4); this.ghost = now - a[0] > 1500; this.r = a[6]; const h1 = a[3] + a[6] * age, c = Math.cos(h1), s = Math.sin(h1); this.vx += (clamp(a[4], -40, 130) - this.vx) * Math.min(1, dt * 14); this.vy += (clamp(a[5], -60, 60) - this.vy) * Math.min(1, dt * 14);
    const hm = a[3] + a[6] * age * .5, cm = Math.cos(hm), sm = Math.sin(hm), tx = a[1] + (a[4] * cm - a[5] * sm) * age, ty = a[2] + (a[4] * sm + a[5] * cm) * age, k = 1 - Math.exp(-dt * 10); const stop = this.ghost ? 0 : 1;
    this.x += (this.vx * c - this.vy * s) * dt * stop; this.y += (this.vx * s + this.vy * c) * dt * stop; const ex = tx - this.x, ey = ty - this.y; if (ex * ex + ey * ey > 225) { this.x = tx; this.y = ty; this.h = h1; this.loc.near = -1; } else { this.x += ex * k; this.y += ey * k; }
    const dh = h1 - this.h; this.h += Math.atan2(Math.sin(dh), Math.cos(dh)) * k; const m = Math.min(1, dt * 12); this.steer += (clamp(a[7], -.7, .7) - this.steer) * m; this.thr = a[8]; this.brk = a[9]; this.rpm += (clamp(a[10], 0, 14000) - this.rpm) * m; this.gear = a[11]; this.slide = clamp(a[12], 0, 1); this.wheelLock = a[13] > .3; this.slipF = 0; const ax = this.vx - (this.pvx === undefined ? this.vx : this.pvx); this.pvx = this.vx; this.ax += (clamp(ax / dt, -30, 20) - this.ax) * Math.min(1, dt * 8); this.spin += this.vx / .35 * dt; this.track(); this.after();
  }
  get sNow() { return this.s; } get dNow() { return this.d; } get vNow() { return this.v; }
}
export const packCar = (o, e, t) => [r3(t), r3(o.x), r3(o.y), r3(o.h), r3(o.vx !== undefined ? o.vx : o.v), r3(o.vx !== undefined ? o.vy : 0), r3(o.r || 0), r3(o.steer), r3(o.thr || 0), r3(o.brk || 0), Math.round(o.rpm), o.gear, r3(o.slide || 0), r3(o.hbv || 0), r3(e.prog), e.laps, r3(e.best), r3(e.last), r3(e.done)];

// a computer rival: the host drives it, the guest follows the host's reports
export class NetRival extends Rival {
  push(a, t) { if (Array.isArray(a) && a.length >= 9 && a.every(num) && t > (this.tt || 0)) { this.tgt = a; this.tt = t; } }
  follow(dt, now) { const a = this.tgt; if (!a) return; const L = this.T.L, age = clamp((now - this.tt) / 1000, 0, .4), k = 1 - Math.exp(-dt * 8); this.v += (clamp(a[2], 0, 130) - this.v) * Math.min(1, dt * 14); this.s += this.v * dt; let e = a[0] + a[2] * age - this.s; e = ((e + L * 1.5) % L) - L / 2; this.s += Math.abs(e) > 20 ? e : e * k; this.s = ((this.s % L) + L) % L; const pd = this.d; this.d += (clamp(a[1], -40, 40) - this.d) * k; this.vd += ((this.d - pd) / dt - this.vd) * Math.min(1, dt * 6); this.dyaw += (clamp(a[3], -.7, .7) - this.dyaw) * k; this.brk = a[4]; this.spin += this.v / .35 * dt; let g = 1; const c = this.c; while (g < 6 && this.v / .352 * c.gears[g - 1] * c.final * 9.549 > c.red * .95) g++; this.gear = g; const r = Math.max(c.idle, this.v / .352 * c.gears[g - 1] * c.final * 9.549); this.rpm += (r - this.rpm) * Math.min(1, dt * 14); this.sync(dt); }
}
export const packRival = (o, e) => [r3(o.s), r3(o.d), r3(o.v), r3(o.dyaw), o.brk, r3(e.prog), e.laps, r3(e.best), r3(e.done)];
