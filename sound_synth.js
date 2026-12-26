/* Source of the sounds in orilla/snd/*.mp3: all synthesised, no samples. sound_make.py plays this in a browser and encodes the result.
   Each layer is len + tail seconds long; the player starts it again every len seconds, so the tail overlaps the next start and there is no seam. */
const RATE = 44100; let seed = 7;
const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
/* ---------- building blocks ---------- */
const noise = (c, sec, brown) => { const b = c.createBuffer(2, sec * RATE, RATE);
  for (let k = 0; k < 2; k++) { const d = b.getChannelData(k); let y = 0; for (let i = 0; i < d.length; i++) { const w = rnd() * 2 - 1; if (brown) { y = (y + .02 * w) / 1.02; d[i] = y * 3.5 } else d[i] = w } } return b };
const node = (c, type, set, ...to) => { const n = c['create' + type](); for (const k in set) n[k] instanceof AudioParam ? n[k].value = set[k] : n[k] = set[k]; let p = n; for (const t of to) { p.connect(t); p = t } return n };
const src = (c, buffer, t, dur, dest, at = 0) => { const s = c.createBufferSource(); s.buffer = buffer; s.loop = true; s.connect(dest); s.start(t, at); s.stop(t + dur); return s };
const env = (p, ...pts) => { p.setValueAtTime(pts[0][1], pts[0][0]); for (const [t, v] of pts.slice(1)) p.linearRampToValueAtTime(v, t) };
const room = (c, sec, damp) => { const b = c.createBuffer(2, sec * RATE, RATE); for (let k = 0; k < 2; k++) { const d = b.getChannelData(k); let y = 0; for (let i = 0; i < d.length; i++) { const t = i / d.length; y += ((rnd() * 2 - 1) - y) * (1 - damp * t); d[i] = y * (1 - t) ** 3 } } const n = c.createConvolver(); n.buffer = b; return n };
/* steady noise: fades in over the tail and out over the folded part (equal power) */
const steady = (c, len, tail) => { const g = c.createGain(), N = 32, up = new Float32Array(N + 1), dn = new Float32Array(N + 1); for (let i = 0; i <= N; i++) { up[i] = Math.sin(i / N * Math.PI / 2); dn[i] = Math.cos(i / N * Math.PI / 2) } g.gain.setValueCurveAtTime(up, 0, tail - .01); g.gain.setValueCurveAtTime(dn, len, tail - .01); g.connect(c.destination); return g };

