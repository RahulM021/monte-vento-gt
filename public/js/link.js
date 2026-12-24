// The connection between two players on a public website: no accounts and no server of our own.
// The room code names a channel on public MQTT brokers. Once the players find each other there they
// open a direct WebRTC link; the broker keeps carrying the race if the direct link cannot be made.
const BROKERS = ['wss://broker.emqx.io:8084/mqtt', 'wss://broker.hivemq.com:8884/mqtt'];
const ICE = { iceServers: [{ urls: ['stun:stun.l.google.com:19302', 'stun:stun.cloudflare.com:3478'] }] };
const enc = new TextEncoder(), dec = new TextDecoder();
const str = s => { const b = enc.encode(s); return [b.length >> 8, b.length & 255, ...b]; };
const packet = (type, body) => { const len = []; let n = body.length; do { len.push(n % 128 | (n > 127 ? 128 : 0)); n = Math.floor(n / 128); } while (n); return new Uint8Array([type, ...len, ...body]); };

// just enough of MQTT 3.1.1: connect, subscribe to one topic, publish to it, stay alive
function broker(url, topic, id, onText, onState) {
  let ws, ready = false, closed = false, buf = [], ping, retry;
  const open = () => {
    if (closed) return; buf = []; try { ws = new WebSocket(url, 'mqtt'); } catch { return; } ws.binaryType = 'arraybuffer'; const sock = ws;
    ws.onopen = () => sock.send(packet(0x10, [...str('MQTT'), 4, 2, 0, 30, ...str('mvgt-' + id)]));
    ws.onmessage = e => {
      for (const b of new Uint8Array(e.data)) buf.push(b);
      for (;;) {
        let n = 0, m = 1, i = 1; for (; ; i++) { if (i >= buf.length || i > 4) return; n += (buf[i] & 127) * m; m *= 128; if (!(buf[i] & 128)) break; }
        const start = i + 1; if (n > 65536) return sock.close(); if (buf.length < start + n) return;
        const type = buf[0] >> 4, body = buf.slice(start, start + n); buf = buf.slice(start + n);
        if (type == 2) { if (body[1]) return sock.close(); sock.send(packet(0x82, [0, 1, ...str(topic), 0])); }
        else if (type == 9) { ready = true; onState(); clearInterval(ping); ping = setInterval(() => sock.readyState == 1 && sock.send(packet(0xc0, [])), 10000); }
        else if (type == 3) { const tl = body[0] * 256 + body[1]; onText(dec.decode(new Uint8Array(body.slice(2 + tl)))); }
      }
    };
    ws.onclose = () => { if (sock !== ws) return; ready = false; clearInterval(ping); onState(); if (!closed) retry = setTimeout(open, 1500); };
  };
  open();
  return {
    get ready() { return ready; },
    publish(text) { if (ready && ws.readyState == 1 && ws.bufferedAmount < 30000) ws.send(packet(0x30, [...str(topic), ...enc.encode(text)])); },
    wake() { if (!closed && (!ws || ws.readyState > 1)) { clearTimeout(retry); open(); } },
    close() { closed = true; clearTimeout(retry); clearInterval(ping); try { ws.close(); } catch { } }
  };
}

