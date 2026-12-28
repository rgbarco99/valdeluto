// game.js — Rules, dialogue runner, exploration loop and interface.
"use strict";

const Game = (() => {
  const $ = (s) => document.querySelector(s), oStage = $("#stage"), oUi = $("#ui"), oFxCanvas = $("#fx"), oPen = oFxCanvas.getContext("2d");
  const INK = "#0d0b0e", PAPER = "#ece5d6", RED = "#c8171e", SAVE = "valdeluto.save3", META = "valdeluto.meta";
  const store = { get: (k) => { try { return JSON.parse(localStorage.getItem(k)); } catch { return null; } }, set: (k, v) => { try { localStorage.setItem(k, JSON.stringify(v)); } catch { /* private mode: play without saving */ } } };
  const oMeta = Object.assign({ endings: [], music: 0.4, sfx: 0.5, speed: 1, mute: false, calm: matchMedia("(prefers-reduced-motion: reduce)").matches }, store.get(META) || {});
  if (oMeta.v !== 2) { if (oMeta.music === 0.8 && oMeta.sfx === 0.9) { oMeta.music = 0.4; oMeta.sfx = 0.5; } oMeta.v = 2; }
  const saveMeta = () => store.set(META, oMeta);
  const levels = () => { Sound.level("music", oMeta.mute ? 0 : oMeta.music); Sound.level("sfx", oMeta.mute ? 0 : oMeta.sfx); };

  // ---------- State ----------
  const freshState = () => ({ act: 0, t: -140, room: "hall", x: 0, y: 1.2, dir: "u", f: {}, trust: { reme: 0, lerma: 0, eladio: 0, celso: 0, irene: 0, tomas: 0, candela: 0 }, clues: [], deds: [], seen: {}, once: {}, items: [], loc: {}, dead: [], goal: "", air: 0, bulbs: 12, ans: {}, tried: {}, v: 4, cps: {} });
  let S = freshState();
  // Things Vera already knows, whichever way she learnt them: the texts ask for these, so that she never wonders about something solved
  const hasC = (k) => S.clues.includes(k), hasD = (k) => S.deds.includes(k);
  const KNOW = {
    encierro: () => S.f.sabe_encierro || S.f.q_nueve || hasD("encierro"), julian: () => S.f.sabe_julian || hasD("impostor"), actriz: () => S.f.candela_confiesa || hasD("actriz"), reme: () => S.f.reme_confesion || S.f.reme_confiesa || hasD("mano"), yo: () => hasD("yo"), como: () => (S.f.q_donde && S.f.q_puerta) || hasD("subido") || ((hasC("agua") || hasC("reloj")) && (hasC("montacargas") || S.f.lift) && (hasC("reloj") || hasC("cubos"))),
    orden: () => S.f.sabe_orden || S.f.q_llamada || (S.f.sabe_silla && S.f.sabe_llamada), sedado: () => S.f.sabe_lerma_vaso || hasD("sedado"), lerma: () => S.f.lerma_unamas || S.f.lerma_guion || S.f.sabe_lerma_vaso || S.f.sabe_motivo_lerma || hasD("cerebro"), dinero: () => S.f.sabe_dinero || hasD("reparto"), cadena: () => S.f.sabe_cadena || S.f.q_candado, super: () => S.f.sabe_superviviente || hasD("superviviente") || hasD("yo"),
  };
  // A question is settled by proving it, or because somebody tells her outright
  const solved = (id) => !!S.f["q_" + id] || STORY.quest[id].auto();
  const F = (k) => (k.startsWith("k_") ? !!KNOW[k.slice(2)]() : k.startsWith("q_") ? solved(k.slice(2)) : k === "act" ? S.act : k === "t" ? S.t : k === "muertos" ? S.dead.length : k === "met" ? S.f._met || 0 : S.f[k] === undefined ? false : S.f[k]);
  const where = (sWho) => (S.dead.includes(sWho) ? null : S.f.preso === sWho ? ["bodega", ...PRISON] : S.loc[sWho] ? [S.loc[sWho], ...(oSpotsFor[S.loc[sWho] + "." + sWho] || oSpotsFor[S.loc[sWho]] || [0, 2.5, "d"])] : sWho === "lerma" && S.act === 1 && S.t >= 45 ? ["salon", 2.3, 5.2, "l"] : WHERE[S.act] && WHERE[S.act][sWho]);
  const oSpotsFor = { bodega: PRISON, cuarto_vera: [-0.2, 3.6, "r"], servicio: [0.9, 2.6, "l"], "salon.tomas": [1.4, 5.1, "d"], "salon.irene": [0.4, 4.9, "r"], "presa.tomas": [0, 3.6, "u"] };
  const API = { F, T: (k) => S.trust[k] || 0, has: (k) => S.clues.includes(k), knows: (k) => S.deds.includes(k), vive: (k) => !S.dead.includes(k), here: (k) => { const w = where(k); return !!w && w[0] === S.room; } };
  const STORY = makeStory(API), N = STORY.nodes;
  const aGuests = ["reme", "lerma", "eladio", "celso", "irene", "tomas", "candela"];

  // ---------- Small utilities ----------
  const wait = (ms) => new Promise((r) => setTimeout(r, bFast ? Math.min(ms, 20) : ms));
  const el = (sTag, sClass, sText) => { const e = document.createElement(sTag); if (sClass) e.className = sClass; if (sText !== undefined) e.textContent = sText; return e; };
  const rich = (e, s) => { e.textContent = ""; s.split("*").forEach((q, i) => { if (q) e.append(i % 2 ? Object.assign(el("b"), { textContent: q }) : document.createTextNode(q)); }); };
  const clockText = (t) => { const m = ((t % 1440) + 1440) % 1440; return String(Math.floor(m / 60)).padStart(2, "0") + ":" + String(Math.floor(m % 60)).padStart(2, "0"); };
  const ease = (a, b, k) => a + (b - a) * k;
  // Wait until the screen is really black, so that nothing half-built is ever seen
  const dark = async () => { nFadeTo = 0; for (let i = 0; i < 45 && nFade > 0.02; i++) await wait(16); };
  let nLoad = 0;
  const loading = async (aTex) => { const p = aTex.filter(Boolean).map((o) => o.ready); const id = ++nLoad; const h = setTimeout(() => nLoad === id && $("#load").classList.add("on"), 260); await Promise.all(p); clearTimeout(h); $("#load").classList.remove("on"); };

  // ---------- Visual state shared by the loop ----------
  let nTime = 0, nNeg = 0, nFlash = 0, nFade = 0, nFadeTo = 1, nShake = 0, bFast = false, bBot = false;
  let oScene = null, aLook = [0, 0], aLookTo = [0, 0], oSfxText = null, nLightning = 0, aBubbles = [], bPaused = false;
  const oFace = { sWho: null, sExpr: "n", bTalk: false, bBlink: false, nBlinkAt: 2, alpha: 0, oCanvas: Object.assign(document.createElement("canvas"), { width: 860, height: 960 }), tex: null, dep: null, sKey: "" };
  const mImg = {};
  const mMouth = {};
  const mouthImg = (w) => (mMouth[w] ||= View.image(`assets/mouth/${w}.webp`));
  // Decoded faces are heavy, so only the most recent ones stay in memory
  const faceImg = (k) => { const p = mImg[k] || View.image(`assets/face/${k}.webp`); delete mImg[k]; mImg[k] = p; const a = Object.keys(mImg); if (a.length > 20) delete mImg[a[0]]; return p; };
  const drawFace = async () => {
    const { sWho, sExpr, bTalk, bBlink } = oFace; if (!sWho) return; const sKey = [sWho, sExpr, bTalk, bBlink].join(); if (sKey === oFace.sKey) return;
    const [oBase, oMouth] = await Promise.all([faceImg(`${sWho}_${sExpr}`), mouthImg(sWho)]);
    if (sWho !== oFace.sWho || !oBase) return; const c = oFace.oCanvas.getContext("2d"); c.clearRect(0, 0, 860, 960); c.drawImage(oBase, 0, 0);
    for (const [b, k] of [[bTalk, `${sWho}_${sExpr}_talk`], [bBlink, `${sWho}_n_blink`]]) if (b && oMouth && PATCH[k]) { const [x, y, w, h, sy] = PATCH[k]; c.drawImage(oMouth, 0, sy, w, h, x, y, w, h); }
    oFace.tex = View.upload(oFace.oCanvas, false, oFace.tex); oFace.sKey = sKey;
  };
  const showFace = async (sWho, sExpr) => {
    if (!sWho) { oFace.sWho = null; return; }
    const sE = (FACES[sWho] || []).includes(sExpr) ? sExpr : "n", bNew = oFace.sWho !== sWho; if (bNew) { oFace.alpha = 0; oFace.sKey = ""; } oFace.sWho = sWho; oFace.sExpr = sE; oFace.dep = View.tex(`assets/face/${sWho}_d.webp`); await Promise.all([faceImg(`${sWho}_${sE}`), oFace.dep.ready]); await drawFace();
  };
  // The library without the dead man: before he dies, and from the moment somebody takes him away
  const noBody = () => S.act === 0 || (S.act >= 2 && !S.seen["ev.asamblea"]);
  const staging = () => View.alive(noBody(), S.act === 3 && noBody());
  const setScene = async (sKind, sId) => {
    if (oScene && oScene.kind === sKind && oScene.id === sId) return;
    staging();
    if (sId !== "negro") await loading([View.tex(`assets/${sKind}/${sId}.webp`), sKind === "zoom" || ["foto", "fotoentera", "cena49"].includes(sId) ? null : View.tex(`assets/${sKind}/${sId}_d.webp`)]);
    if (oScene || nFade > 0.5) await dark();
    oScene = { kind: sKind, id: sId, zoom: sKind === "cg" ? 1.09 : sKind === "zoom" ? 0.94 : 1, t: nTime }; if (sKind !== "bg") oFace.sWho = null; nFadeTo = 1; View.trim();
    oStage.classList.toggle("cg", sKind !== "bg"); if (sKind === "bg" && ROOMS[sId]) $("#place").textContent = ROOMS[sId].name;
  };

  // ---------- Dialogue interface ----------
  const oBalloon = $("#balloon"), oText = $("#balloon .txt"), oName = $("#balloon .who"), oShape = $("#balloon svg"), oMenu = $("#menu"), oInset = $("#inset");
  let fnAdvance = null, bTyping = false, sLastStyle = "";
  const faceUrl = (e) => `url("${new URL(`assets/face/vera_${e}.webp`, document.baseURI).href}")`;
  const balloonPath = (w, h, sStyle, aTail) => {
    const cx = w / 2, cy = h / 2, a = [], n = sStyle === "!" ? 34 : 220, r = (i) => { const q = Math.sin(i * 127.1 + w) * 43758.5; return q - Math.floor(q); };
    const at = (th, k) => { const c = Math.cos(th), s = Math.sin(th), q = (Math.abs(c) ** 3.1 + Math.abs(s) ** 3.1) ** (-1 / 3.1); return [cx + c * q * cx * k, cy + s * q * cy * k]; };
    let bTail = false; const nTail = aTail ? Math.atan2((aTail[1] - cy) / cy, (aTail[0] - cx) / cx) : 9;
    for (let i = 0; i < n; i++) { const th = (i / n) * Math.PI * 2 - Math.PI, k = sStyle === "!" ? (i % 2 ? 1.0 : 1.09 + r(i) * 0.12) : 1 + Math.sin(th * 5 + w) * 0.006 + Math.sin(th * 11 + h) * 0.004; if (aTail && sStyle !== "*" && !bTail && th > nTail - 0.12) { bTail = true; a.push(at(nTail - 0.12, 1), aTail, at(nTail + 0.12, 1)); continue; } if (aTail && sStyle !== "*" && Math.abs(th - nTail) < 0.13) continue; a.push(at(th, k)); }
    return "M" + a.map((p) => p.map((q) => q.toFixed(1)).join(" ")).join("L") + "Z";
  };
  const layout = (sStyle, sSide) => {
    const w = oBalloon.offsetWidth, h = oBalloon.offsetHeight; oShape.setAttribute("viewBox", `0 0 ${w} ${h}`); oShape.style.width = w + "px"; oShape.style.height = h + "px"; const p = oShape.querySelector("path"), s = sStyle === "cap" || sStyle === "doc";
    const aTail = sSide === "npc" ? [w + 46, h * 0.62 + 24] : sSide === "vera" ? [-44, h * 0.62] : null;
    p.setAttribute("d", s ? `M0 3L${w - 2} 0L${w} ${h - 3}L3 ${h}Z` : balloonPath(w, h, sStyle, aTail)); p.style.strokeDasharray = sStyle === "~" ? "9 7" : "";
    const t = oShape.querySelector("g"); t.innerHTML = sStyle === "*" && sSide === "vera" ? `<circle cx="-14" cy="${h * 0.66}" r="9"/><circle cx="-34" cy="${h * 0.76}" r="5"/>` : "";
  };
  let fnSay = null;
  const say = async (sKind, sWho, sExpr, sStyle, sText) => {
    if (fnSay) fnSay(sKind, sWho, sText);
    const bCap = sKind !== "say", bVera = sWho === "vera", sSide = bCap ? "cap" : bVera ? "vera" : "npc"; oMenu.classList.remove("on");
    if (!bCap && !bVera) { if (oScene && oScene.kind !== "bg" && !["lerma_pozo", "reja_tomas", "reja_candela", "cuerpo", "mesa", "mesa10", "cena49", "recuerdo", "retrato", "retrato3", "fotoentera", "orilla", "carcel", "amanecer", "negro"].includes(oScene.id)) { await setScene("bg", S.f._bg || S.room); } if (!oScene || oScene.kind === "bg") await showFace(sWho, sExpr); }
    if (bVera) { const e = (FACES.vera || []).includes(sExpr) ? sExpr : "n"; oInset.style.setProperty("--face", faceUrl(e)); oInset.classList.add("on", "talk"); } else { oInset.classList.remove("talk"); if (bCap) oInset.classList.remove("on"); }
    oBalloon.className = `on ${sSide} ${sKind === "doc" ? "doc" : ""} ${sStyle === "!" ? "shout" : sStyle === "~" ? "low" : sStyle === "*" ? "think" : ""} ${oScene && oScene.kind !== "bg" ? "oncg" : ""}`;
    oName.textContent = bCap ? "" : CAST[sWho].name; rich(oText, sText);
    // Reveal letter by letter without reflowing the balloon
    const aChars = []; const split = (o) => [...o.childNodes].forEach((q) => { if (q.nodeType === 3) { const f = document.createDocumentFragment(); q.data.split(/(\s+)/).forEach((wd) => { if (/^\s+$/.test(wd)) { f.append(wd); return; } const g = el("span", "w"); [...wd].forEach((c) => { const x = el("i", "", c); aChars.push(x); g.append(x); }); f.append(g); }); q.replaceWith(f); } else split(q); }); split(oText);
    layout(bCap ? (sKind === "doc" ? "doc" : "cap") : sStyle, sSide); oBalloon.style.animation = "none"; void oBalloon.offsetWidth; oBalloon.style.animation = "";
    if (sStyle === "!") { nShake = 9; }
    bTyping = true; oBalloon.classList.remove("done"); const nStep = (sKind === "doc" ? 16 : 23) / oMeta.speed; let i = 0; const nPitch = bCap ? 0.9 : CAST[sWho].pitch; let nTalk = 0;
    await new Promise((ok) => {
      fnAdvance = () => { aChars.forEach((x) => x.classList.add("v")); i = aChars.length; };
      const tick = () => { if (bFast || i >= aChars.length) { aChars.forEach((x) => x.classList.add("v")); ok(); return; } const n = nStep < 14 ? 2 : 1; for (let q = 0; q < n && i < aChars.length; q++) aChars[i++].classList.add("v"); const c = aChars[i - 1].textContent; if (!bCap && i % 3 === 0) Sound.fx("blip", nPitch); if (bCap && i % 5 === 0) Sound.fx("tickle"); if (!bCap && !bVera && i % 5 === 0) { nTalk++; oFace.bTalk = nTalk % 2 === 1 && sStyle !== "*"; } setTimeout(tick, /[.!?…]/.test(c) ? nStep * 9 : /[,;:]/.test(c) ? nStep * 4 : nStep); }; tick();
    });
    bTyping = false; oFace.bTalk = false; oBalloon.classList.add("done");
    if (bFast) return wait(bBot ? 0 : 45);
    await new Promise((ok) => { fnAdvance = () => { fnAdvance = null; Sound.fx("page"); ok(); }; });
  };
  const advance = () => { if (fnAdvance) fnAdvance(); };
  let fnPick = null, aOptions = [], iFocus = 0, nTimerEnd = 0, nTimerLen = 0;
  const choose = (aList, nTimer) => new Promise((ok) => {
    oMenu.innerHTML = ""; aOptions = aList; iFocus = 0; oInset.classList.add("on"); if (!oInset.style.getPropertyValue("--face")) oInset.style.setProperty("--face", faceUrl("n"));
    aList.forEach((o, i) => { const b = el("button", "opt" + (o.silent ? " silent" : "") + (o.aux ? " aux" : "")); rich(b, o.text); b.style.setProperty("--i", i); b.onclick = (e) => { e.stopPropagation(); pick(i); }; b.onmouseenter = () => focusOption(i); oMenu.append(b); });
    const oBar = el("div", "bar"); if (nTimer && !oMeta.calm) { oBar.append(el("i")); oMenu.prepend(oBar); nTimerLen = nTimer * 1000; nTimerEnd = performance.now() + nTimerLen; Sound.fx("heart"); } else nTimerEnd = 0;
    oMenu.classList.add("on"); focusOption(0); fnPick = (i) => { fnPick = null; nTimerEnd = 0; oMenu.classList.remove("on"); Sound.fx("ink"); ok(aList[i]); };
    if (oBot) setTimeout(() => { const i = oBot(aList); if (fnPick) fnPick(i); }, 0);
  });
  let oBot = null;
  const pick = (i) => fnPick && fnPick(i);
  const focusOption = (i) => { iFocus = (i + aOptions.length) % aOptions.length; [...oMenu.querySelectorAll(".opt")].forEach((b, k) => b.classList.toggle("sel", k === iFocus)); };

  // ---------- Story runner ----------
  let bTalking = false, oHub = null, bMark = false, bHoldNeg = false;
  // While somebody is talking the clock stops at the end of the act: the scene changes only when the conversation is over
  const LIMIT = { 1: 90, 2: 195, 3: 300 };
  const spend = (n) => { if (S.act === 0) { S.t = Math.max(S.t, Math.min(-122, S.t + 1)); return oHud.time(); } const t0 = S.t; S.t = bTalking && LIMIT[S.act] ? Math.max(t0, Math.min(LIMIT[S.act], t0 + n)) : t0 + n; oHud.time(); if (S.t > t0) oHud.cost(S.t - t0); };
  // Notices wait in line: only one is on screen, always in the same place
  const aNotes = []; let bNoting = false;
  const notes = async () => {
    if (bNoting) return; bNoting = true;
    while (aNotes.length) { const q = aNotes.shift(), o = el("div", "toast " + (q.cls || "")); if (q.img) { const i = new Image(); i.src = q.img; o.append(i); } const d = el("div"); if (q.title) d.append(el("small", "", q.title)); d.append(el("strong", "", q.text)); o.append(d); $("#toasts").append(o); await new Promise((f) => setTimeout(f, bBot ? 0 : q.ms * (aNotes.length > 2 ? 0.6 : 1))); o.classList.add("out"); await new Promise((f) => setTimeout(f, bBot ? 0 : 260)); o.remove(); }
    bNoting = false;
  };
  const toast = (title, text, img, cls) => { aNotes.push({ title, text, img, cls, ms: img ? 3400 : 3000 }); notes(); };
  const giveClue = (k) => { if (S.clues.includes(k)) return; S.clues.push(k); spend(2); Sound.fx("clue"); toast("Prueba nueva", CLUES[k][0], clueImg(k)[0]); };
  // The dinner photograph is assembled on the card with the strips found so far
  const clueImg = (k) => (k === "recuerdo" ? ["assets/cg/recuerdo.webp"] : k === "cena" ? [["c", 1], ["e", 2], ["j", 3], ["r", 4]].filter((q) => S.f["trozo_" + q[0]]).map((q) => `assets/clue/cena${q[1]}.webp`) : [`assets/clue/${k}.webp`]);
  const clueText = (k) => { const q = (STORY.notes[k] || []).find((z) => z[0]()); return q ? q[1] : CLUES[k][1]; };
  const giveDed = (k) => { if (S.deds.includes(k)) return; S.deds.push(k); Sound.fx("deduce"); toast("Deducción nueva", DEDUCTIONS[k][0]); };
  const flash = (n = 1) => { Sound.fx("flash"); nFlash = oMeta.calm ? 0.25 : n; nNeg = 1; };
  const mCmd = {
    music: (s) => Sound.music(s === "none" ? "none" : s), sfx: (s) => { Sound.fx(s); if (s === "bell") nShake = 14; if (s === "thunder") nLightning = 1; }, shake: () => { nShake = 18; }, flash: () => flash(1),
    cg: (s) => setScene("cg", s), zoom: (s) => setScene("zoom", s), bg: (s) => { S.f._bg = s; oFace.sWho = null; return setScene("bg", s); }, clear: async () => { oFace.sWho = null; await setScene("bg", S.f._bg || S.room); },
    fx: async (s) => { const [a, b] = s.split("|"); oSfxText = { a, b, t: nTime }; await wait(500); }, fade: async () => { nFadeTo = 0; await wait(420); nFadeTo = 1; }, wait: (n) => wait(+n),
    set: (k, v) => { S.f[k] = v === undefined ? true : v === "nadie" && k === "preso" ? "nadie" : v; if (k === "preso" && S.act < 2) S.f["enc_" + v] = true; }, unset: (k) => { delete S.f[k]; }, inc: (k) => { S.f[k] = (S.f[k] || 0) + 1; }, trust: (k, n) => { const v = +n; if (!v) return; S.trust[k] = Math.max(-4, Math.min(5, S.trust[k] + v)); if (Math.abs(v) >= 1 && !S.dead.includes(k)) oHud.mood(k, v); },
    clue: giveClue, unclue: (k) => { S.clues = S.clues.filter((q) => q !== k); toast("Falta algo", CLUES[k][0]); }, clue_ded: giveDed, item: (s) => { S.items.push(s); Sound.fx("clue"); toast("Objeto", s); }, met: (k) => { if (!S.f["met_" + k]) { S.f["met_" + k] = true; S.f._met = (S.f._met || 0) + 1; toast("Nuevo en el cuaderno: " + CAST[k].name, WHO[k][0], `assets/face/${k}_n.webp`, "who"); mission(); } },
    t: (n) => spend(+n), until: (n) => { S.t = Math.max(S.t, +n); oHud.time(); }, goal: (s) => { S.goal = s; oHud.goal(true); }, act: (n) => { S.act = +n; oHud.camera(); if (S.act === 1) S.t = 0; if (S.act === 2) S.t = Math.max(S.t, 105); if (S.act === 3) S.t = Math.max(S.t, 210); oHud.time(); bMark = true; }, bulbs: (n) => { S.bulbs += +n; oHud.bulbs(true); toast("Bombillas de flash", `Ahora tengo ${S.bulbs}.`); }, tick: () => { Sound.fx("clock"); },
    move: (k, r) => { S.loc[k] = r; }, kill: (k) => { if (!S.dead.includes(k)) S.dead.push(k); delete S.loc[k]; if (S.f.preso === k) S.f.preso = "nadie"; }, goto: async (r, x, y) => { await enterRoom(r, +x, +y, true); }, air: (n) => { S.air = +n; }, airoff: () => { S.air = 0; bWarned = false; oHud.place(); }, end: (k) => { S.ending = k; }, hub: () => {}, endhub: () => {}, timer: () => {},
  };
  const PLACE_OF = { reme: "cocina", tomas: "embarcadero", celso: "capilla", irene: "salón", eladio: "salón", lerma: "comedor", candela: "vestíbulo" };
  // The opening mission: nobody goes upstairs before meeting the seven
  const mission = () => { if (S.act !== 0 || S.seen["p.anselmo"]) return; const n = S.f._met || 0, a = aGuests.filter((k) => !S.f["met_" + k]); mCmd.goal(a.length ? `Conoce a los siete antes de subir: *${n} de 7*. ${a.length === 1 ? "Falta" : "Faltan"} ${a.map((k) => `*${CAST[k].name.replace("Sargento ", "").replace("Padre ", "").replace("Dr. ", "")}* (${PLACE_OF[k]})`).join(", ")}.` : "Ya conoces a los siete. Don Anselmo te espera *en el primer piso, en la biblioteca*."); };
  // What Vera knows, as plain sentences. Returns [id, section, question, answer | null, hint, isBest]
  const facts = () => STORY.facts.filter((q) => q[3]()).map(([id, sec, q, , a, h]) => { const i = a.findIndex((z) => z[0]()); return [id, sec, q, i < 0 ? null : a[i][1], h, i === 0]; });
  // Her open questions: each answer shows up only when something she has seen makes it thinkable
  const questions = () => QUESTIONS.map(([n, l]) => ({ name: n, list: l.filter((q) => STORY.quest[q.id].when() || S.f["q_" + q.id]).map((q) => { const c = STORY.quest[q.id], a = q.opts.filter((z, i) => !c.opts[i] || c.opts[i]()); return { id: q.id, sText: q.q, ok: q.ok, oral: !!q.oral, ded: q.ded, opts: a, bMore: a.length < q.opts.length, bDone: solved(q.id), sTold: S.f["q_" + q.id] ? "" : (c.told.find((z) => z[0]()) || [0, "Lo he sacado juntando dos pruebas."])[1] }; }) }));
  const noticeFacts = () => {
    S.know ||= {}; const l = questions().flatMap((q) => q.list), aNew = l.filter((q) => !S.know[q.id] && !q.bDone), aWider = l.filter((q) => S.know[q.id] && !q.bDone && q.opts.length > S.know[q.id]), aTold = l.filter((q) => q.bDone && S.know[q.id] && S.know[q.id] !== 99);
    l.forEach((q) => { S.know[q.id] = q.bDone ? 99 : q.opts.length; }); if (aNew.length || aWider.length) { S.fresh = [...new Set([...(S.fresh || []), ...aNew, ...aWider].map((q) => q.id || q))]; oHud.dot(); }
    if (aNew.length) toast("El cuaderno pregunta", aNew.length === 1 ? aNew[0].sText : `${aNew.length} preguntas nuevas`, null, "know"); aTold.filter((q) => q.sTold).slice(0, 1).forEach((q) => toast("Una pregunta menos", q.sText, null, "know"));
  };
  const visible = (o) => !o[2] || o[2]();
  const runOps = async (aOps, sNode) => {
    for (const o of aOps) {
      if (S.ending) return "fin";
      const bSkip = oHub && oHub.quiet && o[0] !== "menu" && o[0] !== "if" && !(o[0] === "cmd" && o[1] === "hub");
      if (o[0] === "if") { const r = await runOps(o[1]() ? o[2] : o[3], sNode); if (r) return r; continue; }
      if (bSkip) continue;
      if (o[0] === "go") return o[1];
      if (o[0] === "cap") await say("cap", null, "", "", o[1]);
      if (o[0] === "doc") await say("doc", null, "", "", o[1]);
      if (o[0] === "say") await say("say", o[1], o[2], o[3], o[4]);
      if (o[0] === "cmd") {
        if (o[1] === "hub") { const sWho = o[2]; oHub = { who: sWho, node: sNode, quiet: oHub && oHub.node === sNode }; if (!oHub.quiet || !oFace.sWho) { const w = where(sWho); S.f._bg = w ? w[0] : S.room; await setScene("bg", S.f._bg); await showFace(sWho, "n"); } continue; }
        const r = mCmd[o[1]] && mCmd[o[1]](...o.slice(2)); if (r && r.then) await r; if (o[1] === "end") return "fin";
      }
      if (o[0] === "menu") {
        const bHub = oHub && oHub.node === sNode; let a = o[2].filter((q) => visible(q) && (q[3] || !S.once[sNode + ">" + q[1]] || (!bHub && !sNode.startsWith("o.")))).map((q) => ({ text: q[0], go: q[1], sticky: q[3], silent: q[4] }));
        if (bHub) { const w = oHub.who; if (S.act >= 1 && S.clues.length && !(w === "lerma" && S.f.lerma_enfrentado)) a.push({ text: "Enseñarle una prueba…", aux: "show" }); if (S.act >= 1 && !S.f["ret_" + w] && !S.f.camara_quitada && S.bulbs > 0 && N["retrato." + w]) a.push({ text: "Hacerle un retrato (1 bombilla)", aux: "photo" }); }
        if (bHub) a.push({ text: "Marcharse", go: "fin", aux: "bye" });
        if (!a.length) continue;
        if (!oBalloon.classList.contains("npc")) { oBalloon.classList.add("keep"); if (oBalloon.classList.contains("vera")) layout("", "none"); } if (bHub && oHub.quiet) oBalloon.classList.remove("on");
        const c = await choose(a, o[1]); if (oHub) oHub.quiet = false;
        if (c.aux === "show") { const k = await Notebook.pick(oHub.who); if (!k) { oHub.quiet = true; return sNode; } const id = N[`${oHub.who}:${k}`] ? `${oHub.who}:${k}` : `${oHub.who}:_`; if (!S.seen[id + k]) { S.seen[id + k] = 1; spend(3); } return id; }
        if (c.aux === "photo") { S.bulbs--; oHud.bulbs(true); spend(2); flash(1); await wait(700); return "retrato." + oHub.who; }
        S.once[sNode + ">" + c.go] = 1; if (bHub && !c.sticky && c.go !== "fin") spend(3); if (c.go !== "fin" && !c.silent) { oBalloon.classList.remove("on"); }
        return c.go;
      }
    }
    return null;
  };
  const ownScene = (aOps) => { for (const o of aOps || []) { if (o[0] === "if") { const q = ownScene(o[1]() ? o[2] : o[3]); if (q !== undefined) return q; } else if (o[0] === "go") return ownScene(N[o[1]]); else if (o[0] === "cmd" && ["cg", "bg", "zoom", "clear", "hub"].includes(o[1])) return true; else if (o[0] !== "cmd") return false; } return undefined; };
  const talk = async (sNode) => {
    if (bTalking) return; bTalking = true; oStage.classList.add("talking"); oHub = null; oPrompt.classList.remove("on"); const sWas = S.room; let id = sNode;
    if (!oScene) { S.f._bg = S.room; if (!ownScene(N[id])) await setScene("bg", S.room); }
    while (id && id !== "fin" && N[id]) { S.seen[id] = 1; const sPrev = id; if (oHub && id === oHub.node) oHub.quiet = true; id = (await runOps(N[id], id)) || "fin"; if (id === "fin" && oHub && sPrev !== oHub.node && !S.ending && !N[sPrev].some((q) => q[0] === "go" || q[0] === "menu" || q[0] === "if")) id = "fin"; if (id === "fin" && sPrev === "retrato.fin" && oHub) id = oHub.node; }
    bHoldNeg = false; oBalloon.className = ""; oMenu.classList.remove("on"); oInset.classList.remove("on", "talk");
    if (S.ending) { bTalking = false; return finish(S.ending); }
    await dark(); staging(); await loading([View.tex(`assets/map/${S.room}.webp`), View.tex(`assets/map/${S.room}_y.png`, true)]); placeNpcs(); oHud.place(); oScene = null; oFace.sWho = null; oStage.classList.remove("talking", "cg"); bTalking = false; nFadeTo = 1; noticeFacts(); if (bMark) { bMark = false; checkpoint(); } roomSound(); save(); checkEvent();
  };
  const checkEvent = () => {
    if (S.ending || ROOMS[S.room].under) return; let e = null;
    if (S.act === 1 && S.t >= 90) e = "ev.junta"; if (S.act === 2 && S.t >= 195) e = "ev.crecida"; if (S.act === 3 && S.t >= 300) e = "ev.asamblea"; if (e && !S.seen[e]) talk(e);
  };

  // ---------- Saving ----------
  const snapshot = () => { const { cps, ...o } = S; return JSON.parse(JSON.stringify(o)); };
  const save = () => { if (!S.ending) store.set(SAVE, S); };
  const checkpoint = () => { S.cps[S.act] = snapshot(); };

  // ---------- Exploration ----------
  const oPrompt = $("#prompt"), mKeys = {}; let oCam = { x: 0, y: 0 }, aNpcs = [], oTarget = null, nExitLock = 0, nStep = 0, nWalk = 0, nIdle = 0, nCool = 0, oGhost = null, aMarks = [], oStick = null, bWarned = false;
  const mapOf = () => MAPS[S.room];
  const blocked = (x, y, r = 0.2) => { const m = mapOf(); if (y < 0.12 || y > m.d - 0.05 || Math.abs(x) > m.w / 2 - 0.12) return true; for (let i = 0; i < 9; i++) { const a = i * 0.785, q = i === 8 ? 0 : r, gx = Math.floor((x + Math.cos(a) * q + m.w / 2) * 10), gy = Math.floor((y + Math.sin(a) * q * 0.7) * 10); if (m.grid[gy] && m.grid[gy][gx] === "1") return true; } return false; };
  const freeSpot = (x, y) => { for (let r = 0; r < 4; r += 0.1) for (let a = 0; a < 6.28; a += 0.5) { const u = x + Math.cos(a) * r, v = y + Math.sin(a) * r; if (!blocked(u, v, 0.26)) return [u, v]; } return [x, y]; };
  const placeNpcs = () => { aNpcs = aGuests.map((k) => { const w = where(k); if (!w || w[0] !== S.room) return null; const [x, y] = k === S.f.preso ? [w[1], w[2]] : freeSpot(w[1], w[2]); return { who: k, x, y, dir: w[3] || "d", base: w[3] || "d" }; }).filter(Boolean); };
  const spotOn = (i) => { const c = STORY.conds[`${S.room}.s${i}`]; return !c || c(); };
  const roomSound = () => {
    const r = ROOMS[S.room]; Sound.ambience(r.under ? "under" : r.out ? "rain" : "inside");
    if (bTalking) return; Sound.music(S.act === 0 ? (r.music === "crimen" ? "anselmo" : r.music) : r.under || r.music === "agua" || r.music === "fuera" ? r.music : S.act === 3 ? "tension2" : r.music === "hall" && S.act === 2 ? "tension1" : r.music);
  };
  const enterRoom = async (sRoom, x, y, bQuiet) => {
    if (!bQuiet) { bPaused = true; await dark(); }
    S.room = sRoom; staging(); await loading([View.tex(`assets/map/${sRoom}.webp`), View.tex(`assets/map/${sRoom}_y.png`, true), View.tex(ROOMS[sRoom].under ? "assets/spr/buzo.webp" : "assets/spr/vera.webp")]);
    [S.x, S.y] = freeSpot(x, y); placeNpcs(); aNpcs.forEach((n) => View.tex(`assets/spr/${n.who}.webp`)); oCam = View.camera(mapOf(), S.x, S.y); nExitLock = 1; aMarks = []; oGhost = null; oTarget = null; bPaused = false; oHud.place(); View.trim();
    const iGhost = ROOMS[sRoom].spots.findIndex((s, i) => s[5] === "ghost" && spotOn(i)); if (iGhost >= 0) { const s = ROOMS[sRoom].spots[iGhost]; View.tex("assets/spr/mateo.webp"); oGhost = { x: s[1], y: s[2], t: nTime + 0.5, id: s[0] }; }
    if (!bQuiet) { nFadeTo = 1; roomSound(); save(); }
    ROOMS[sRoom].exits.forEach((e) => { if (MAPS[e[2]]) View.image(`assets/map/${e[2]}.webp`); });
  };
  const useExit = async (e, i) => {
    const c = STORY.conds[`${S.room}.e${i}`]; nExitLock = 1; if (c && !c()) { if (e[7]) return talk(e[7]); return toast("Cerrado", S.act === 0 ? "Aún no es momento de entrar ahí." : "No se puede pasar."); }
    if (e[2] === "$sube") return talk("b.sube"); Sound.fx(ROOMS[S.room].under ? "bubble" : "door"); await enterRoom(e[2], e[3], e[4]); checkEvent();
  };
  const REACH = 4.6;
  const shoot = () => {
    if (bTalking || bPaused || nCool > 0) return; if (S.act === 0) { if (S.seen["inicio.fin"]) toast("Todavía no", "Don Anselmo no quiere fotos antes de las doce."); return; } if (S.f.camara_quitada) return toast("Sin cámara", "El sargento se la ha quedado."); if (ROOMS[S.room].under) return;
    if (S.bulbs <= 0) { Sound.fx("wrong"); return toast("Sin bombillas", !S.f.bombillas1 ? "Me quedan cuatro en la maleta, en mi cuarto." : !S.f.bombillas2 ? "A lo mejor alguien compró más." : "Se acabaron."); }
    S.bulbs--; oHud.bulbs(true); nCool = 2.4; flash(1); let bHit = false;
    ROOMS[S.room].spots.forEach((s, i) => { if (!s[5] || !spotOn(i) || S.f["rev_" + s[0]]) return; const d = Math.hypot(s[1] - S.x, s[2] - S.y); if (d > REACH) return; bHit = true; if (s[5] === "flash") { if (s[0] === "o.estanteria") { S.f._handsAt = nTime; [0, 260, 620, 900].forEach((q) => setTimeout(() => Sound.fx("drip"), q)); } S.f["rev_" + s[0]] = true; } else { oGhost = { x: s[1], y: s[2], t: nTime, id: s[0], bShot: true }; setTimeout(() => talk(s[0]), oMeta.calm || bFast ? 200 : 1500); } });
    if (!bHit) aMarks.push({ x: S.x, y: S.y, t: nTime, kind: "none" }); save();
  };
  // The flash hums when something hidden is near: 0 nothing, 1 to 3 closer and closer
  let nHum = 0, nHumAt = 0;
  const hum = (dt) => {
    let b = 99; if (!ROOMS[S.room].under && !S.f.camara_quitada) ROOMS[S.room].spots.forEach((s, i) => { if (s[5] && spotOn(i) && !S.f["rev_" + s[0]]) b = Math.min(b, Math.hypot(s[1] - S.x, s[2] - S.y)); });
    const n = b < 1.9 ? 3 : b < 3.4 ? 2 : b < 5.2 ? 1 : 0; if (n !== nHum) { nHum = n; $("#bulbs").dataset.hum = n; } nHumAt -= dt; if (n && nHumAt <= 0) { nHumAt = [0, 1.5, 0.85, 0.42][n]; Sound.fx("hum", n); }
  };
  const interact = () => { if (bTalking || bPaused || !oTarget) return; const o = oTarget; Sound.fx("ink"); if (o.npc) { const n = o.npc; return talk(S.act === 0 ? "p." + n.who : n.who); } if (o.exit) return useExit(...o.exit); if (o.spot[0] === "$preso") return talk(S.f.preso); talk(o.spot[0]); };
  const update = (dt) => {
    if (bTalking || bPaused || Notebook.open || oPanel.classList.contains("on")) return;
    let dx = (mKeys.ArrowRight || mKeys.KeyD ? 1 : 0) - (mKeys.ArrowLeft || mKeys.KeyA ? 1 : 0), dy = (mKeys.ArrowUp || mKeys.KeyW ? 1 : 0) - (mKeys.ArrowDown || mKeys.KeyS ? 1 : 0); if (oStick) { dx = oStick.dx; dy = -oStick.dy; }
    const n = Math.hypot(dx, dy), bUnder = ROOMS[S.room].under, nFloodNow = flood(), nV = (bUnder ? 1.5 : mKeys.ShiftLeft || mKeys.ShiftRight || (oStick && n > 0.95) ? 4.3 : 2.9) * (nFloodNow ? 0.75 : 1);
    if (n > 0.15) {
      dx /= Math.max(1, n); dy /= Math.max(1, n); S.dir = Math.abs(dx) > Math.abs(dy) * 1.1 ? (dx > 0 ? "r" : "l") : dy > 0 ? "u" : "d"; const sx = dx * nV * dt, sy = dy * nV * dt * 1.08; const hit = (x, y) => blocked(x, y) || aNpcs.some((q) => Math.hypot(q.x - x, q.y - y) < 0.42);
      const bX = !hit(S.x + sx, S.y), x0 = S.x, y0 = S.y; if (bX) S.x += sx; if (!hit(S.x, S.y + sy)) S.y += sy;
      // Slip around corners and slanted furniture instead of getting stuck
      if (Math.hypot(S.x - x0, S.y - y0) < 0.2 * nV * dt) { const k = nV * dt * 0.75; if (Math.abs(dx) > 0.85) { const q = [1, -1].find((z) => !hit(S.x + Math.sign(dx) * 0.12, S.y + z * 0.3) && !hit(S.x, S.y + z * k)); if (q) S.y += q * k; } else if (Math.abs(dy) > 0.85) { const q = [1, -1].find((z) => !hit(S.x + z * 0.3, S.y + Math.sign(dy) * 0.12) && !hit(S.x + z * k, S.y)); if (q) S.x += q * k; } } nWalk += dt * nV * 1.05; nStep += dt * nV; if (nStep > 0.82) { nStep = 0; Sound.fx("step", nFloodNow ? "water" : ROOMS[S.room].step); }
    nIdle = 0; } else { nWalk = 0; nIdle += dt; }
    const c = View.camera(mapOf(), S.x, S.y); oCam.x = ease(oCam.x, c.x, Math.min(1, dt * 6)); oCam.y = ease(oCam.y, c.y, Math.min(1, dt * 6));
    aNpcs.forEach((q) => { const d = Math.hypot(q.x - S.x, q.y - S.y); q.dir = d < 1.7 ? (Math.abs(S.x - q.x) > Math.abs(S.y - q.y) ? (S.x > q.x ? "r" : "l") : S.y > q.y ? "u" : "d") : q.base; });
    hum(dt);
    // Nearest thing worth touching
    let b = 1.25; oTarget = null; aNpcs.forEach((q) => { if (q.who === S.f.preso) return; const d = Math.hypot(q.x - S.x, q.y - S.y) - 0.15; if (d < b) { b = d; oTarget = { npc: q, x: q.x, y: q.y, z: 1.9, label: CAST[q.who].name, verb: "Hablar" }; } });
    ROOMS[S.room].spots.forEach((s, i) => { if (!spotOn(i) || s[5] === "ghost" || (s[5] === "flash" && !S.f["rev_" + s[0]])) return; const d = Math.hypot(s[1] - S.x, s[2] - S.y); if (d < Math.min(b, 1.15)) { b = d; oTarget = { spot: s, x: s[1], y: s[2] + 0.35, z: 1.0, label: s[0] === "$preso" ? CAST[S.f.preso].name : s[3], verb: s[0] === "$preso" ? "Hablar" : "Examinar" }; } });
    // Doors: the whole width of the frame works, by walking into it or with E
    let bZone = false; ROOMS[S.room].exits.forEach((e, i) => {
      const bV = e[5] === "n" || e[5] === "s", nA = Math.abs(bV ? S.x - e[0] : S.y - e[1]), nD = Math.abs(bV ? S.y - e[1] : S.x - e[0]), nOut = { n: S.y - e[1], s: e[1] - S.y, w: e[0] - S.x, e: S.x - e[0] }[e[5]];
      if (!(nA < 1.15 && (nD < 1.25 || nOut > 0))) return; bZone = true; const bPush = n > 0.15 && { n: dy > 0.3, s: dy < -0.3, w: dx < -0.3, e: dx > 0.3 }[e[5]];
      if (bPush && !nExitLock) { const k = dt * 2.4, q = Math.sign(bV ? e[0] - S.x : e[1] - S.y) * Math.min(k, nA); if (bV) { if (!blocked(S.x + q, S.y)) S.x += q; } else if (!blocked(S.x, S.y + q)) S.y += q; if (nA < 0.9 && (nD < 0.62 || nOut > 0)) { nExitLock = 1; useExit(e, i); return; } }
      if (!oTarget && nD < 1.1) { const c = STORY.conds[`${S.room}.e${i}`], bUp = e[2] === "$sube"; oTarget = { exit: [e, i], x: e[0], y: e[1], z: 1.0, label: bUp ? "a la superficie" : ROOMS[e[2]].name, verb: bUp ? "Subir" : c && !c() ? "Cerrado" : "Ir a" }; }
    });
    if (!bZone || n <= 0.15) nExitLock = 0; if (bTalking || bPaused) return;
    oPrompt.classList.toggle("on", !!oTarget); if (oTarget) { const s = `${oTarget.verb}: ${oTarget.label}`; if (oPrompt.lastChild.textContent !== s) oPrompt.lastChild.textContent = s; }
    if (oGhost && !oGhost.bShot && nTime - oGhost.t > 1.7) oGhost = null;
    if (S.air > 0) { S.air -= dt; oHud.air(); if (S.air < 40 && !bWarned) { bWarned = true; toast("Aire", "Tomás ha dado un tirón de la cuerda."); Sound.fx("heart"); } if (S.air <= 0) { S.air = 0; bWarned = false; talk("b.sinaire"); } if (Math.random() < dt * 0.8) Sound.fx("bubble"); }
  };
  // Everybody fidgets at their own pace: a loop of eight drawings, then a pause
  const gestureOf = (q) => { const k = (nTime + q.x * 7.3 + q.y * 3.1) % (5.2 + (q.who.length % 3)), i = Math.floor(k * 3.2); return i < 8 ? 1 + i : 0; };
  const flood = () => (FLOOD[S.act] && !(S.f.compuertas && S.act === 3 && S.t > 270) ? FLOOD[S.act][S.room] || 0 : 0);

  // ---------- Frame ----------
  const ROOM_AMB = () => (ROOMS[S.room].under ? 0.3 : ROOMS[S.room].out ? 0.3 : S.act === 0 ? 0.62 : S.f.compuertas ? 0.16 : 0.26);
  let nLast = 0;
  const frame = (ms) => {
    requestAnimationFrame(frame); const dt = Math.min(0.05, (ms - nLast) / 1000 || 0); nLast = ms; tick(dt);
  };
  const tick = (dt) => {
    nTime += dt; nCool = Math.max(0, nCool - dt); nFade = nFade + Math.sign(nFadeTo - nFade) * Math.min(Math.abs(nFadeTo - nFade), dt * 5.5); nFlash = Math.max(0, nFlash - dt * 3.4); nNeg = Math.max(0, nNeg - dt * (nNeg > 0.75 ? 0.16 : 1.5)); if (bHoldNeg) nNeg = Math.max(nNeg, 0.94); nShake = Math.max(0, nShake - dt * 26); nLightning = Math.max(0, nLightning - dt * 2.2); aLook = aLook.map((q, i) => ease(q, aLookTo[i], Math.min(1, dt * 4)));
    if (!bTalking && ROOMS[S.room].out && S.act < 4 && Math.random() < dt * 0.05) { nLightning = oMeta.calm ? 0.25 : 1; setTimeout(() => Sound.fx("thunder"), 500 + Math.random() * 900); }
    update(dt); const aShake = oMeta.calm ? [0, 0] : [Math.sin(nTime * 71) * nShake * 0.6, Math.cos(nTime * 83) * nShake * 0.6];
    if (oScene) {
      const aL = [aLook[0] + Math.sin(nTime * 0.4) * 0.16, aLook[1] + Math.cos(nTime * 0.33) * 0.12]; oFace.nBlinkAt -= dt; if (oFace.nBlinkAt < 0) { oFace.bBlink = !oFace.bBlink && oFace.sWho !== "celso" && oFace.sExpr !== "miedo"; oFace.nBlinkAt = oFace.bBlink ? 0.13 : 1.6 + Math.random() * 3.6; } drawFace(); if (oFace.sWho) oFace.alpha = Math.min(1, oFace.alpha + dt * 5);
      const bUnder = ["pueblo", "templo", "campana", "escafandra"].includes(oScene.id); oScene.zoom = oScene.kind === "zoom" ? 0.94 + 0.13 * (1 - Math.exp(-(nTime - oScene.t) * 2.1)) + Math.min(0.06, (nTime - oScene.t) * 0.0035) : ease(oScene.zoom, 1, dt * 0.35);
      View.scene({ ...oScene, look: aL, time: nTime, under: bUnder, zoom: oScene.kind === "cg" ? 1.02 + (oScene.zoom - 1) : oScene.kind === "zoom" ? oScene.zoom : 1.0, face: oFace.sWho && oFace.sKey ? { tex: oFace.tex, dep: oFace.dep.t, x: 872, y: 8 + (1 - oFace.alpha) * 22 + Math.sin(nTime * 1.3) * 2.2, scale: 0.98 + Math.sin(nTime * 1.3) * 0.002, alpha: oFace.alpha } : null });
      View.post({ amb: 1, vig: oScene.kind === "bg" ? 0.75 : 0.35, neg: Math.max(nNeg, bUnder && oScene.kind === "bg" ? 0.88 : 0), flash: nFlash + nLightning * 0.25, fade: nFade, time: nTime, shake: aShake });
    } else if (MAPS[S.room]) {
      const m = mapOf(), r = ROOMS[S.room], nF = flood(), aS = [{ who: r.under ? "buzo" : "vera", x: S.x, y: S.y, dir: S.dir, frame: r.under ? 0 : nWalk ? 1 + (Math.floor(nWalk * 6.9) % 12) : nIdle < 0.7 ? 0 : 13 + (Math.floor((nIdle - 0.7) * 2.6) % 6), bob: r.under ? Math.sin(nTime * 2) * 4 : 0 }, ...aNpcs.map((q) => ({ ...q, frame: gestureOf(q), bob: 0 }))];
      if (oGhost) { const k = nTime - oGhost.t; if (k > 0) aS.push({ who: "mateo", x: oGhost.x, y: oGhost.y, dir: "d", frame: 0, ghost: true, alpha: Math.max(0, Math.min(1, k * 4, (1.7 - k) * 3)) }); }
      const aP = View.project(m, oCam, S.x, S.y, 0.8), aL = [[aP[0], aP[1], r.under ? 290 : 240, 0]].map((q) => q.slice(0, 3)); r.lights.forEach(([x, y, k], i) => { const p = View.project(m, oCam, x, y, 0.9), fl = 1 + Math.sin(nTime * (7 + i) + i * 9) * 0.02 + Math.sin(nTime * 17 + i * 5) * 0.015; if (S.f.compuertas && i > 0) return; aL.push([p[0], p[1], k * 120 * fl]); });
      const mk = S.room === "biblioteca" && S.f["rev_o.estanteria"] ? prints() : [];
      if (View.map({ oMap: m, sRoom: S.room, cam: oCam, time: nTime, flood: nF, under: r.under, sprites: aS, marks: mk })) View.post({ amb: ROOM_AMB() + nLightning * 0.8 + (nNeg > 0.05 ? nNeg * 0.8 : 0), lights: aL, neg: Math.max(nNeg, r.under ? 0.9 : 0), flash: nFlash, fade: nFade, time: nTime, shake: aShake, vig: 0.3 });
    }
    overlay(dt);
    if (nTimerEnd && fnPick && !Notebook.open) { const k = (nTimerEnd - performance.now()) / nTimerLen, b = oMenu.querySelector(".bar i"); if (b) b.style.transform = `scaleX(${Math.max(0, k)})`; if (k <= 0) { const i = aOptions.findIndex((q) => q.silent); pick(i >= 0 ? i : aOptions.length - 1); } }
  };

  // ---------- 2D overlay: rain, bubbles, markers, lettering ----------
  const aRain = Array.from({ length: 130 }, () => [Math.random() * 1400, Math.random() * 760, 0.6 + Math.random() * 0.8]);
  // Four prints on the bookcase, one after another, each with its own drip
  const prints = () => { const t = View.tex("assets/spr/huellas.webp"); if (!t.t) return []; const k = S.f._handsAt === undefined || S.f._handsAt > nTime ? 9 : nTime - S.f._handsAt; return [0, 1, 2, 3].map((i) => { const q = Math.max(0, Math.min(1, (k - i * 0.32) / 0.5)); return { x: HANDS[i][0], y: HANDS[i][1], z: HANDS[i][2], tex: t.t, cell: [i / 4, 0, 0.25, 0.25 + 0.75 * Math.max(0, Math.min(1, (k - i * 0.32 - 0.2) / 2.2))], w: HANDS[i][3], h: HANDS[i][3] * 1.6, alpha: q * 0.92 }; }); };
  const HANDS = [[2.55, 6.95, 1.5, 70], [3.3, 6.95, 1.72, 70], [2.78, 6.95, 0.85, 66], [3.5, 6.95, 0.98, 66]];
  const overlay = (dt) => {
    const c = oPen; c.setTransform(oFxCanvas.width / 1280, 0, 0, oFxCanvas.height / 720, 0, 0); c.clearRect(0, 0, 1280, 720); const r = ROOMS[S.room], bMap = !oScene && !$("#title").classList.contains("on");
    const bRain = (bMap && r.out) || (oScene && ((oScene.kind === "bg" && ROOMS[oScene.id] && ROOMS[oScene.id].out) || ["titulo", "camino", "portada"].includes(oScene.id)));
    if (bRain && !S.ending) { c.strokeStyle = "rgba(236,229,214,.55)"; c.lineWidth = 1.5; c.beginPath(); aRain.forEach((d) => { d[1] += dt * 1150 * d[2]; d[0] -= dt * 210 * d[2]; if (d[1] > 740) { d[1] = -40; d[0] = Math.random() * 1500; } c.moveTo(d[0], d[1]); c.lineTo(d[0] + 7 * d[2], d[1] - 38 * d[2]); }); c.stroke(); }
    const bUnder = (bMap && r.under) || (oScene && ["pueblo", "templo", "campana", "escafandra"].includes(oScene.id)); if (bUnder) { if (Math.random() < dt * 9) aBubbles.push([Math.random() * 1280, 740, 2 + Math.random() ** 3 * 15, Math.random() * 6]); } aBubbles = aBubbles.filter((b) => { b[1] -= dt * (50 + b[2] * 6); if (!bUnder || b[1] < -30) return false; c.lineWidth = 2; c.strokeStyle = bMap || oScene.kind === "bg" ? INK : PAPER; c.beginPath(); c.arc(b[0] + Math.sin(nTime * 2 + b[3]) * 6, b[1], b[2], 0, 7); c.stroke(); c.beginPath(); c.arc(b[0] + Math.sin(nTime * 2 + b[3]) * 6, b[1], b[2] * 0.62, 3.6, 4.6); c.stroke(); return true; });
    if (bMap && !bPaused && nFade > 0.6 && MAPS[S.room]) {
      const m = mapOf();
      r.exits.forEach((e) => { const p = View.project(m, oCam, e[0], e[1], 0), k = Math.sin(nTime * 3.4) * 4; const [ux, uy] = { n: [0, -1], s: [0, 1], w: [-1, 0], e: [1, 0] }[e[5]]; const off = e[5] === "n" ? 6 : e[5] === "s" ? 2 : 14; const x = Math.max(30, Math.min(1250, p[0] + ux * (off + k))), y = Math.max(x > 1060 ? 142 : x < 420 ? 86 : 30, Math.min(x > 900 ? 640 : 690, p[1] + uy * (off + k))); c.save(); c.translate(x, y); c.rotate(Math.atan2(uy, ux)); c.beginPath(); c.moveTo(13, 0); c.lineTo(-8, -13); c.lineTo(-3, 0); c.lineTo(-8, 13); c.closePath(); c.lineWidth = 6; c.strokeStyle = INK; c.lineJoin = "round"; c.stroke(); c.fillStyle = PAPER; c.fill(); c.restore(); });
      r.spots.forEach((s, i) => { if (!spotOn(i) || s[5] === "ghost") return; const bHid = s[5] === "flash" && !S.f["rev_" + s[0]], p = View.project(m, oCam, s[1], s[2] + 0.45, 1.0); if (bHid) { if (Math.hypot(s[1] - S.x, s[2] - S.y) > 2.3) return; const k = (nTime * 0.42 + i) % 1; if (k < 0.16) { const q = Math.sin((k / 0.16) * Math.PI) * 15; c.fillStyle = PAPER; c.beginPath(); for (let a = 0; a < 8; a++) { const l = a % 2 ? q * 0.22 : q; c.lineTo(p[0] + Math.cos(a * 0.785) * l, p[1] + Math.sin(a * 0.785) * l); } c.fill(); } return; } const bSel = oTarget && oTarget.spot === s, z = bSel ? 8 : 4.5 + Math.sin(nTime * 3 + i) * 0.8; c.beginPath(); c.arc(p[0], p[1], z, 0, 7); c.lineWidth = 4; c.strokeStyle = INK; c.stroke(); c.fillStyle = S.seen[s[0]] && !bSel ? "#8f877a" : PAPER; c.fill(); });
      if (oTarget && !oTarget.exit) { const p = View.project(m, oCam, oTarget.x, oTarget.y, oTarget.npc ? 2.12 : 1.0), y = p[1] - (oTarget.npc ? 14 : 26) + Math.sin(nTime * 4) * 3; c.beginPath(); c.moveTo(p[0], y + 12); c.lineTo(p[0] - 10, y - 5); c.lineTo(p[0] + 10, y - 5); c.closePath(); c.lineWidth = 6; c.strokeStyle = INK; c.lineJoin = "round"; c.stroke(); c.fillStyle = PAPER; c.fill(); }
    }
    if (oSfxText) { const k = nTime - oSfxText.t; if (k > 2.1) oSfxText = null; else { const z = k < 0.16 ? 0.5 + (k / 0.16) * 0.62 : 1.12 - Math.min(0.12, (k - 0.16) * 0.6), a = Math.min(1, (2.1 - k) * 2.5); c.save(); c.globalAlpha = a; c.translate(400 + Math.sin(nTime * 50) * Math.max(0, 6 - k * 9), 250); c.rotate(-0.13); c.transform(1, 0, -0.16, 1, 0, 0); c.scale(z, z); c.textAlign = "center"; c.lineJoin = "round"; c.font = "190px 'Reggae One'"; c.lineWidth = 30; c.strokeStyle = PAPER; c.strokeText(oSfxText.a, 0, 60); c.lineWidth = 14; c.strokeStyle = INK; c.strokeText(oSfxText.a, 0, 60); c.fillStyle = INK; c.fillText(oSfxText.a, 0, 60); c.font = "58px 'Reggae One'"; c.lineWidth = 16; c.strokeStyle = PAPER; c.strokeText(oSfxText.b, 150, 150); c.fillStyle = INK; c.fillText(oSfxText.b, 150, 150); c.restore(); } }
  };

  // ---------- HUD ----------
  const oHud = {
    time: () => { $("#clock").textContent = clockText(S.t); const n = { 1: 90, 2: 195, 3: 300 }[S.act]; $("#limit").textContent = n ? (S.t >= n && bTalking ? "en cuanto te despidas" : "hasta las " + clockText(n)) : ""; $("#clock").parentNode.classList.toggle("hot", !!n && n - S.t <= 20); },
    place: () => { $("#place").textContent = ROOMS[S.room].name; $("#air").classList.toggle("on", S.air > 0); }, air: () => { $("#air").classList.add("on"); $("#air i").style.transform = `scaleX(${Math.max(0, S.air / 240)})`; },
    cost: (n) => { const o = $("#cost"); oHud.nSum = (o.classList.contains("on") ? oHud.nSum || 0 : 0) + n; o.textContent = `+${oHud.nSum} min`; o.classList.add("on"); clearTimeout(oHud.nCost); oHud.nCost = setTimeout(() => o.classList.remove("on"), 1900); },
    bulbs: (b) => { const o = $("#bulbs"); o.querySelector("b").textContent = S.bulbs; o.classList.toggle("none", S.bulbs <= 0); if (b) { o.classList.remove("ping"); void o.offsetWidth; o.classList.add("ping"); } },
    camera: () => { oStage.classList.toggle("nocam", S.act === 0); },
    dot: () => { $("#h-book").classList.toggle("dot", !!(S.fresh && S.fresh.length)); },
    goal: (b) => { const g = $("#goal"); rich(g, S.goal); g.classList.toggle("on", !!S.goal); if (b) { g.classList.remove("ping"); void g.offsetWidth; g.classList.add("ping"); } },
    mood: (k, v) => { const text = v > 0 ? `${CAST[k].name} lo recordará.` : `A ${CAST[k].name} no le ha gustado.`; if (!aNotes.some((q) => q.text === text)) { aNotes.push({ text, cls: "feel " + (v > 0 ? "up" : "down"), ms: 1900 }); notes(); } }, all: () => { oHud.camera(); oHud.bulbs(); oHud.time(); oHud.place(); oHud.goal(); oHud.dot(); },
  };

  // ---------- Notebook ----------
  const Notebook = (() => {
    const oBook = $("#book"), oBody = $("#bookbody"); let sTab = "pruebas", aSel = [], fnShow = null, sFor = null, sProof = null, nAsks = 0, nOpened = 0, sDrawn = ""; const o = { open: false };
    const pairOf = (a, b) => Object.keys(DEDUCTIONS).filter((k) => DEDUCTIONS[k][2].some((p) => (p[0] === a && p[1] === b) || (p[0] === b && p[1] === a)));
    const draw = () => {
      // Keep every list where the reader left it
      const aTop = sDrawn === sTab ? [...oBody.children].map((q) => q.scrollTop) : []; sDrawn = sTab;
      oBody.innerHTML = ""; $("#booktabs").classList.toggle("only", bTalking || oTitle.classList.contains("on")); document.querySelectorAll("#booktabs button").forEach((b) => b.classList.toggle("sel", b.dataset.tab === sTab)); const bPick = !!fnShow || !!sProof; $("#booktabs").hidden = bPick; oBook.classList.toggle("show", bPick);
      if (sTab === "deds") {
        // Only for reading: what Vera has worked out so far
        const g = el("div", "thoughts"); if (!S.deds.length) g.append(el("p", "empty", "Todavía nada. Aquí se apunta lo que descubro cuando dos pruebas encajan o cuando respondo a una pregunta."));
        S.deds.forEach((k) => { const b = el("div", "thought"); b.append(el("h4", "", DEDUCTIONS[k][0]), el("p", "", DEDUCTIONS[k][1])); g.append(b); }); oBody.append(g);
      }
      if (sTab === "pruebas") {
        const a = S.clues.map((k) => ({ k, n: CLUES[k][0], d: clueText(k), img: clueImg(k) })), oGrid = el("div", "grid"), oSide = el("div", "side");
        if (!a.length) oGrid.append(el("p", "empty", "Todavía no hay nada que enseñar. Mira, pregunta y espera a que alguien se calle demasiado rato."));
        const toggle = (k) => { Sound.fx("page"); if (bPick) aSel = [k]; else aSel = aSel.includes(k) ? aSel.filter((q) => q !== k) : [...aSel.slice(-1), k]; draw(); };
        a.forEach((c) => { const b = el("button", "card" + (aSel.includes(c.k) ? " sel" : "")), i = el("span", "print" + (c.k === "cena" ? " strips" : "")); i.style.backgroundImage = c.img.map((q) => `url("${q}")`).join(","); b.append(i, el("span", "cap", c.n)); b.onclick = () => toggle(c.k); oGrid.append(b); });
        if (bPick) {
          const c = a.find((q) => q.k === aSel[0]), fnEnd = sProof ? proven : done; oSide.append(el("h3", "", sProof ? "¿Qué lo demuestra?" : `¿Qué le enseñas a ${CAST[sFor].name}?`)); if (sProof) { const z = ask(sProof); oSide.append(el("p", "dim", z.sText), el("h4", "", (z.opts.find((q) => q[0] === S.ans[z.id].a) || ["", ""])[1] + ".")); }
          if (c) { oSide.append(el("h4", "", c.n), el("p", "", c.d)); const b = el("button", "go", sProof ? "Esta" : "Enseñar"); b.onclick = () => fnEnd(c.k); oSide.append(b); } else oSide.append(el("p", "dim", "Elige una prueba.")); const n = el("button", "alt", sProof ? "Volver" : "Mejor no"); n.onclick = () => fnEnd(null); oSide.append(n);
        } else {
          oSide.append(el("h3", "", "Poner juntas")); aSel.map((k) => a.find((q) => q.k === k)).filter(Boolean).forEach((c) => oSide.append(el("h4", "", c.n), el("p", "", c.d))); if (!aSel.length) oSide.append(el("p", "dim", "Elige una para leerla. Elige dos para ponerlas juntas: si encajan, sabrás algo que nadie te ha dicho. Si no, habrás perdido dos minutos."));
          if (aSel.length === 1) oSide.append(el("p", "dim", "Elige otra para compararlas."));
          if (aSel.length === 2) { const b = el("button", "go", "Poner juntas"); b.onclick = () => join(...aSel); oSide.append(b); }
          const m = el("p"); m.id = "bookmsg"; oSide.append(m);
        }
        oBody.append(oGrid, oSide);
      }
      if (sTab === "sabe") {
        // Her questions. An answer needs a clue that proves it, and a failed one stays shut until something new turns up
        const g = el("div", "asks"), aFresh = S.fresh || []; S.fresh = []; oHud.dot(); const aBlocks = questions().filter((q) => q.list.length);
        if (!aBlocks.length) g.append(el("p", "empty", "Todavía no tengo ninguna pregunta. Aún no son las doce."));
        aBlocks.forEach((q) => {
          const c = el("section", "block"), aOpen = q.list.filter((z) => !z.bDone); c.append(el("h3", "", q.name));
          aOpen.forEach((z) => {
            const d = el("div", "ask" + (aFresh.includes(z.id) ? " fresh" : "")), n = (S.ans[z.id] ||= {}); d.append(el("h4", "", z.sText));
            if (z.oral) { d.append(el("p", "dim", "Esto no está escrito en ningún papel. Me lo tiene que decir quien lo hizo.")); return c.append(d); }
            const l = el("div", "opts2"); z.opts.forEach(([k, t]) => { const b = el("button", n.a === k ? "on" : "", t); b.onclick = () => { n.a = n.a === k ? null : k; if (!n.a) n.p = null; delete sMsg[z.id]; Sound.fx("page"); save(); draw(); }; l.append(b); }); d.append(l);
            if (z.bMore) d.append(el("p", "dim more", "Puede haber otras respuestas. Todavía no he visto lo suficiente."));
            if (n.a) {
              const f = el("div", "prove"), b = el("button", "pick" + (n.p ? " set" : "")); if (n.p && S.clues.includes(n.p)) { const i = el("span", "print" + (n.p === "cena" ? " strips" : "")); i.style.backgroundImage = clueImg(n.p).map((u) => `url("${u}")`).join(","); b.append(i, el("span", "", CLUES[n.p][0])); } else { n.p = null; b.append(el("span", "", "¿Qué lo demuestra? Elegir una prueba")); }
              b.onclick = () => { nAsks = oBody.firstChild.scrollTop; sProof = z.id; aSel = n.p ? [n.p] : []; sTab = "pruebas"; Sound.fx("page"); draw(); }; f.append(b);
              if (stuck(z)) f.append(el("p", "msg", (sMsg[z.id] ? sMsg[z.id] + " " : "") + "Le he dado demasiadas vueltas: necesito ver algo nuevo.")); else { if (n.p) { const k = el("button", "go", "Darlo por bueno"); k.onclick = () => check(z.id); f.append(k); } if (sMsg[z.id]) f.append(el("p", "msg", sMsg[z.id])); } d.append(f);
            }
            c.append(d);
          });
          q.list.filter((z) => z.bDone).forEach((z) => { const d = el("div", "ask ok"), n = S.ans[z.id] || {}, t = QUESTIONS.flatMap((u) => u[1]).find((u) => u.id === z.id).opts.find((u) => u[0] === z.ok)[1]; d.append(el("h4", "", z.sText), el("strong", "", t + "."), el("p", "dim", z.sTold || (n.p ? `Lo demuestra: ${CLUES[n.p][0].toLowerCase()}.` : ""))); c.append(d); });
          g.append(c);
        }); oBody.append(g); if (nAsks) { g.scrollTop = nAsks; nAsks = 0; }
      }
      if (sTab === "gente") {
        const g = el("div", "people"); aGuests.forEach((k) => {
          const bMet = S.f["met_" + k], bDead = S.dead.includes(k), c = el("div", "person" + (bDead ? " dead" : "") + (bMet ? "" : " unmet")), p = el("span", "print"); p.innerHTML = `<svg viewBox="120 40 600 580"><image href="assets/face/${k}_n.webp" width="860" height="960"/></svg>`; const t = S.trust[k], d = el("div");
          d.append(el("h4", "", CAST[k].name)); if (!bMet) d.append(el("p", "", `Aún no he hablado con ${k === "reme" || k === "irene" || k === "candela" ? "ella" : "él"}.`)); else { d.append(el("p", "role", WHO[k][0])); const u = el("ul"); STORY.who[k][1].filter((q) => q[0]()).forEach((q) => u.append(el("li", "", q[1]))); if (u.children.length) d.append(u); d.append(el("p", "tr", bDead ? "Ha muerto esta noche." : `${t >= 3 ? "Confía en mí." : t >= 1 ? "Me escucha." : t <= -2 ? "Me evita." : t < 0 ? "Desconfía de mí." : "Aún no sabe qué pensar de mí."} ${S.f.preso === k ? "Entre rejas." : ""}`)); }
          c.append(p, d); g.append(c); }); oBody.append(g);
      }
      if (sTab === "plano") { const g = el("div", "plan"); g.innerHTML = planSvg(); if (S.items.length) g.append(el("p", "items", "En los bolsillos: " + S.items.map((q) => q.replace(/\.$/, "")).join(" · "))); oBody.append(g); }
      if (sTab === "ajustes") { const g = el("div", "opts"); [["Música", "music"], ["Efectos", "sfx"]].forEach(([n, k]) => { const l = el("label", "", n), i = Object.assign(document.createElement("input"), { type: "range", min: 0, max: 1, step: 0.05, value: oMeta[k], id: "opt-" + k }); i.oninput = () => { oMeta[k] = +i.value; if (oMeta.mute) { oMeta.mute = false; $("#opt-mute").checked = false; } levels(); saveMeta(); }; i.onchange = () => Sound.fx("page"); l.append(i); g.append(l); }); const mt = el("label", "chk", "Silencio (M)"), mi = Object.assign(document.createElement("input"), { type: "checkbox", checked: oMeta.mute, id: "opt-mute" }); mi.onchange = () => { oMeta.mute = mi.checked; levels(); saveMeta(); }; mt.prepend(mi); g.append(mt); const s = el("label", "", "Velocidad del texto"), si = Object.assign(document.createElement("input"), { type: "range", min: 0.6, max: 3, step: 0.2, value: oMeta.speed, id: "opt-speed" }); si.oninput = () => { oMeta.speed = +si.value; saveMeta(); }; s.append(si); const c = el("label", "chk", "Reducir destellos, temblores y tiempo límite"), ci = Object.assign(document.createElement("input"), { type: "checkbox", checked: oMeta.calm, id: "opt-calm" }); ci.onchange = () => { oMeta.calm = ci.checked; saveMeta(); }; c.prepend(ci); const q = el("button", "alt", "Guardar y salir al título"); q.onclick = () => { save(); oTitle.classList.add("on"); o.close(); title(); }; g.append(s, c, el("p", "dim", "WASD o flechas: moverse · Mayús: correr · E: hablar, examinar y cruzar puertas · F: flash · Q: cuaderno · P: plano · M: silencio · Mantén X para pasar deprisa el texto · 1-9: elegir")); if (!oTitle.classList.contains("on")) g.append(bTalking ? el("p", "dim", "Para salir al título, termina antes esta conversación.") : q); oBody.append(g); }
      [...oBody.children].forEach((q, i) => { if (aTop[i]) q.scrollTop = aTop[i]; });
    };
    const sMsg = {}, ask = (id) => questions().flatMap((q) => q.list).find((q) => q.id === id);
    const progress = (z) => S.clues.length + S.deds.length + z.opts.length, stuck = (z) => { const q = (S.tried ||= {})[z.id]; return !!q && q.n === progress(z) && S.t < q.t + 20; };
    // Two clues side by side. A pair can be right and still mean nothing to her yet
    const join = (a, b) => {
      const p = pairOf(a, b), q = p.filter((k) => !S.deds.includes(k)), z = q.filter((k) => !STORY.dedreq[k] || STORY.dedreq[k]()); if (z.length) { z.forEach(giveDed); noticeFacts(); aSel = []; sTab = "deds"; sDrawn = ""; flash(0.5); save(); return draw(); }
      Sound.fx("wrong"); if (!p.length) spend(2); $("#bookmsg").textContent = q.length ? "Encajan, pero me falta algo en medio." : p.length ? "Eso ya lo había pensado." : ["No encajan.", "Dos cosas verdaderas que no se conocen.", "Nada. Como dos negativos superpuestos: solo gris."][Math.floor(Math.random() * 3)]; setTimeout(() => { const m = $("#bookmsg"); if (m) m.textContent = ""; }, 2600); save();
    };
    const check = (id) => {
      const z = ask(id), n = S.ans[id], q = STORY.quest[id].proof.find((u) => u[0] === n.p), bRight = n.a === z.ok && !!q; if (z.bDone || stuck(z)) return;
      if (bRight && (!q[1] || q[1]())) { S.f["q_" + id] = true; delete sMsg[id]; if (z.ded) giveDed(z.ded); if (S.f.q_donde && S.f.q_puerta) giveDed("subido"); Sound.fx("deduce"); flash(0.5); toast("Encaja", z.sText, null, "know"); noticeFacts(); }
      else if (bRight) { Sound.fx("wrong"); sMsg[id] = "Puede ser. Pero esa prueba sola no basta: le falta otra al lado."; }
      else { spend(5); Sound.fx("wrong"); (S.tried ||= {})[id] = { n: progress(z), t: S.t }; sMsg[id] = "Con eso no convenzo a nadie. O me equivoco de respuesta, o me equivoco de prueba."; }
      nAsks = oBody.firstChild ? oBody.firstChild.scrollTop : 0; save(); if (o.open) draw();
    };
    const proven = (k) => { if (k) { S.ans[sProof].p = k; delete sMsg[sProof]; } sProof = null; sTab = "sabe"; aSel = []; Sound.fx("page"); save(); draw(); };
    const done = (k) => { const f = fnShow; fnShow = null; o.close(); if (f) f(k); };
    o.show = (s) => { const bOnly = bTalking || oTitle.classList.contains("on"); if (fnShow || (bOnly && s !== "ajustes")) return; o.open = true; nOpened = performance.now(); if (s) sTab = s; else if (sTab === "ajustes") sTab = "pruebas"; aSel = []; Object.keys(sMsg).forEach((k) => { delete sMsg[k]; }); sDrawn = ""; oBook.classList.add("on"); Sound.fx("page"); draw(); }; o.close = () => { if (o.open && nTimerEnd) nTimerEnd += performance.now() - nOpened; o.open = false; sProof = null; oBook.classList.remove("on"); if (fnShow) { const f = fnShow; fnShow = null; f(null); } else if (!bTalking && !oTitle.classList.contains("on")) checkEvent(); };
    o.pick = (w) => { sFor = w; if (oBot) { const a = S.clues; return Promise.resolve(a[Math.floor(Math.random() * a.length)]); } return new Promise((r) => { fnShow = r; sTab = "pruebas"; sDrawn = ""; o.open = true; nOpened = performance.now(); aSel = []; oBook.classList.add("on"); draw(); }); };
document.querySelectorAll("#booktabs button").forEach((b) => { b.onclick = () => { sTab = b.dataset.tab; aSel = []; Sound.fx("page"); draw(); }; });
    // For the automated nights: the same rules as the page, without the clicks
    o.combine = (a, b) => { const z = pairOf(a, b).filter((k) => !STORY.dedreq[k] || STORY.dedreq[k]()); z.forEach(giveDed); if (z.length) noticeFacts(); return z.length; };
    o.solve = (id) => { const z = ask(id); if (!z) return "shut"; if (z.bDone) return "done"; if (z.oral) return "oral"; if (!z.opts.some((q) => q[0] === z.ok)) return "no answer yet"; const p = STORY.quest[id].proof.find((q) => S.clues.includes(q[0]) && (!q[1] || q[1]())); if (!p) return "no proof yet"; S.ans[id] = { a: z.ok, p: p[0] }; delete (S.tried ||= {})[id]; check(id); return S.f["q_" + id] ? "ok" : "failed"; };
    o.attempt = (id, a, p) => { S.ans[id] = { a, p }; check(id); return !!S.f["q_" + id]; }; return o;
  })();
  // A plain architect's plan. Rooms: [x, y, w, h]; doors: [x, y, vertical?]; stairs: [x, y, w, h]
  const PLAN = {
    biblioteca: [30, 40, 156, 112], cuarto_vera: [186, 40, 122, 112], cuarto_irene: [308, 40, 122, 112], consulta: [430, 40, 124, 112], despacho: [554, 40, 136, 112], pasillo: [30, 152, 660, 44],
    comedor: [222, 238, 156, 88], cocina: [378, 238, 160, 88], servicio: [538, 238, 122, 88], salon: [30, 326, 192, 100], hall: [222, 326, 246, 100], capilla: [468, 326, 192, 100],
    banos: [736, 238, 214, 112], bodega: [950, 258, 150, 92], jardin: [222, 446, 330, 94], embarcadero: [30, 446, 166, 94], presa: [578, 446, 180, 94],
  };
  const DOORS = [[154, 152], [274, 152], [346, 152], [516, 152], [592, 152], [300, 326], [222, 376, 1], [468, 376, 1], [345, 426], [378, 284, 1], [538, 284, 1], [950, 304, 1]], STAIRS = [[34, 156, 46, 36], [226, 330, 40, 44], [488, 288, 46, 34], [740, 306, 40, 40]];
  const NAMES = { cuarto_vera: "Mi cuarto", cuarto_irene: "Irene", consulta: "Consulta", banos: "Baños", servicio: "Servicio", jardin: "Jardín", embarcadero: "Embarcadero", presa: "Presa" };
  const faceIcon = (k, x, y, n, cls) => `<g class="ic ${cls || ""}"><svg x="${x}" y="${y}" width="${n}" height="${n}" viewBox="150 40 540 540"><image href="assets/face/${k}_n.webp" width="860" height="960"/></svg><rect x="${x}" y="${y}" width="${n}" height="${n}"/></g>`;
  const planSvg = () => {
    const w = {}; aGuests.forEach((k) => { const q = where(k); if (q && PLAN[q[0]]) (w[q[0]] ||= []).push(k); }); const oWet = FLOOD[S.act] || {}, bLift = S.f.lift || S.clues.includes("montacargas");
    const room = ([k, [x, y, a, b]]) => { const bOut = ROOMS[k].out, bMe = k === S.room, aIn = [...(bMe ? ["vera"] : []), ...(w[k] || [])], n = Math.min(k === "cocina" ? 42 : 46, (a - ({ cocina: 64, hall: 62 }[k] || 14)) / Math.max(1, aIn.length) - 4); return `<g class="room ${bOut ? "out" : ""} ${bMe ? "me" : ""} ${oWet[k] ? "wet" : ""}"><rect x="${x}" y="${y}" width="${a}" height="${b}"/><text x="${x + ({ pasillo: 60, hall: 52 }[k] || 9)}" y="${y + ({ pasillo: 28 }[k] || 21)}">${NAMES[k] || ROOMS[k].name}</text>${k === "pasillo" ? aIn.map((q, i) => faceIcon(q, x + 320 + i * 40, y + 5, 34, q === "vera" ? "you" : "")).join("") : aIn.map((q, i) => faceIcon(q, x + ({ hall: 52 }[k] || 10) + i * (n + 6), y + b - n - 9, n, q === "vera" ? "you" : S.dead.includes(q) ? "dead" : S.f["met_" + q] ? "" : "unmet")).join("")}</g>`; };
    const stair = ([x, y, a, b]) => `<g class="stair"><rect x="${x}" y="${y}" width="${a}" height="${b}"/>${Array.from({ length: 5 }, (_, i) => `<path d="M${x + (a / 6) * (i + 1)} ${y}v${b}"/>`).join("")}</g>`;
    const shaft = (x, y) => `<g class="shaft"><rect x="${x}" y="${y}" width="15" height="15"/><path d="M${x} ${y}l15 15m0-15l-15 15"/></g>`;
    const wave = (x, y, a) => `<path class="wave" d="M${x} ${y}${"q6 -5 12 0t12 0".repeat(Math.floor(a / 24))}"/>`;
    return `<svg viewBox="16 8 1096 542"><defs><pattern id="hatch" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><path d="M0 0v7" stroke="#0d0b0e" stroke-width="1.6"/></pattern></defs>
      <text x="30" y="31" class="fl">Primer piso</text><text x="30" y="316" class="fl">Planta baja</text><text x="736" y="228" class="fl">Sótano</text><text x="806" y="228" class="nt">por la escalera de la cocina</text>
      ${[474, 488, 502, 516, 530].map((y) => wave(100, y, 96)).join("")}${Object.entries(PLAN).map(room).join("")}
      <path class="path" d="M345 426V446M196 494H222M552 494H578"/>${DOORS.map(([x, y, v]) => (v ? `<path class="door" d="M${x} ${y - 14}v28"/><path class="leaf" d="M${x} ${y - 14}h22a26 26 0 0 1 -22 28"/>` : `<path class="door" d="M${x - 14} ${y}h28"/><path class="leaf" d="M${x - 14} ${y}v-22a26 26 0 0 1 28 22"/>`)).join("")}${STAIRS.map(stair).join("")}
      ${shaft(517, 243)}${shaft(929, 243)}${bLift ? shaft(165, 45) : ""}
      <g class="key"><text x="736" y="58" class="fl">Leyenda</text>${faceIcon("vera", 736, 70, 30, "you")}<text x="778" y="91">Estoy aquí</text>${S.act === 0 ? `<g class="ic unmet"><rect x="736" y="108" width="30" height="30"/></g><text x="778" y="129">Aún no he hablado con esta persona</text>` : `<g class="room wet"><rect x="736" y="108" width="30" height="30"/></g><text x="778" y="129">Inundado</text>`}${shaft(743, 153)}<text x="778" y="166">Montacargas de la ropa</text></g></svg>`;
  };

  // ---------- Title, endings ----------
  const oTitle = $("#title"), oPanel = $("#panel");
  const reset = () => { bTalking = false; oHub = null; fnAdvance = null; fnPick = null; nTimerEnd = 0; oScene = null; oFace.sWho = null; oBalloon.className = ""; oMenu.classList.remove("on"); oInset.classList.remove("on", "talk"); oPanel.classList.remove("on"); oStage.classList.remove("talking", "cg"); $("#toasts").innerHTML = ""; };
  const title = async () => {
    reset(); oTitle.classList.add("on"); oStage.classList.add("intitle"); oScene = { kind: "cg", id: "negro", zoom: 1, t: nTime }; nFade = 0; S.room = "hall"; const o = store.get(SAVE); $("#b-cont").hidden = !(o && o.seen && o.seen.inicio); const n = oMeta.endings.length; $("#album").textContent = n ? `Finales vistos: ${n} de ${Object.keys(ENDINGS).length}` : ""; $("#b-album").hidden = !n; await setScene("cg", "portada"); Sound.music("title"); Sound.ambience("rain");
  };
  // Nights saved by an earlier version: keep the progress, drop what was learnt too soon
  const migrate = () => {
    const f = S.f, n = (k) => S.seen[k], old = { lo_como: ["causa", "puerta", "donde", "hora", "quieto"], lo_49: ["nueve", "candado", "llave", "llamada", "butaca"], lo_quien: ["mano", "cabeza", "blanca"] }; S.v = 4; S.ans = {}; S.tried = {}; S.know = {}; S.fresh = [];
    Object.entries(old).forEach(([k, l]) => { if (f[k]) l.forEach((q) => { f["q_" + q] = true; }); delete f[k]; }); if (!n("o.mateo3.si") && !n("lerma.cafe") && !n("jun.bodega")) S.clues = S.clues.filter((k) => k !== "recuerdo");
    if (f.carta_quemada && !S.clues.includes("brasa")) S.clues.push("brasa"); [["lift_usado", ["o.lift.baja", "o.lift.abajo", "o.lift.sube"]], ["vio_banera", ["o.banera"]], ["reme_dice", ["reme.donde"]], ["candela_dice", ["candela"]], ["eladio_brasa", ["eladio.carta"]]].forEach(([k, l]) => { if (l.some(n)) f[k] = true; });
  };
  const start = async (oState) => {
    oTitle.classList.remove("on"); oPanel.classList.remove("on"); await dark(); S = oState ? Object.assign(freshState(), JSON.parse(JSON.stringify(oState))) : freshState(); delete S.ending; delete S.f._handsAt; if (oState && !oState.v) migrate(); oStage.classList.remove("intitle"); reset(); aNotes.length = 0; oScene = { kind: "cg", id: "negro", zoom: 1, t: nTime }; oStage.classList.add("cg");
    if (!oState) { S.f._bg = "hall"; await enterRoom("hall", 0, 1.2, true); oHud.all(); return talk("inicio"); }
    await enterRoom(S.room, S.x, S.y, true); oScene = null; oStage.classList.remove("cg"); oHud.all(); nFadeTo = 1; roomSound(); checkEvent();
  };
  const finish = async (k) => {
    if (!oMeta.endings.includes(k)) { oMeta.endings.push(k); saveMeta(); } store.set(SAVE, null); oStage.classList.remove("talking"); const cps = S.cps; oPanel.innerHTML = ""; const d = el("div", "end"); d.append(el("small", "", `Final ${Object.keys(ENDINGS).indexOf(k) + 1} de ${Object.keys(ENDINGS).length}`), el("h2", "", ENDINGS[k][0]), el("p", "lead", ENDINGS[k][1]));
    const c = el("div", "cols"), a = el("div"), b = el("div"); a.append(el("h3", "", "Lo que hiciste")); const u = el("ul"); STORY.epilogue.filter((q) => q[0]()).forEach((q) => u.append(el("li", "", q[1]))); a.append(u); b.append(el("h3", "", "Lo que no llegaste a ver")); const v = el("ul"); STORY.missed.filter((q) => q[0]()).slice(0, 5).forEach((q) => v.append(el("li", "", q[1]))); b.append(v); c.append(a, b); d.append(c);
    // The whole truth, step by step: what was found out, and what was not
    const mKnown = Object.fromEntries(facts().map((q) => [q[0], q[3] && q[5]])), oTruth = el("div", "truth"), nKnown = TRUTH.flatMap((q) => q[1]).filter((q) => q[0].every((z) => mKnown[z])).length, nAll = TRUTH.flatMap((q) => q[1]).length; oTruth.append(el("h3", "", "La verdad, paso a paso"), el("p", "", nKnown === nAll ? "Lo has averiguado todo." : `Has averiguado ${nKnown} de ${nAll} cosas.`));
    const drawTruth = (bAll) => { oTruth.querySelectorAll(".cols").forEach((q) => q.remove()); const z = el("div", "cols"); TRUTH.forEach(([t, l]) => { const q = el("div"), u = el("ol"); q.append(el("h4", "", t)); l.forEach(([ids, sText, sAsk]) => { const bOn = ids.every((i) => mKnown[i]); u.append(el("li", bOn ? "" : bAll ? "told" : "miss", bOn || bAll ? sText : sAsk)); }); q.append(u); z.append(q); }); oTruth.append(z); }; drawTruth(false);
    if (nKnown < nAll) { const q = el("button", "alt", "Contármelo todo (destripa el juego)"); q.onclick = () => { drawTruth(true); q.remove(); }; oTruth.append(q); } d.append(oTruth);
    const n = el("div", "btns"); [[3, "Volver a las 03:30"], [2, "Volver a la 01:45"], [1, "Volver a la medianoche"]].forEach(([i, s]) => { if (cps[i]) { const q = el("button", "alt", s); q.onclick = () => start({ ...cps[i], cps: Object.fromEntries(Object.entries(cps).filter(([z]) => +z <= i)) }); n.append(q); } }); const t = el("button", "go", "Título"); t.onclick = title; n.append(t); d.append(n); oPanel.append(d); oPanel.classList.add("on"); if (fnEnd) fnEnd(k);
  };
  let fnEnd = null;
  const album = () => { oPanel.innerHTML = ""; const d = el("div", "end"); d.append(el("h2", "", "Álbum de finales")); const g = el("div", "alb"); Object.entries(ENDINGS).forEach(([k, e]) => { const b = oMeta.endings.includes(k), c = el("div", b ? "" : "no"); c.append(el("h4", "", b ? e[0] : "Sin revelar"), el("p", "", b ? e[1] : "—")); g.append(c); }); d.append(g); const t = el("button", "go", "Cerrar"); t.onclick = () => oPanel.classList.remove("on"); const n = el("div", "btns"); n.append(t); d.append(n); oPanel.append(d); oPanel.classList.add("on"); };

  // ---------- Input ----------
  const keyDown = (e) => {
    if (e.target.tagName === "INPUT" && e.code !== "Escape") return; Sound.init(); const c = e.code; if (["ArrowUp", "ArrowDown", "ArrowLeft", "ArrowRight", "Space", "Tab"].includes(c)) e.preventDefault(); if (e.repeat && c !== "KeyX") return; mKeys[c] = true;
    if (c === "KeyM") { oMeta.mute = !oMeta.mute; levels(); saveMeta(); toast("", oMeta.mute ? "Sonido apagado" : "Sonido encendido"); if ($("#opt-mute")) $("#opt-mute").checked = oMeta.mute; return; }
    if (Notebook.open) { if (["Escape", "KeyQ", "Tab"].includes(c)) Notebook.close(); return; } if (oPanel.classList.contains("on") || oTitle.classList.contains("on")) { if (c === "Escape" && oTitle.classList.contains("on")) { if (oPanel.classList.contains("on")) oPanel.classList.remove("on"); else Notebook.show("ajustes"); } return; }
    if (c === "KeyX") bFast = true;
    if (bTalking && c === "Escape") return Notebook.show("ajustes");
    if (bTalking) { if (fnPick) { if (c === "ArrowDown" || c === "KeyS") focusOption(iFocus + 1); if (c === "ArrowUp" || c === "KeyW") focusOption(iFocus - 1); if (["Enter", "Space", "KeyE"].includes(c)) pick(iFocus); const i = +e.key; if (i >= 1 && i <= aOptions.length) pick(i - 1); } else if (["Enter", "Space", "KeyE"].includes(c)) advance(); return; }
    if (["Enter", "Space", "KeyE"].includes(c)) interact(); if (c === "KeyF") shoot(); if (c === "KeyP") Notebook.show("plano"); if (["KeyQ", "Tab"].includes(c)) Notebook.show(); if (c === "Escape") Notebook.show("ajustes");
  };
  const fit = () => { const r = document.documentElement, w = r.clientWidth, h = r.clientHeight, k = Math.min(w / 1280, h / 720); oStage.style.transform = `translate(${(w - 1280 * k) / 2}px,${(h - 720 * k) / 2}px) scale(${k})`; oStage.classList.toggle("tiny", k < 0.72); const d = Math.min(1.5, Math.max(0.75, k * (window.devicePixelRatio || 1))); View.resize(Math.round(1280 * d), Math.round(720 * d)); oFxCanvas.width = Math.round(1280 * d); oFxCanvas.height = Math.round(720 * d); };
  const boot = async () => {
    if (!View.init($("#gl"))) { $("#load").textContent = "Este navegador no tiene WebGL activado, y el juego lo necesita para dibujar."; $("#load").classList.add("on"); return; }
    fit(); addEventListener("resize", fit); addEventListener("keydown", keyDown); addEventListener("keyup", (e) => { mKeys[e.code] = false; if (e.code === "KeyX") bFast = false; }); addEventListener("blur", () => { Object.keys(mKeys).forEach((k) => { mKeys[k] = false; }); bFast = false; });
    oStage.addEventListener("pointermove", (e) => { const r = oStage.getBoundingClientRect(); aLookTo = [((e.clientX - r.left) / r.width - 0.5) * 2, ((e.clientY - r.top) / r.height - 0.5) * 2]; if (oStick && e.pointerId === oStick.id) { const k = r.width / 1280, dx = (e.clientX - oStick.x) / (60 * k), dy = (e.clientY - oStick.y) / (60 * k), l = Math.max(1, Math.hypot(dx, dy)); oStick.dx = dx / l; oStick.dy = dy / l; $("#stick i").style.transform = `translate(${oStick.dx * 34}px,${oStick.dy * 34}px)`; } });
    oStage.addEventListener("pointerdown", (e) => { Sound.init(); if (e.target.closest("button,#book,#panel,#title,input")) return; if (bTalking) { if (!fnPick) advance(); return; } if (e.pointerType !== "mouse") { oStage.classList.add("touch"); oStick = { id: e.pointerId, x: e.clientX, y: e.clientY, dx: 0, dy: 0 }; } });
    ["pointerup", "pointercancel"].forEach((k) => addEventListener(k, (e) => { if (oStick && e.pointerId === oStick.id) { oStick = null; $("#stick i").style.transform = ""; } }));
    const on = (s, f) => { $(s).onclick = (e) => { e.stopPropagation(); Sound.init(); f(); }; }; on("#b-new", () => start()); on("#b-cont", () => start(store.get(SAVE))); on("#b-album", album); on("#t-act", interact); on("#t-flash", shoot); on("#h-book", () => Notebook.show("pruebas")); on("#bulbs", shoot); on("#h-map", () => Notebook.show("plano")); ["#h-opt", "#b-opt"].forEach((q) => on(q, () => Notebook.show("ajustes"))); on("#bookclose", () => Notebook.close());
    ["#h-full", "#b-full"].forEach((s) => on(s, () => { const d = document; if (d.fullscreenElement) d.exitFullscreen(); else if (d.documentElement.requestFullscreen) d.documentElement.requestFullscreen().catch(() => {}); }));
    levels(); await document.fonts.ready; requestAnimationFrame(frame); await title(); $("#load").classList.remove("on");
    // First touch or key starts the score, as browsers require
    ["pointerdown", "keydown"].forEach((k) => addEventListener(k, () => { Sound.init(); if (oTitle.classList.contains("on")) { Sound.music("title"); Sound.ambience("rain"); } }, { once: true }));
  };
  boot();
  // Test hooks used by the automated playthroughs in build/
  return { get S() { return S; }, set S(o) { S = o; }, N, API, STORY, talk, start, Notebook, enterRoom, shoot, interact, giveClue, giveDed, checkEvent, blocked, bot: (f, e) => { oBot = f; fnEnd = e; bFast = bBot = !!f; }, get busy() { return bTalking; }, get target() { return oTarget; }, tick, set fast(b) { bFast = b; }, get npcs() { return aNpcs; }, get scene() { return oScene; }, setScene, showFace, flash, freeSpot, ROOMS, clearScene: () => { oScene = null; oStage.classList.remove('talking', 'cg'); nFadeTo = 1; oHud.all(); }, get exits() { return ROOMS[S.room].exits; }, spotOn, questions, onSay: (f) => { fnSay = f; }, get hum() { return nHum; } };
})();