/* ---------- layers ---------- */
const DRAW = {
  waves: [42, 9, (c, len, tail) => {
    const white = noise(c, 7), brown = noise(c, 9, true), bed = steady(c, len, tail);
    src(c, brown, 0, len + tail, node(c, 'BiquadFilter', { type: 'lowpass', frequency: 420 }, node(c, 'Gain', { gain: .22 }), bed));
    for (let t = .3, i = 0; t < len - 1; t += 5.2 + rnd() * 2.6, i++) { const a = .6 + rnd() * .4, pan = node(c, 'StereoPanner', { pan: rnd() * 1.1 - .55 }, c.destination);
      const body = node(c, 'Gain', { gain: 0 }, pan), hiss = node(c, 'Gain', { gain: 0 }, pan), f = node(c, 'BiquadFilter', { type: 'lowpass', frequency: 300, Q: .4 }, body), h = node(c, 'BiquadFilter', { type: 'bandpass', frequency: 2600, Q: .5 }, hiss);
      env(f.frequency, [t, 260], [t + 2.4, 1500], [t + 7, 320]); env(body.gain, [t, 0], [t + 1.6, .16 * a], [t + 2.5, .30 * a], [t + 4.2, .12 * a], [t + 7.6, 0]);
      env(h.frequency, [t, 1500], [t + 2.6, 3400], [t + 8, 5200]); env(hiss.gain, [t, 0], [t + 2.1, .02 * a], [t + 2.9, .085 * a], [t + 5, .035 * a], [t + 8.4, 0]);
      src(c, brown, t, 8.5, f, rnd() * 5); src(c, white, t, 8.5, h, rnd() * 5) } }],
  wind: [29, 5, (c, len, tail) => { const b = noise(c, 8, true), end = steady(c, len, tail);
    for (const [fr, q, g, sp] of [[330, .8, .5, 3.7], [620, 2.2, .3, 2.9], [1150, 3, .12, 2.3]]) { const v = node(c, 'Gain', { gain: g * .4 }, node(c, 'StereoPanner', { pan: rnd() - .5 }), end), f = node(c, 'BiquadFilter', { type: 'bandpass', frequency: fr, Q: q }, v), pf = [[0, fr]], pg = [[0, g * .4]];
      for (let t = sp; t < len + tail; t += sp * (.7 + rnd() * .6)) { const k = rnd(); pf.push([t, fr * (.8 + k * .5)]); pg.push([t, g * (.15 + k * .85)]) } env(f.frequency, ...pf); env(v.gain, ...pg); src(c, b, 0, len + tail, f, rnd() * 4) } }],
  water: [17, 3, (c, len, tail) => { const w = noise(c, 5), end = steady(c, len, tail);
    src(c, w, 0, len + tail, node(c, 'BiquadFilter', { type: 'bandpass', frequency: 1900, Q: .45 }, node(c, 'Gain', { gain: .05 }), end)); src(c, w, 0, len + tail, node(c, 'BiquadFilter', { type: 'bandpass', frequency: 520, Q: .7 }, node(c, 'Gain', { gain: .07 }), end), 2);
    for (let t = 0; t < len; t += .018 + rnd() * .05) { const f = 480 + rnd() ** 2 * 1900, d = .025 + rnd() * .06, g = node(c, 'Gain', { gain: 0 }, node(c, 'StereoPanner', { pan: rnd() * 1.4 - .7 }), c.destination), o = node(c, 'Oscillator', { frequency: f }, g); o.frequency.setValueAtTime(f, t); o.frequency.exponentialRampToValueAtTime(f * (1.25 + rnd() * .5), t + d); env(g.gain, [t, 0], [t + .004, .012 + rnd() * .03], [t + d, 0]); o.start(t); o.stop(t + d + .01) } }],
  birds: [53, 4, (c, len) => { const wet = node(c, 'Gain', { gain: .35 }, c.destination), rv = room(c, 2.2, .75); rv.connect(wet);
    const note = (t, f0, f1, d, a, p) => { const g = node(c, 'Gain', { gain: 0 }, p), o = node(c, 'Oscillator', { frequency: f0 }, g), o2 = node(c, 'Oscillator', { frequency: f0 * 2 }, node(c, 'Gain', { gain: .12 }), g); for (const [q, k] of [[o, 1], [o2, 2]]) { q.frequency.setValueAtTime(f0 * k, t); q.frequency.exponentialRampToValueAtTime(f1 * k, t + d); q.start(t); q.stop(t + d + .03) } env(g.gain, [t, 0], [t + d * .25, a], [t + d * .7, a * .8], [t + d, 0]) };
    for (let t = .8, i = 0; t < len - 3; t += 1.6 + rnd() * 3.4, i++) { const p = node(c, 'StereoPanner', { pan: rnd() * 1.6 - .8 }), a = .035 + rnd() * .06; p.connect(c.destination); p.connect(rv); const k = i % 4, b = 1900 + rnd() * 1100;
      if (k === 0) { note(t, b, b * 1.28, .16, a, p); note(t + .22, b * 1.3, b * 1.06, .26, a, p) }
      else if (k === 1) for (let j = 0, m = 5 + rnd() * 5; j < m; j++) note(t + j * .085, b * 1.7, b * 1.35, .05, a * .6 * (1 - j / m * .6), p);
      else if (k === 2) [1, 1.19, 1.12, 1.41, 1.19].forEach((q, j) => note(t + j * .19, b * q, b * q * (j % 2 ? .94 : 1.07), .13, a * .9, p));
      else { note(t, b * .8, b * .84, .34, a * .7, p); note(t + .5, b * .8, b * .72, .4, a * .6, p) } } }],
  night: [13, 2, (c, len) => { for (const [f, gap, pan, a] of [[4150, .72, -.6, .035], [4480, .97, .5, .028], [3720, 1.31, .1, .02]]) { const g = node(c, 'Gain', { gain: 0 }, node(c, 'StereoPanner', { pan }), c.destination), o = node(c, 'Oscillator', { frequency: f }, g), n = Math.round(len / gap), s = len / n, pts = [[0, 0]];
      for (let i = 0; i < n; i++) for (let j = 0; j < 3; j++) { const t = i * s + .05 + j * .055; pts.push([t, 0], [t + .014, a * (.7 + rnd() * .3)], [t + .04, 0]) } env(g.gain, ...pts); o.start(0); o.stop(len) } }],
  /* 16 slow bars of ninth chords: electric piano, warm pad, round bass, a sparse high line, a whisper of brush */
  music: [64, 8, (c, len) => { const BAR = 4, hz = m => 440 * 2 ** ((m - 69) / 12), sum = node(c, 'DynamicsCompressor', { threshold: -20, ratio: 2.5, attack: .03, release: .4 }, node(c, 'BiquadFilter', { type: 'highpass', frequency: 28 }), c.destination), rv = room(c, 4, .82), wet = node(c, 'Gain', { gain: .5 }, sum); rv.connect(wet);
    const dly = node(c, 'Delay', { delayTime: .75 }), fb = node(c, 'Gain', { gain: .3 }, dly); dly.connect(node(c, 'BiquadFilter', { type: 'lowpass', frequency: 1800 }, fb)); dly.connect(node(c, 'Gain', { gain: .35 }, rv));
    const CH = [[37, 56, 60, 63, 65], [34, 56, 60, 61, 65], [42, 58, 61, 65, 68], [32, 58, 61, 63, 66], [41, 56, 60, 63, 67], [34, 56, 60, 61, 65], [39, 54, 58, 61, 65], [32, 54, 58, 61, 63]];
    const ep = (t, m, d, v, pan, echo) => { const f = hz(m), p = node(c, 'StereoPanner', { pan }), a = node(c, 'Gain', { gain: 0 }, p); p.connect(sum); p.connect(rv); if (echo) p.connect(dly);
      a.gain.setValueAtTime(0, t); a.gain.linearRampToValueAtTime(v, t + .012); a.gain.setTargetAtTime(v * .35, t + .02, .7); a.gain.setTargetAtTime(0, t + d, .5);
      const o = node(c, 'Oscillator', { frequency: f }, a), idx = node(c, 'Gain', { gain: 0 }, o.frequency), md = node(c, 'Oscillator', { frequency: f }, idx), ti = node(c, 'Gain', { gain: 0 }, a), to = node(c, 'Oscillator', { frequency: f * 4 }, ti);
      idx.gain.setValueAtTime(f * v * 9, t); idx.gain.setTargetAtTime(f * v * 1.6, t, .35); ti.gain.setValueAtTime(.16, t); ti.gain.setTargetAtTime(0, t, .12); for (const q of [o, md, to]) { q.start(t); q.stop(t + d + 3) } };
    const brush = noise(c, 3);
    for (let b = 0; b < len / BAR; b++) { const T = b * BAR, [bass, ...ch] = CH[b % 8], late = b >= 8;
      ch.forEach((m, i) => { ep(T + i * .045 + rnd() * .012, m, 2.1, .075, -.3 + i * .2); if (b % 2) ep(T + 2.5 + i * .03, m, .9, .045, .3 - i * .2) });
      for (const m of ch) for (const det of [-5, 5]) { const g = node(c, 'Gain', { gain: 0 }), f = node(c, 'BiquadFilter', { type: 'lowpass', frequency: 620, Q: .3 }, g), o = node(c, 'Oscillator', { type: 'sawtooth', frequency: hz(m), detune: det }, f); g.connect(sum); g.connect(rv); env(g.gain, [T, 0], [T + 1.7, .0085], [T + 3.6, .0075], [T + 5.4, 0]); env(f.frequency, [T, 420], [T + 2, 820], [T + 5.4, 420]); o.start(T); o.stop(T + 5.5) }
      for (const [at, m, d, v] of [[0, bass, 2.3, .17], [2.5, bass + (b % 4 === 3 ? 7 : 12), 1.1, .07]]) { const g = node(c, 'Gain', { gain: 0 }, sum), o = node(c, 'Oscillator', { type: 'triangle', frequency: hz(m) }, node(c, 'BiquadFilter', { type: 'lowpass', frequency: 260 }), g); env(g.gain, [T + at, 0], [T + at + .04, v], [T + at + d * .7, v * .6], [T + at + d, 0]); o.start(T + at); o.stop(T + at + d + .05) }
      const top = [ch[3] + 12, ch[2] + 12, ch[1] + 12, ch[3] + 12, ch[0] + 24]; [[1, 0], [1.75, 1], [3, 2], [3.5, 3]].forEach(([at, i]) => { if (rnd() < (late ? .8 : .45)) ep(T + at + rnd() * .02, top[(i + b) % 5], .8, .03 + rnd() * .018, rnd() * .8 - .4, true) });
      for (let k = 0; k < 4; k++) { const t = T + k + .5, g = node(c, 'Gain', { gain: 0 }, node(c, 'StereoPanner', { pan: .25 }), sum); env(g.gain, [t, 0], [t + .05, .0065], [t + .22, 0]); src(c, brush, t, .25, node(c, 'BiquadFilter', { type: 'highpass', frequency: 5200 }, g), rnd() * 2) } } }]
};


async function make(k) { seed = 7 + k.length * 101; const [len, tail, draw] = DRAW[k], mono = ['wind', 'water', 'night'].includes(k), c = new OfflineAudioContext(2, (len + tail) * RATE, RATE); draw(c, len, tail); const r = await c.startRendering(), L = r.getChannelData(0), R = r.getChannelData(1); let pk = 0;
  for (let i = 0; i < L.length; i++) { if (mono) L[i] = (L[i] + R[i]) / 2; pk = Math.max(pk, Math.abs(L[i]), mono ? 0 : Math.abs(R[i])) }
  const n = mono ? 1 : 2, o = new Int16Array(L.length * n), g = .8 / pk * 32767; for (let i = 0; i < L.length; i++) { o[i * n] = L[i] * g; if (n > 1) o[i * n + 1] = R[i] * g }
  await fetch('/' + k + '/' + n, { method: 'POST', body: o.buffer }); return k + ' ' + (len + tail) + 's' }
