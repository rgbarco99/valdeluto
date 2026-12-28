// compile.mjs — Turns the story text files into src/story.js and checks every reference.
import fs from "node:fs"; import path from "node:path"; import vm from "node:vm";
const sRoot = path.resolve(import.meta.dirname, ".."), oCtx = {}; vm.createContext(oCtx);
vm.runInContext(fs.readFileSync(sRoot + "/src/data.js", "utf8") + ";this.D={CAST,ROOMS,CLUES,DEDUCTIONS,ENDINGS,WHERE,EPILOGUE,MISSED,FACTS,WHO,QUESTIONS}", oCtx);
const D = oCtx.D, aErrors = [], mNodes = {}, mUsedFlags = new Map(), mSetFlags = new Set(["act", "t", "met", "muertos", "preso", "enc_tomas", "enc_candela", "enc_irene", "enc_nadie", "enc_vera", ..."encierro julian actriz reme yo como orden sedado lerma dinero cadena super".split(" ").map((k) => "k_" + k), ...D.QUESTIONS.flatMap((b) => b[1]).map((q) => "q_" + q.id)]);
const mFaces = { vera: "n duda triste miedo sonrie enfado", reme: "n triste miedo vacio sonrie enfado", lerma: "n sonrie triste vacio enfado miedo", eladio: "n enfado duda triste miedo vacio", celso: "n sonrie triste miedo vacio duda", irene: "n sonrie duda vacio miedo triste enfado", tomas: "n triste duda enfado sonrie miedo vacio", candela: "n sonrie duda miedo triste", anselmo: "n sonrie triste miedo vacio", mateo: "n sonrie vacio" };
const aCg = "titulo camino cuerpo campana nino foto fotoentera recuerdo lerma_pozo amanecer retrato retrato3 mesa carcel orilla reja_tomas reja_candela cofia escafandra negro portada cena49 mesa10".split(" ");
const aZoom = [...fs.readFileSync(sRoot + "/art/zoom.py", "utf8").matchAll(/@zoom\([^\n]*\ndef (\w+)\(/g)].map((m) => m[1]).concat("trozo1 trozo2 trozo3 trozo4 lamina misal neg_reme neg_lerma neg_eladio neg_celso neg_irene neg_tomas neg_candela".split(" "));
const aHelpers = ["has", "knows", "vive", "here", "true", "false"];
export const condition = (s) => s.replace(/'[^']*'|trust\.(\w+)|\b[a-zA-Z_]\w*/g, (m, t) => m[0] === "'" ? m : t ? `T("${t}")` : aHelpers.includes(m) ? m : (mUsedFlags.set(m, 1), `F("${m}")`));
const fn = (s) => ({ __fn: `() => !!(${condition(s)})` });
const err = (n, m) => aErrors.push(`${n}: ${m}`);
for (const f of fs.readdirSync(sRoot + "/story").filter((q) => q.endsWith(".txt")).sort()) {
  let sNode = null, aStack = [], nTimer = 0;
  const top = () => aStack[aStack.length - 1];
  fs.readFileSync(`${sRoot}/story/${f}`, "utf8").split("\n").forEach((sRaw, i) => {
    const s = sRaw.trim(); if (!s) return; let m;
    if ((m = s.match(/^== (\S+)$/))) { sNode = m[1]; if (mNodes[sNode]) err(sNode, "duplicate"); mNodes[sNode] = []; aStack = [mNodes[sNode]]; nTimer = 0; return; }
    if (!sNode) return err(f, "text outside a node, line " + (i + 1));
    const a = top();
    if ((m = s.match(/^if (.+)$/))) { const o = ["if", fn(m[1]), [], []]; a.push(o); aStack.push(o[2]); o.up = 1; aStack.meta = (aStack.meta || []).concat([o]); return; }
    if (s === "else") { aStack.pop(); aStack.push(aStack.meta.at(-1)[3]); return; }
    if (s === "endif") { aStack.pop(); aStack.meta = aStack.meta.slice(0, -1); return; }
    if ((m = s.match(/^([?+])(…?)\s*(?:\{(.+?)\}\s+)?(.+?) -> (\S+)$/))) {
      let o = a.at(-1); if (!o || o[0] !== "menu") { o = ["menu", nTimer, []]; nTimer = 0; a.push(o); }
      o[2].push([m[4], m[5], m[3] ? fn(m[3]) : 0, m[1] === "+" ? 1 : 0, m[2] ? 1 : 0]); return;
    }
    if ((m = s.match(/^-> (\S+)$/))) return void a.push(["go", m[1]]);
    if ((m = s.match(/^@(\w+)\s*(.*)$/))) {
      const [, c, r] = m, q = r.split(/\s+/);
      if (c === "timer") { nTimer = +r; return; }
      if (c === "set" || c === "inc") mSetFlags.add(q[0]); if (c === "met") mSetFlags.add("met_" + q[0]);
      if (c === "zoom" && !aZoom.includes(r)) err(sNode, "unknown close-up " + r);
      if ((c === "clue" || c === "unclue") && !D.CLUES[r]) err(sNode, "unknown clue " + r);
      if (c === "clue_ded" && !D.DEDUCTIONS[r]) err(sNode, "unknown deduction " + r);
      if (c === "cg" && !aCg.includes(r)) err(sNode, "unknown plate " + r);
      if ((c === "bg" && !D.ROOMS[r]) || (c === "goto" && !D.ROOMS[q[0]]) || (c === "move" && !D.ROOMS[q[1]])) err(sNode, `unknown room ${r}`);
      if (c === "end" && !D.ENDINGS[r]) err(sNode, "unknown ending " + r);
      return void a.push(["cmd", c, ...(c === "goal" || c === "item" || c === "fx" ? [r] : q.filter(Boolean))]);
    }
    if (s.startsWith(">> ")) return void a.push(["doc", s.slice(3)]);
    if (s.startsWith("> ")) return void a.push(["cap", s.slice(2)]);
    if ((m = s.match(/^(\w+)(?:\.(\w+))?([!~*])?(?::\s)(.*)$/)) && D.CAST[m[1]]) {
      const e = m[2] || "n"; if (!mFaces[m[1]].split(" ").includes(e)) err(sNode, `face ${m[1]}.${e}`);
      return void a.push(["say", m[1], e, m[3] || "", m[4]]);
    }
    err(sNode, "cannot read: " + s);
  });
}
const walk = (n, a) => a.forEach((o) => { if (o[0] === "if") { walk(n, o[2]); walk(n, o[3]); } if (o[0] === "go" && o[1] !== "fin" && !mNodes[o[1]]) err(n, "missing target " + o[1]); if (o[0] === "menu") o[2].forEach((q) => q[1] !== "fin" && !mNodes[q[1]] && err(n, "missing target " + q[1])); });
Object.entries(mNodes).forEach(([n, a]) => walk(n, a));
const aFacts = D.FACTS.map(([id, sec, q, v, a, h]) => [id, sec, q, fn(v), a.map(([w, t]) => [fn(w), t]), h]), mWho = Object.fromEntries(Object.entries(D.WHO).map(([k, [n, l]]) => [k, [n, l.map(([w, t]) => [fn(w), t])]]));
const aClueNotes = Object.fromEntries(Object.entries(D.CLUES).filter(([, q]) => q.length > 2).map(([k, q]) => [k, q.slice(2).map(([w, t]) => [fn(w), t])]));
const when = (s) => (s ? fn(s) : 0), mReq = Object.fromEntries(Object.entries(D.DEDUCTIONS).filter(([, q]) => q[3]).map(([k, q]) => [k, fn(q[3])]));
const mQuest = Object.fromEntries(D.QUESTIONS.flatMap((b) => b[1]).map((q) => {
  if (!q.opts.some((o) => o[0] === q.ok)) err("question " + q.id, "the right answer is not among the options"); if (q.ded && !D.DEDUCTIONS[q.ded]) err("question " + q.id, "unknown deduction " + q.ded); q.proof.forEach(([k]) => { if (!D.CLUES[k]) err("question " + q.id, "unknown clue " + k); });
  return [q.id, { when: fn(q.when), auto: fn(q.auto || "false"), opts: q.opts.map((o) => when(o[2])), proof: q.proof.map(([k, c]) => [k, when(c)]), told: q.told.map(([c, t]) => [fn(c), t]) }];
}));
for (const [k, q] of Object.entries(D.DEDUCTIONS)) q[2].forEach((p) => p.forEach((c) => { if (!D.CLUES[c]) err("deduction " + k, "unknown clue " + c); }));
const aEpi = D.EPILOGUE.map(([q, t]) => [fn(q), t]), aMiss = D.MISSED.map(([q, t]) => [fn(q), t]);
// Rooms: compile their conditions as well
const mRoomConds = {};
for (const [k, r] of Object.entries(D.ROOMS)) {
  r.spots.forEach((s, i) => { if (s[4]) mRoomConds[`${k}.s${i}`] = fn(s[4]); if (s[0][0] !== "$" && !mNodes[s[0]]) err(k, "missing spot " + s[0]); });
  r.exits.forEach((e, i) => { if (e[6]) mRoomConds[`${k}.e${i}`] = fn(e[6]); if (e[2][0] !== "$" && !D.ROOMS[e[2]]) err(k, "exit " + e[2]); if (e[7] && !mNodes[e[7]]) err(k, "missing " + e[7]); });
}
for (const k of mUsedFlags.keys()) if (!mSetFlags.has(k)) err("flags", "read but never set: " + k);

if (aErrors.length) { console.log(aErrors.join("\n")); process.exitCode = 1; }
const ser = (v) => v && v.__fn ? v.__fn : Array.isArray(v) ? `[${v.map(ser).join(",")}]` : typeof v === "object" && v ? `{${Object.entries(v).map(([k, q]) => JSON.stringify(k) + ":" + ser(q)).join(",\n")}}` : JSON.stringify(v);
fs.writeFileSync(sRoot + "/src/story.js", `// story.js — Generated from story/*.txt by build/compile.mjs. F reads a flag, T a trust value.\n"use strict";\nconst makeStory = ({ F, T, has, knows, vive, here }) => ({\nnodes: ${ser(mNodes)},\nconds: ${ser(mRoomConds)},\nepilogue: ${ser(aEpi)},\nmissed: ${ser(aMiss)},\nfacts: ${ser(aFacts)},\nwho: ${ser(mWho)},\nnotes: ${ser(aClueNotes)},\nquest: ${ser(mQuest)},\ndedreq: ${ser(mReq)}\n});\n`);
console.log("nodes", Object.keys(mNodes).length, "errors", aErrors.length);