// the same shape as the room the game was written against: presence, onPeers, leave
export async function join(room) {
  const me = Array.from(crypto.getRandomValues(new Uint8Array(8)), b => b.toString(16).padStart(2, '0')).join('');
  const topic = 'mvgt-gt/v1/' + room, peers = new Map(), subs = new Set();
  let mine = {}, seq = 0, dirty = false, left = false, lastRelay = 0, lost = null, downSince = 0, links = [];
  const list = () => [{ peer: me, sameTab: true, presence: mine }, ...[...peers].filter(([, p]) => p.presence).map(([peer, p]) => ({ peer, sameTab: false, presence: p.presence }))];
  const fire = () => subs.forEach(f => f({ peers: list() }));
  const relay = o => { const t = JSON.stringify(o); links.forEach(l => l.publish(t)); };
  const peer = id => { let p = peers.get(id); if (!p) { if (peers.size >= 8) return null; peers.set(id, p = { seq: 0, at: performance.now(), direct: 0, pc: null, dc: null, wait: [], tries: 0, next: 0, presence: null }); } return p; };
  const drop = id => { const p = peers.get(id); if (!p) return; try { p.pc && p.pc.close(); } catch { } peers.delete(id); fire(); };

  const channel = (p, id, dc) => { p.dc = dc; dc.onmessage = e => got(e.data, id); };
  const connect = (p, id) => {
    try { p.pc && p.pc.close(); } catch { } p.dc = null; p.wait = []; p.tries++; p.next = performance.now() + 9000;
    if (!window.RTCPeerConnection) return null; const pc = p.pc = new RTCPeerConnection(ICE);
    pc.onicecandidate = e => e.candidate && relay({ f: me, to: id, ice: e.candidate });
    pc.ondatachannel = e => channel(p, id, e.channel);
    return pc;
  };
  const offer = async (p, id) => { try { const pc = connect(p, id); if (!pc) return; channel(p, id, pc.createDataChannel('race', { ordered: false, maxRetransmits: 0 })); await pc.setLocalDescription(await pc.createOffer()); relay({ f: me, to: id, sdp: pc.localDescription }); } catch { } };
  const signal = async (p, id, m) => {
    try {
      if (m.sdp && m.sdp.type == 'offer') { if (p.offer == m.sdp.sdp) return; p.offer = m.sdp.sdp; const early = p.pc ? [] : p.wait, pc = connect(p, id); if (!pc) return; await pc.setRemoteDescription(m.sdp); await pc.setLocalDescription(await pc.createAnswer()); relay({ f: me, to: id, sdp: pc.localDescription }); for (const c of early.concat(p.wait)) await pc.addIceCandidate(c).catch(() => { }); }
      else if (m.sdp && p.pc && p.pc.signalingState == 'have-local-offer') { await p.pc.setRemoteDescription(m.sdp); for (const c of p.wait) await p.pc.addIceCandidate(c).catch(() => { }); }
      else if (m.ice) { if (p.pc && p.pc.remoteDescription) await p.pc.addIceCandidate(m.ice).catch(() => { }); else if (p.wait.length < 40) p.wait.push(m.ice); }
    } catch { }
  };

  function got(text, via) {
    if (left || text.length > 8192) return; let m; try { m = JSON.parse(text); } catch { return; }
    if (!m || typeof m.f != 'string' || m.f == me || m.f.length > 32 || via && m.f != via || m.to && m.to != me) return;
    if (m.bye) return drop(m.f);
    const p = peer(m.f); if (!p) return; const now = performance.now(); p.at = now; if (via) p.direct = now;
    if (m.sdp || m.ice) return signal(p, m.f, m);
    if (!(m.n > p.seq) || !m.p || typeof m.p != 'object') return; p.seq = m.n; const fresh = !p.presence; p.presence = m.p; if (fresh) dirty = true; fire();
  }

  const send = () => {
    const now = performance.now(), text = JSON.stringify({ f: me, n: ++seq, p: mine }); let all = peers.size > 0;
    for (const p of peers.values()) { if (p.dc && p.dc.readyState == 'open') { if (p.dc.bufferedAmount < 30000) try { p.dc.send(text); } catch { } if (now - p.direct > 1500) all = false; } else all = false; }
    // with a healthy direct link the broker only needs an occasional copy
    if (!all || now - lastRelay > 500) { lastRelay = now; links.forEach(l => l.publish(text)); }
  };
  const flush = setInterval(() => { if (dirty) { dirty = false; send(); } }, 33);
  const beat = setInterval(() => {
    const now = performance.now(); dirty = true;
    for (const [id, p] of peers) {
      if (now - p.at > 45000) { drop(id); continue; }
      const up = p.dc && p.dc.readyState == 'open'; if (p.presence && me < id && !up && p.tries < 3 && now > p.next) offer(p, id);
    }
    if (links.some(l => l.ready) || [...peers.values()].some(p => now - p.direct < 3000)) downSince = 0; else if (!downSince) downSince = now; else if (now - downSince > 20000 && lost) lost();
  }, 700);
  const bye = () => { relay({ f: me, bye: 1 }); };
  const wake = () => { if (!document.hidden) { links.forEach(l => l.wake()); dirty = true; } };
  addEventListener('pagehide', bye); document.addEventListener('visibilitychange', wake);
  const close = () => { left = true; clearInterval(flush); clearInterval(beat); removeEventListener('pagehide', bye); document.removeEventListener('visibilitychange', wake); for (const p of peers.values()) try { p.pc && p.pc.close(); } catch { } setTimeout(() => links.forEach(l => l.close()), 150); };

  await new Promise((ok, fail) => {
    const timer = setTimeout(() => { close(); fail(new Error('offline')); }, 10000);
    links = (window.MVGT_BROKERS || BROKERS).map(url => broker(url, topic, me, t => got(t), () => { if (links.some(l => l.ready)) { clearTimeout(timer); dirty = true; ok(); } }));
  });
  return {
    presence(o) { for (const k in o) { if (o[k] === null) delete mine[k]; else mine[k] = JSON.parse(JSON.stringify(o[k])); } dirty = true; },
    onPeers(f, onLost) { subs.add(f); lost = onLost; setTimeout(() => !left && fire(), 0); return () => { subs.delete(f); lost = null; }; },
    leave() { if (left) return; bye(); close(); },
    direct: () => [...peers.values()].some(p => p.dc && p.dc.readyState == 'open' && performance.now() - p.direct < 2000)
  };
}
