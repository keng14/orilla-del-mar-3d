/* Sound for the showroom. The loops in snd/ are our own synthesis (sound_synth.js in the project), so there is nothing to license.
   3D scene and walks: waves, wind, water and birds (crickets after dark), louder or softer with the camera.
   Pictures and floor plans: a slow lounge piece. A layer is fetched the first time it is needed.
   Browsers only allow sound after the first tap or key. */
(() => {
const AC = window.AudioContext || window.webkitAudioContext;
if (!AC || !window.__app) return;
const { S, L } = window.__app;
const KEY = 'orilla-sound', VOL = { music: .32, waves: .4, wind: .12, water: .19, birds: .17, night: .055 },
  LEN = { music: 64, waves: 42, wind: 29, water: 17, birds: 53, night: 13 }; /* seconds between starts; each file is a little longer and overlaps itself */
let on = true; try { on = localStorage.getItem(KEY) !== 'off' } catch {}
let ctx = null, out = null;
const bufs = {}, bus = {}, want = {};
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));

/* ---------- mixing ---------- */
const NATURE = ['waves', 'wind', 'water', 'birds', 'night'], SEA_Z = 60, WATER = [[-13, .7, 12.5, 9], [3, 32, 7, 8]]; /* fountain, roof pool: x, y, z, reach */
const mix = () => { const w = { music: 0, waves: 0, wind: 0, water: 0, birds: 0, night: 0 }; let muffle = 18000;
  if (S.mode !== '3d' && !S.walk) w.music = 1;
  else { const p = window.__t?.cam?.position; if (!p) return w; const h = S.hour, day = clamp(Math.min((h - 5.5) / 1, (18.8 - h) / .8), 0, 1), inside = !!S.walk && !L[S.walk.k]?.open, d = Math.hypot(Math.max(0, SEA_Z - p.z), p.y * .8), low = 1 / (1 + (p.y / 45) ** 2);
    w.waves = clamp(1.15 / (1 + (d / 60) ** 1.4), .14, 1); w.wind = clamp(.3 + p.y / 55, .3, 1); w.birds = day * (.35 + .65 * low); w.night = (1 - day) * low;
    w.water = Math.min(1, WATER.reduce((s, [x, y, z, r]) => s + 1 / (1 + ((p.x - x) ** 2 + (p.y - y) ** 2 + (p.z - z) ** 2) / r / r), 0)); if (w.water < .03) w.water = 0;
    if (inside) { muffle = 900; for (const k of NATURE) w[k] *= .5 } }
  w.muffle = muffle; return w };
const next = {}, node = (type, set, ...to) => { const n = ctx['create' + type](); for (const k in set) n[k] instanceof AudioParam ? n[k].value = set[k] : n[k] = set[k]; let p = n; for (const d of to) { p.connect(d); p = d } return n };
const start = async k => { bufs[k] = 1; try { const r = await fetch('snd/' + k + '.mp3'); if (!r.ok) throw Error(r.status); const a = await r.arrayBuffer(), b = await new Promise((ok, no) => ctx.decodeAudioData(a, ok, no)); bus[k] = node('Gain', { gain: 0 }, k === 'music' ? out : bus.soft); next[k] = ctx.currentTime + .1; bufs[k] = b } catch (e) { console.warn('sound:', k, e.message) } };
/* queue the next pass well ahead, so a busy page cannot leave a gap */
const queue = () => { for (const k in next) while (next[k] < ctx.currentTime + 5) { const s = ctx.createBufferSource(); s.buffer = bufs[k]; s.connect(bus[k]); s.start(next[k]); next[k] += LEN[k] } };
let busy = false;
const tick = async () => { if (!ctx || !on || document.hidden) return; const w = mix(), now = ctx.currentTime; queue();
  for (const k in VOL) if (bus[k]) { const v = w[k] * VOL[k]; if (Math.abs((want[k] ?? -1) - v) > .004) { want[k] = v; bus[k].gain.setTargetAtTime(v, now, k === 'music' ? 1.1 : .7) } }
  if (w.muffle && want.muffle !== w.muffle) { want.muffle = w.muffle; bus.soft.frequency.setTargetAtTime(w.muffle, now, .4) }
  if (!busy) { const k = Object.keys(VOL).find(k => w[k] > 0 && !bufs[k]); if (k) { busy = true; await start(k); busy = false } } };
const wake = () => { if (!on || document.hidden) return;
  if (!ctx) { ctx = new AC({ latencyHint: 'playback' }); out = node('Gain', { gain: 0 }, node('DynamicsCompressor', { threshold: -10, ratio: 6 }), ctx.destination); bus.soft = node('BiquadFilter', { type: 'lowpass', frequency: 18000, Q: .3 }, out); out.gain.setTargetAtTime(1, 0, .8); setInterval(tick, 250) }
  if (ctx.state !== 'running') ctx.resume().catch(() => {}); tick() };

/* ---------- button ---------- */
const css = document.createElement('style'); css.textContent = '#snd{position:fixed;width:44px;height:44px;padding:11px;border-radius:50%;background:#141a30d9;color:#fff;z-index:3;box-shadow:0 2px 10px #0d162a55}#snd svg{display:block;width:22px;height:22px;fill:none;stroke:currentColor;stroke-width:1.9;stroke-linecap:round;stroke-linejoin:round}#snd .mu{display:none}#snd[aria-pressed=false] .so{display:none}#snd[aria-pressed=false] .mu{display:block}'; document.head.append(css);
const btn = document.createElement('button'); btn.id = 'snd'; btn.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 9.500v5h3.500L12 18.500v-13L7.500 9.500z"/><path class="so" d="M15.500 9.200a4 4 0 0 1 0 5.600M18.200 6.500a8 8 0 0 1 0 11"/><path class="mu" d="m16 9.500 5 5M21 9.500l-5 5"/></svg>'; document.body.append(btn);
const NAME = { th: 'เสียง', en: 'Sound', zh: '声音', ru: 'Звук' }, peek = document.getElementById('peek');
const place = () => { btn.setAttribute('aria-pressed', on); btn.setAttribute('aria-label', btn.title = NAME[S.lang] || NAME.en); if (peek.hidden) { btn.style.right = '16px'; btn.style.bottom = innerHeight - 60 + 'px'; return } /* tour */ const r = peek.getBoundingClientRect(); btn.style.right = innerWidth - r.left + 8 + 'px'; btn.style.bottom = innerHeight - r.bottom + 'px' };
new MutationObserver(place).observe(peek, { attributes: true, childList: true }); addEventListener('resize', () => requestAnimationFrame(place)); place(); document.fonts?.ready.then(place);
btn.onclick = e => { e.stopPropagation(); on = !on; try { localStorage.setItem(KEY, on ? 'on' : 'off') } catch {} place(); if (on) { wake(); out.gain.cancelScheduledValues(0); out.gain.setTargetAtTime(1, ctx.currentTime, .3) } else if (ctx) { out.gain.cancelScheduledValues(0); out.gain.setTargetAtTime(0, ctx.currentTime, .12); setTimeout(() => on || ctx.suspend(), 700) } };
for (const e of ['pointerup', 'keydown', 'click']) addEventListener(e, ev => { if (!btn.contains(ev.target) && ctx?.state !== 'running') wake() }, true);
document.addEventListener('visibilitychange', () => { if (!ctx) return; if (document.hidden) ctx.suspend(); else if (on) ctx.resume().catch(() => {}) });
window.__snd = { mix, next, bufs, get out() { return out }, bus, want, VOL, get ctx() { return ctx }, get on() { return on } };
})();
