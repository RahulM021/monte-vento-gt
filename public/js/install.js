// "Install": uses the browser's own prompt where there is one, and shows the steps where there is not (iPhone).
let ask = null; const redraw = new Set();
addEventListener('beforeinstallprompt', e => { e.preventDefault(); ask = e; redraw.forEach(f => f()); });
addEventListener('appinstalled', () => { ask = null; done = true; redraw.forEach(f => f()); });
let done = false; const standalone = () => matchMedia('(display-mode: standalone)').matches || matchMedia('(display-mode: fullscreen)').matches && !document.fullscreenElement && !document.webkitFullscreenElement || navigator.standalone === true;
const ua = navigator.userAgent, ios = /iPhone|iPad|iPod/.test(ua) || (navigator.platform == 'MacIntel' && navigator.maxTouchPoints > 1), android = /Android/.test(ua);
const STEPS = ios ? ['Tap the Share button in your browser.', 'Choose “Add to Home Screen”. You may need to scroll down, or tap “More”.', 'Tap Add. The game appears next to your apps.'] : ['Open your browser’s menu (the three dots).', 'Choose “Install app” or “Add to Home screen”.', 'Confirm. The game appears next to your apps.'];
export function setupInstall($) {
  const bs = document.querySelectorAll('.inst'), installed = standalone(); const show = () => bs.forEach(b => { b.hidden = done || installed || !(ask || ios || android); if (b.closest('[data-t]')) b.textContent = ios || android ? 'Install on this phone' : 'Install on this computer'; }); redraw.add(show); show();
  bs.forEach(b => b.onclick = async () => { if (ask) { const a = ask; ask = null; a.prompt(); try { await a.userChoice; } catch { } show(); return; } $('hsteps').replaceChildren(...STEPS.map(t => { const l = document.createElement('li'); l.textContent = t; return l; })); $('howto').hidden = false; $('hok').focus(); }); $('hok').onclick = () => { $('howto').hidden = true; };
}
// keep what has been loaded, so the installed game opens without internet
if ('serviceWorker' in navigator && isSecureContext) navigator.serviceWorker.register('sw.js').then(() => navigator.serviceWorker.ready).then(r => setTimeout(() => r.active.postMessage({ keep: performance.getEntriesByType('resource').map(e => e.name).filter(u => u.startsWith(location.origin)) }), 4000)).catch(() => { });
