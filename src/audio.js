// audio.js — Everything you hear is synthesised here: instruments, adaptive score and sound effects.
"use strict";

const Sound = (() => {
  let oCtx = null, oMaster, oMusic, oSfx, oReverb, oMuffle, sTrack = "", nBeat = 0, nNext = 0, iTimer = 0, oPlaying = null;
  const oLevels = { music: 0.4, sfx: 0.5 };
  const curve = (v) => Math.max(0.0001, v ** 1.5); // sliders follow the ear, not the voltage
  const hz = (n) => 440 * 2 ** ((n - 69) / 12);

  const init = () => {
    if (oCtx) { if (oCtx.state === "suspended") oCtx.resume(); return; }
    const Ctor = window.AudioContext || window.webkitAudioContext; if (!Ctor) return;
    oCtx = new Ctor();
    oMaster = oCtx.createDynamicsCompressor(); oMaster.threshold.value = -14; oMaster.ratio.value = 5; const oOut = oCtx.createGain(); oMaster.connect(oOut); oOut.connect(oCtx.destination); oOut.gain.setValueAtTime(0.0001, oCtx.currentTime); oOut.gain.linearRampToValueAtTime(0.8, oCtx.currentTime + 5); // the night comes in quietly
    oMuffle = oCtx.createBiquadFilter(); oMuffle.type = "lowpass"; oMuffle.frequency.value = 18000; oMuffle.connect(oMaster);
    oMusic = oCtx.createGain(); oMusic.gain.value = curve(oLevels.music); oMusic.connect(oMuffle);
    oSfx = oCtx.createGain(); oSfx.gain.value = curve(oLevels.sfx); oSfx.connect(oMuffle);
    // Long, dark hall reverb from filtered noise
    const n = oCtx.sampleRate * 3.6, oIr = oCtx.createBuffer(2, n, oCtx.sampleRate);
    for (let c = 0; c < 2; c++) { const d = oIr.getChannelData(c); let l = 0; for (let i = 0; i < n; i++) { const t = i / n; l += ((Math.random() * 2 - 1) - l) * (0.55 - t * 0.45); d[i] = l * (1 - t) ** 2.6; } }
    oReverb = oCtx.createConvolver(); oReverb.buffer = oIr; const oWet = oCtx.createGain(); oWet.gain.value = 0.85; oReverb.connect(oWet); oWet.connect(oMusic);
    iTimer = setInterval(schedule, 60);
  };
  const bus = (nWet = 0.4, oOut = oMusic) => { const g = oCtx.createGain(); g.connect(oOut); if (nWet) { const w = oCtx.createGain(); w.gain.value = nWet; g.connect(w); w.connect(oReverb); } setTimeout(() => g.disconnect(), 16000); return g; };
  const osc = (sType, f, t0, t1, oOut, nDet = 0) => { const o = oCtx.createOscillator(); o.type = sType; o.frequency.value = f; o.detune.value = nDet; o.connect(oOut); o.start(t0); o.stop(t1); return o; };
  const env = (g, t, a, v, d, s = 0, r = 0.2, nHold = 0) => { g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(Math.max(0.0002, v), t + a); g.gain.exponentialRampToValueAtTime(Math.max(0.0001, s || 0.0001), t + a + d); if (s) { g.gain.setValueAtTime(s, t + a + d + nHold); g.gain.exponentialRampToValueAtTime(0.0001, t + a + d + nHold + r); } };

  // ---------- Instruments: (midi note, time, seconds, volume) ----------
  const mInst = {
    piano: (n, t, d, v) => { const b = bus(0.5), f = hz(n); [[1, 1, 2.6], [2, 0.42, 1.7], [3, 0.2, 1.1], [4.02, 0.12, 0.8], [5.05, 0.06, 0.5], [6.9, 0.03, 0.25]].forEach(([k, a, l]) => { const g = oCtx.createGain(); g.connect(b); env(g, t, 0.004, v * a * 0.34, l * Math.min(1.5, 1.2 * (60 / n) ** 1.4) * (0.6 + d * 0.3)); osc("sine", f * k, t, t + 5, g, (Math.random() - 0.5) * 4); }); },
    box: (n, t, d, v) => { const b = bus(0.7), f = hz(n + 12); [[1, 1, 1.9], [3.01, 0.3, 0.6], [5.4, 0.18, 0.28]].forEach(([k, a, l]) => { const g = oCtx.createGain(); g.connect(b); env(g, t, 0.002, v * a * 0.2, l); osc("sine", f * k, t, t + 3, g, (Math.random() - 0.5) * 7); }); },
    strings: (n, t, d, v) => { const b = bus(0.6), g = oCtx.createGain(), l = oCtx.createBiquadFilter(); l.type = "lowpass"; l.frequency.value = 500 + n * 14; l.Q.value = 0.6; l.connect(g); g.connect(b); env(g, t, Math.min(1.4, d * 0.45), v * 0.11, 0.4, v * 0.085, 1.4, Math.max(0, d - 1)); [-9, 0, 8].forEach((c) => { const o = osc("sawtooth", hz(n), t, t + d + 3, l, c); const q = oCtx.createOscillator(), qg = oCtx.createGain(); q.frequency.value = 4.6 + Math.random(); qg.gain.value = 4; q.connect(qg); qg.connect(o.detune); q.start(t); q.stop(t + d + 3); }); },
    organ: (n, t, d, v) => { const b = bus(0.8), g = oCtx.createGain(); g.connect(b); env(g, t, 0.12, v * 0.09, 0.2, v * 0.08, 0.5, d); [1, 2, 3, 4, 6].forEach((k, i) => { const q = oCtx.createGain(); q.gain.value = [1, 0.6, 0.25, 0.3, 0.1][i]; q.connect(g); osc("sine", hz(n) * k, t, t + d + 1.4, q, i * 1.5); }); },
    pluck: (n, t, d, v) => { const b = bus(0.35), f = hz(n), g = oCtx.createGain(), l = oCtx.createBiquadFilter(); l.type = "lowpass"; l.frequency.setValueAtTime(f * 9, t); l.frequency.exponentialRampToValueAtTime(f * 1.5, t + 0.5); l.connect(g); g.connect(b); env(g, t, 0.003, v * 0.22, 1.1); osc("sawtooth", f, t, t + 1.6, l); osc("triangle", f * 2.002, t, t + 1.6, l); },
    hum: (n, t, d, v) => { const b = bus(0.6), g = oCtx.createGain(); g.connect(b); env(g, t, 0.14, v * 0.17, 0.15, v * 0.14, 0.3, Math.max(0.05, d - 0.35)); const m = oCtx.createGain(); m.gain.value = 1; [[310, 5, 1], [1150, 9, 0.12]].forEach(([f, q, a]) => { const p = oCtx.createBiquadFilter(), pg = oCtx.createGain(); p.type = "bandpass"; p.frequency.value = f; p.Q.value = q; pg.gain.value = a * 3; m.connect(p); p.connect(pg); pg.connect(g); }); const o = osc("sawtooth", hz(n - 0), t, t + d + 0.6, m), q = oCtx.createOscillator(), qg = oCtx.createGain(); q.frequency.value = 5.1; qg.gain.setValueAtTime(0, t); qg.gain.linearRampToValueAtTime(15, t + 0.5); q.connect(qg); qg.connect(o.detune); q.start(t); q.stop(t + d + 0.6); },
    drone: (n, t, d, v) => { const b = bus(0.4), g = oCtx.createGain(), l = oCtx.createBiquadFilter(); l.type = "lowpass"; l.frequency.setValueAtTime(140, t); l.frequency.linearRampToValueAtTime(330, t + d / 2); l.frequency.linearRampToValueAtTime(140, t + d); l.connect(g); g.connect(b); env(g, t, d * 0.3, v * 0.24, 0.5, v * 0.2, d * 0.4, d * 0.3); [0, 7, -6].forEach((c) => osc("sawtooth", hz(n), t, t + d + 1, l, c)); osc("sine", hz(n - 12), t, t + d + 1, l); },
    heart: (n, t, d, v) => { [0, 0.24].forEach((q, i) => { const g = oCtx.createGain(); g.connect(oMusic); env(g, t + q, 0.01, v * (0.75 - i * 0.25), 0.2); const o = osc("sine", 62, t + q, t + q + 0.4, g); o.frequency.exponentialRampToValueAtTime(34, t + q + 0.2); }); },
    drum: (n, t, d, v) => { const b = bus(0.5), g = oCtx.createGain(); g.connect(b); env(g, t, 0.004, v * 0.6, 0.55); const o = osc("sine", 95, t, t + 0.8, g); o.frequency.exponentialRampToValueAtTime(42, t + 0.3); noise(t, 0.05, 900, v * 0.12, b); },
    tick: (n, t, d, v) => { noise(t, 0.018, n % 2 ? 2600 : 3400, v * 0.16, bus(0.25)); },
    glass: (n, t, d, v) => { const b = bus(0.9), g = oCtx.createGain(); g.connect(b); env(g, t, d * 0.5, v * 0.045, d * 0.6); osc("sine", hz(n + 24), t, t + d * 1.3, g, -12); osc("sine", hz(n + 24), t, t + d * 1.3, g, 14); },
  };
  const noise = (t, d, f, v, oOut = oSfx, q = 1, sType = "bandpass") => { const n = Math.ceil(oCtx.sampleRate * d), b = oCtx.createBuffer(1, n, oCtx.sampleRate), a = b.getChannelData(0); for (let i = 0; i < n; i++) a[i] = Math.random() * 2 - 1; const s = oCtx.createBufferSource(), p = oCtx.createBiquadFilter(), g = oCtx.createGain(); s.buffer = b; p.type = sType; p.frequency.value = f; p.Q.value = q; g.gain.setValueAtTime(v, t); g.gain.exponentialRampToValueAtTime(0.0001, t + d); s.connect(p); p.connect(g); g.connect(oOut); s.start(t); return { s, p, g }; };

  // ---------- Score ----------
  // The lullaby is the leitmotif: [midi or 0, beats]. Phrygian on E; it hides inside most of the tracks.
  const aNana = [[64, 2], [65, 1], [67, 2], [65, 1], [64, 3], [62, 2], [64, 1], [65, 2], [64, 1], [62, 1], [60, 1], [62, 1], [64, 3], [69, 2], [67, 1], [65, 2], [67, 1], [64, 3], [65, 1], [64, 1], [62, 1], [60, 2], [62, 1], [64, 3], [0, 3]];
  const melody = (aNotes, iInst, nShift = 0, v = 0.8, nStart = 0) => { let b = nStart; return aNotes.flatMap(([n, l]) => { const o = n ? [[iInst, n + nShift, b, l, v]] : []; b += l; return o; }); };
  const arp = (aChords, sInst, aPattern, nLen, v = 0.5) => aChords.flatMap((c, i) => aPattern.map(([k, b, l]) => [sInst, c[k % c.length] + 12 * Math.floor(k / c.length), i * nLen + b, l, v * (0.8 + 0.2 * Math.cos(b))]));
  const pads = (aChords, sInst, nLen, v = 0.6) => aChords.flatMap((c, i) => c.map((n) => [sInst, n, i * nLen, nLen, v]));
  const every = (sInst, n, nStep, nTotal, v, nOff = 0) => Array.from({ length: Math.floor(nTotal / nStep) }, (_, i) => [sInst, n + (i % 2), nOff + i * nStep, 0.5, v]);
  const Am = [45, 52, 57, 60], G = [43, 50, 55, 59], F = [41, 48, 53, 57], E = [40, 47, 52, 56], Em = [40, 47, 52, 55], Dm = [38, 45, 50, 53], C = [48, 52, 55, 60], Bb = [46, 50, 53, 58], Ea = [52, 56, 59, 64];
  const aWalk = [[0, 0, 1], [1, 1, 1], [2, 2, 1], [3, 3, 1], [2, 4, 1], [1, 5, 1]];
  // Each track: bpm, length in beats, layers. Notes are [instrument, midi, beat, length, volume].
  const mTracks = {
    title: { bpm: 72, len: 48, n: [...melody(aNana, "box", 0, 0.9), ...pads([Am, F, Dm, E, Am, F, Dm, E], "strings", 6, 0.32).filter((q) => q[1] < 56), ["drone", 28, 0, 24, 0.7], ["drone", 28, 24, 24, 0.7]] },
    hall: { bpm: 58, len: 48, n: [...arp([Am, Am, F, F, Dm, Dm, E, E], "piano", [[0, 0, 3], [2, 2, 1], [3, 3.5, 2]], 6, 0.36), ["piano", 76, 8, 2, 0.3], ["piano", 77, 10, 1, 0.28], ["piano", 76, 11, 3, 0.26], ["piano", 74, 32, 2, 0.28], ["piano", 71, 35, 3, 0.3], ["glass", 64, 4, 10, 0.8], ["glass", 65, 28, 10, 0.8], ["drone", 33, 0, 24, 0.5], ["drone", 28, 24, 24, 0.5], ...every("tick", 0, 1, 48, 0.25)] },
    crimen: { bpm: 50, len: 32, n: [["drone", 28, 0, 16, 0.9], ["drone", 29, 16, 16, 0.9], ["glass", 65, 2, 8, 1], ["glass", 64, 6, 8, 1], ["glass", 71, 18, 8, 0.8], ["piano", 40, 0, 6, 0.5], ["piano", 41, 8, 6, 0.5], ["piano", 64, 13, 2, 0.32], ["piano", 65, 14.5, 4, 0.34], ["piano", 40, 16, 6, 0.5], ["piano", 88, 25, 3, 0.18]] },
    tension1: { bpm: 66, len: 32, n: [["drone", 28, 0, 16, 1], ["drone", 27, 16, 16, 1], ...every("heart", 0, 4, 32, 0.4), ["strings", 64, 6, 6, 0.4], ["strings", 65, 12, 6, 0.4], ["strings", 71, 22, 8, 0.35], ["piano", 52, 3, 3, 0.4], ["piano", 53, 11, 3, 0.4], ["piano", 40, 19, 5, 0.5]] },
    tension2: { bpm: 84, len: 32, n: [...every("heart", 0, 2, 32, 0.45), ...every("tick", 0, 1, 32, 0.35), ...pads([[40, 47, 53], [41, 47, 52], [40, 46, 53], [39, 46, 52]], "strings", 8, 0.42), ["piano", 76, 5, 1, 0.3], ["piano", 77, 6, 1, 0.3], ["piano", 76, 13, 1, 0.3], ["piano", 82, 21, 1, 0.3], ["piano", 81, 22, 3, 0.3]] },
    tension3: { bpm: 104, len: 32, n: [...every("heart", 0, 2, 32, 0.6), ...Array.from({ length: 64 }, (_, i) => ["strings", [40, 40, 41, 40, 43, 40, 41, 38][i % 8] + (i % 16 > 11 ? 12 : 0), i * 0.5, 0.35, 0.5]), ["strings", 76, 0, 8, 0.4], ["strings", 77, 8, 8, 0.45], ["strings", 82, 16, 8, 0.45], ["strings", 81, 24, 8, 0.5], ...every("drum", 0, 8, 32, 0.7)] },
    muerte: { bpm: 46, len: 24, n: [["organ", 28, 0, 12, 0.9], ["organ", 40, 0, 12, 0.6], ["organ", 41, 6, 6, 0.6], ["organ", 47, 0, 12, 0.5], ["strings", 64, 2, 8, 0.5], ["strings", 65, 8, 6, 0.5], ["organ", 29, 12, 12, 0.9], ["organ", 44, 12, 12, 0.5], ["glass", 76, 14, 9, 1], ["piano", 40, 0, 6, 0.6], ["piano", 41, 12, 6, 0.6]] },
    cena: { bpm: 92, len: 48, n: [...arp([Am, E, Am, F, Dm, Am, E, Am], "pluck", [[0, 0, 1], [2, 1, 1], [3, 2, 1], [1, 3, 1], [2, 4, 1], [3, 5, 1]], 6, 0.4), ...pads([Am, E, Am, F, Dm, Am, E, Am], "strings", 6, 0.2), ...melody([[76, 3], [75, 1], [76, 2], [80, 3], [76, 3], [72, 4], [71, 2], [69, 6], [65, 3], [69, 3], [72, 4], [71, 2], [68, 6], [69, 6]], "piano", 0, 0.34)] },
    reme: { bpm: 66, len: 48, n: [...melody(aNana, "hum", -5, 0.9), ["drone", 28, 0, 24, 0.3], ["drone", 28, 24, 24, 0.3]] },
    nana: { bpm: 60, len: 48, n: [...melody(aNana, "piano", 12, 0.5), ...melody(aNana, "hum", 0, 0.45), ...arp([Am, C, Dm, E, Am, F, Dm, E], "piano", aWalk, 6, 0.24), ...pads([Am, C, Dm, E, Am, F, Dm, E], "strings", 6, 0.3)] },
    lerma: { bpm: 96, len: 48, n: [...[Am, Dm, E, Am, F, Bb, E, Am].flatMap((c, i) => [["piano", c[0] - 0, i * 6, 1, 0.42], ["piano", c[2], i * 6 + 1, 0.6, 0.24], ["piano", c[3], i * 6 + 2, 0.6, 0.24], ["piano", c[1], i * 6 + 3, 1, 0.38], ["piano", c[2], i * 6 + 4, 0.6, 0.24], ["piano", c[3] + (i % 3 === 2 ? 1 : 0), i * 6 + 5, 0.6, 0.24]]), ...melody([[76, 3], [77, 2], [76, 1], [74, 4], [72, 2], [71, 3], [68, 3], [69, 6], [77, 3], [76, 2], [72, 1], [70, 5], [71, 1], [68, 3], [71, 3], [69, 6]], "box", -12, 0.55)] },
    eladio: { g: 1.5, bpm: 72, len: 16, n: [...[0, 1.5, 2, 4, 5.5, 6, 6.5, 8, 9.5, 10, 12, 13, 13.5, 14, 14.5].map((b) => ["drum", 0, b, 1, b % 4 ? 0.32 : 0.6]), ["strings", 40, 0, 8, 0.45], ["strings", 41, 8, 8, 0.45], ["strings", 47, 4, 4, 0.3]] },
    celso: { bpm: 54, len: 32, n: [...pads([[33, 45, 52, 57], [31, 43, 50, 59], [29, 41, 53, 57], [28, 40, 52, 56]], "organ", 8, 0.45), ...melody([[69, 3], [71, 1], [72, 4], [71, 3], [69, 1], [67, 4], [69, 3], [65, 5], [64, 8]], "organ", 0, 0.32)] },
    irene: { bpm: 63, len: 48, n: [...arp([Am, Em, F, C, Dm, Am, Bb, E], "piano", [[0, 0, 1], [2, 1, 1], [3, 2, 1], [4, 3, 1], [3, 4, 1], [2, 5, 1]], 6, 0.27), ...melody([[0, 2], [76, 3], [79, 1], [78, 4], [76, 2], [72, 5], [71, 1], [67, 6], [0, 1], [74, 3], [77, 2], [76, 6], [74, 3], [73, 3], [71, 6]], "piano", 0, 0.42)] },
    tomas: { g: 2.4, bpm: 56, len: 32, n: [...[Em, Em, Am, Em, C, G, Am, Em].flatMap((c, i) => [["pluck", c[0], i * 4, 3, 0.6], ["pluck", c[2], i * 4 + 1.5, 2, 0.34], ["pluck", c[3], i * 4 + 2.5, 2, 0.34]]), ["pluck", 71, 6, 2, 0.34], ["pluck", 69, 7, 3, 0.34], ["pluck", 67, 22, 2, 0.34], ["pluck", 64, 23, 5, 0.34], ["drone", 28, 0, 32, 0.4]] },
    candela: { g: 1.5, bpm: 112, len: 32, n: [...[Am, E, Am, F, Dm, Am, E, Am].flatMap((c, i) => [["pluck", c[0], i * 4, 1, 0.5], ["pluck", c[2] + 12, i * 4 + 1, 0.5, 0.3], ["pluck", c[3] + 12, i * 4 + 1.5, 0.5, 0.3], ["pluck", c[1], i * 4 + 2, 1, 0.42], ["pluck", c[2] + 12, i * 4 + 3, 0.5, 0.3]]), ...melody([[0, 2], [81, 1], [80, 1], [81, 2], [0, 6], [77, 1], [76, 1], [72, 2], [0, 6], [76, 1], [74, 1], [71, 2], [69, 6]], "box", -12, 0.5)] },
    anselmo: { bpm: 48, len: 32, n: [...pads([[33, 48, 52], [29, 48, 53], [26, 45, 53], [28, 44, 52]], "strings", 8, 0.45), ["piano", 64, 1, 3, 0.4], ["piano", 65, 4, 2, 0.36], ["piano", 60, 9, 5, 0.36], ["piano", 62, 17, 3, 0.36], ["piano", 60, 20, 2, 0.32], ["piano", 56, 25, 6, 0.36], ...every("tick", 0, 2, 32, 0.35)] },
    fuera: { bpm: 50, len: 32, n: [["drone", 33, 0, 16, 0.8], ["drone", 31, 16, 16, 0.8], ["glass", 57, 3, 10, 1], ["glass", 60, 19, 10, 1], ["hum", 57, 8, 3, 0.25], ["hum", 53, 11, 4, 0.25], ["piano", 45, 0, 5, 0.3], ["piano", 43, 16, 5, 0.3]] },
    agua: { bpm: 40, len: 24, n: [["drone", 21, 0, 12, 1.2], ["drone", 23, 12, 12, 1.2], ["glass", 52, 1, 9, 1.6], ["glass", 59, 9, 9, 1.4], ["glass", 53, 15, 9, 1.5], ...melody(aNana.slice(0, 7), "box", -12, 0.45, 5)] },
    asamblea: { bpm: 76, len: 32, n: [...Array.from({ length: 32 }, (_, i) => ["pluck", [33, 40, 45, 40, 29, 36, 41, 36][Math.floor(i / 4) % 2 * 4 + i % 4] + (i >= 24 ? -1 : 0), i, 0.7, 0.42]), ...pads([[57, 60], [57, 60, 65], [56, 62], [56, 59, 64]], "strings", 8, 0.36), ...every("tick", 0, 1, 32, 0.4), ...every("heart", 0, 4, 32, 0.35)] },
    final: { bpm: 60, len: 48, n: [...melody(aNana.map(([n, l]) => [n === 65 ? 66 : n === 60 ? 61 : n === 62 ? 62 : n, l]), "piano", 12, 0.6), ...arp([[45, 52, 57, 61], [40, 47, 52, 56], [42, 49, 54, 57], [38, 45, 50, 54], [45, 52, 57, 61], [38, 45, 50, 54], [40, 47, 52, 56], [45, 52, 57, 61]], "piano", aWalk, 6, 0.28), ...pads([[45, 52, 61], [40, 52, 56], [42, 49, 57], [38, 50, 54], [45, 52, 61], [38, 50, 54], [40, 52, 56], [45, 52, 61]], "strings", 6, 0.42)] },
  };
  mTracks.none = { bpm: 60, len: 8, n: [] };

  const schedule = () => {
    if (!oPlaying || oCtx.state !== "running") return;
    const nSec = 60 / oPlaying.bpm;
    if (nNext < oCtx.currentTime - 1) nNext = oCtx.currentTime + 0.05;
    while (nNext < oCtx.currentTime + 0.35) {
      const b = nBeat % oPlaying.len;
      for (const [i, n, q, l, v] of oPlaying.n) if (q >= b && q < b + 0.25) mInst[i](n, nNext + (q - b) * nSec + Math.random() * 0.012, l * nSec, v * (oPlaying.g || 1));
      nBeat += 0.25; nNext += 0.25 * nSec;
    }
  };
  let nSwap = 0;
  const music = (s) => {
    if (!oCtx || !mTracks[s] || s === sTrack) return;
    sTrack = s; clearTimeout(nSwap);
    const g = oMusic.gain, t = oCtx.currentTime; g.cancelScheduledValues(t); g.setValueAtTime(g.value, t); g.linearRampToValueAtTime(0.0001, t + 0.7);
    oPlaying = null;
    nSwap = setTimeout(() => { oPlaying = mTracks[s]; nBeat = 0; nNext = oCtx.currentTime + 0.1; const u = oCtx.currentTime; g.cancelScheduledValues(u); g.setValueAtTime(0.0001, u); g.linearRampToValueAtTime(oLevels.music, u + 0.5); }, 760);
  };

  // ---------- Ambience: rain or underwater rumble ----------
  let oAmb = null, sAmb = "";
  const ambience = (s) => {
    if (!oCtx || s === sAmb) return; sAmb = s;
    if (oAmb) { const o = oAmb; o.g.gain.linearRampToValueAtTime(0.0001, oCtx.currentTime + 0.8); setTimeout(() => o.s.stop(), 900); oAmb = null; }
    oMuffle.frequency.linearRampToValueAtTime(s === "under" ? 900 : 18000, oCtx.currentTime + 0.6);
    const m = { rain: [1500, 0.5, 0.085, "highpass"], inside: [420, 0.6, 0.11, "lowpass"], under: [170, 0.8, 0.55, "lowpass"] }[s]; if (!m) return;
    const n = oCtx.sampleRate * 4, b = oCtx.createBuffer(1, n, oCtx.sampleRate), a = b.getChannelData(0); for (let i = 0; i < n; i++) a[i] = (Math.random() * 2 - 1) * (Math.random() < 0.004 ? 1.6 : 0.55);
    const src = oCtx.createBufferSource(), p = oCtx.createBiquadFilter(), g = oCtx.createGain(); src.buffer = b; src.loop = true; p.type = m[3]; p.frequency.value = m[0]; p.Q.value = m[1]; g.gain.value = 0.0001; g.gain.linearRampToValueAtTime(m[2], oCtx.currentTime + 1.5); src.connect(p); p.connect(g); g.connect(oSfx); src.start(); oAmb = { s: src, g };
  };

  // ---------- Effects ----------
  const tone = (sType, f0, f1, d, v, t = 0, nWet = 0.3) => { const b = bus(nWet, oSfx), g = oCtx.createGain(), u = oCtx.currentTime + t; g.connect(b); env(g, u, 0.004, v, d); const o = osc(sType, f0, u, u + d + 0.1, g); o.frequency.exponentialRampToValueAtTime(Math.max(20, f1), u + d); };
  const mFx = {
    step: (s) => { const t = oCtx.currentTime, m = { wood: [230, 0.05, 0.32], stone: [900, 0.03, 0.13], gravel: [2300, 0.07, 0.1], water: [700, 0.16, 0.2] }[s]; if (m) noise(t, m[1], m[0] * (0.85 + Math.random() * 0.3), m[2], oSfx, 1.2); },
    hum: (p) => { const t = oCtx.currentTime, g = oCtx.createGain(); g.connect(oSfx); env(g, t, 0.06, 0.05 + 0.035 * p, 0.34); osc("sawtooth", 98 + p * 6, t, t + 0.42, g); osc("sine", 1960 + p * 420, t, t + 0.4, (() => { const q = oCtx.createGain(); q.gain.value = 0.16; q.connect(g); return q; })()); },
    blip: (p) => { const t = oCtx.currentTime, g = oCtx.createGain(); g.connect(oSfx); env(g, t, 0.003, 0.05, 0.045); osc("triangle", 260 * p * (0.94 + Math.random() * 0.12), t, t + 0.06, g); },
    page: () => { noise(oCtx.currentTime, 0.16, 3200, 0.12, oSfx, 0.7); noise(oCtx.currentTime + 0.08, 0.1, 4600, 0.07); }, ink: () => noise(oCtx.currentTime, 0.09, 1700, 0.13, oSfx, 0.6),
    flash: () => { tone("sine", 2400, 9000, 0.35, 0.03); noise(oCtx.currentTime, 0.12, 2400, 0.7, oSfx, 0.4); noise(oCtx.currentTime + 0.02, 0.5, 700, 0.18, oSfx, 0.4); },
    clue: () => { [64, 65, 71].forEach((n, i) => mInst.piano(n, oCtx.currentTime + i * 0.11, 2, 0.7)); mInst.glass(76, oCtx.currentTime, 2.5, 1.4); }, deduce: () => { [52, 59, 64, 68, 76].forEach((n, i) => mInst.piano(n, oCtx.currentTime + i * 0.13, 3, 0.8)); mInst.strings(40, oCtx.currentTime, 2.5, 0.9); },
    wrong: () => tone("triangle", 150, 90, 0.3, 0.2), sting: () => { const t = oCtx.currentTime; [40, 41, 47, 53, 64, 65].forEach((n) => mInst.strings(n, t, 1.6, 1.3)); mInst.drum(0, t, 1, 1.3); mInst.piano(28, t, 4, 1); },
    bell: () => { const t = oCtx.currentTime, b = bus(0.9, oSfx); [[0.5, 1, 6], [1, 0.9, 5], [1.19, 0.55, 3.6], [1.5, 0.4, 3], [2, 0.5, 2.4], [2.52, 0.26, 1.6], [3.01, 0.2, 1.2], [4.1, 0.12, 0.7]].forEach(([k, a, l]) => { const g = oCtx.createGain(); g.connect(b); env(g, t, 0.006, a * 0.3, l); osc("sine", 116 * k, t, t + l + 0.2, g, Math.random() * 6); }); noise(t, 0.06, 900, 0.3, b); },
    clock: () => { [0, 1.3].forEach((q) => [[1, 0.2, 2], [2.7, 0.08, 0.8]].forEach(([k, a, l]) => tone("sine", 330 * k, 328 * k, l, a, q, 0.6))); }, drip: () => { [0, 0.5, 1.2].forEach((q) => tone("sine", 900 + Math.random() * 500, 1900, 0.09, 0.1, q, 0.8)); },
    thunder: () => { const o = noise(oCtx.currentTime, 3.2, 120, 0.9, oSfx, 0.3, "lowpass"); o.p.frequency.exponentialRampToValueAtTime(45, oCtx.currentTime + 3); }, kick: () => { [0, 0.55, 1.1].forEach((q) => { noise(oCtx.currentTime + q, 0.22, 190, 0.9, oSfx, 0.5, "lowpass"); }); noise(oCtx.currentTime + 1.12, 0.35, 1300, 0.4); },
    creak: () => { const g = oCtx.createGain(); g.connect(bus(0.4, oSfx)); const t = oCtx.currentTime; env(g, t, 0.05, 0.09, 1.1); const o = osc("sawtooth", 90, t, t + 1.2, g); for (let i = 0; i < 14; i++) o.frequency.setValueAtTime(70 + Math.random() * 110, t + i * 0.08); }, key: () => { [0, 0.14, 0.32].forEach((q) => noise(oCtx.currentTime + q, 0.05, 2900, 0.25, oSfx, 4)); },
    door: () => { noise(oCtx.currentTime, 0.14, 260, 0.4, oSfx, 0.7); noise(oCtx.currentTime + 0.05, 0.05, 1900, 0.1); }, splash: () => { noise(oCtx.currentTime, 0.9, 1100, 0.45, oSfx, 0.4); noise(oCtx.currentTime + 0.1, 1.4, 380, 0.4, oSfx, 0.5); }, flood: () => { const o = noise(oCtx.currentTime, 4, 90, 1, oSfx, 0.4, "lowpass"); o.p.frequency.linearRampToValueAtTime(900, oCtx.currentTime + 2); },
    blackout: () => { tone("sawtooth", 100, 28, 1.1, 0.2); noise(oCtx.currentTime, 0.05, 3000, 0.3); }, clang: () => { [1, 2.76, 5.4, 8.9].forEach((k) => tone("sine", 410 * k, 400 * k, 0.9 / k + 0.2, 0.13 / k, 0, 0.6)); noise(oCtx.currentTime, 0.05, 3500, 0.35); }, chop: () => { noise(oCtx.currentTime, 0.12, 420, 0.9, oSfx, 0.6); noise(oCtx.currentTime + 0.03, 0.25, 1800, 0.3); }, shot: () => { noise(oCtx.currentTime, 0.4, 900, 1, oSfx, 0.2); noise(oCtx.currentTime, 1.6, 160, 0.8, oSfx, 0.4, "lowpass"); },
    heart: () => [0, 1, 2.1].forEach((q) => mInst.heart(0, oCtx.currentTime + q, 1, 1)), piano: () => [64, 65, 67, 65].forEach((n, i) => mInst.piano(n, oCtx.currentTime + i * 0.42, 2, 0.9)), birds: () => { for (let i = 0; i < 9; i++) tone("sine", 2600 + Math.random() * 1400, 3400 + Math.random() * 900, 0.09, 0.035, i * 0.22 + Math.random() * 0.1, 0.5); }, bubble: () => tone("sine", 240 + Math.random() * 200, 700, 0.12, 0.08, 0, 0.5),
  };
  const fx = (s, a) => { if (oCtx && oCtx.state === "running" && mFx[s]) mFx[s](a); };
  const level = (k, v) => { oLevels[k] = v; if (!oCtx) return; (k === "music" ? oMusic : oSfx).gain.setTargetAtTime(curve(v), oCtx.currentTime, 0.05); };
  return { init, music, ambience, fx, level, mTracks, get track() { return sTrack; } };
})();
