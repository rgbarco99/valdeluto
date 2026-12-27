// t_reach.mjs — Flood-fills every room to prove that exits, spots and people can be walked to.
import fs from "node:fs"; import vm from "node:vm";
const c = {}; vm.createContext(c); for (const f of ["data", "assets"]) vm.runInContext(fs.readFileSync(`src/${f}.js`, "utf8") + (f === "data" ? ";this.R=ROOMS;this.W=WHERE;" : ";this.M=MAPS;"), c);
let nBad = 0; const R = c.R, M = c.M;
for (const k of Object.keys(R)) {
  const m = M[k]; if (!m) { console.log("no map", k); continue; }
  const bl = (x, y, r = 0.2) => { if (y < 0.12 || y > m.d - 0.05 || Math.abs(x) > m.w / 2 - 0.12) return true; for (let i = 0; i < 9; i++) { const a = i * 0.785, q = i === 8 ? 0 : r, gx = Math.floor((x + Math.cos(a) * q + m.w / 2) * 10), gy = Math.floor((y + Math.sin(a) * q * 0.7) * 10); if (m.grid[gy] && m.grid[gy][gx] === "1") return true; } return false; };
  const free = (x, y) => { for (let r = 0; r < 4; r += 0.1) for (let a = 0; a < 6.28; a += 0.5) { const u = x + Math.cos(a) * r, v = y + Math.sin(a) * r; if (!bl(u, v, 0.26)) return [u, v, r]; } return [x, y, 9]; };
  const entries = Object.entries(R).flatMap(([q, o]) => o.exits.filter((e) => e[2] === k).map((e) => [e[3], e[4], q])); if (!entries.length) entries.push([0, 1.2, "start"]);
  const [sx, sy] = free(entries[0][0], entries[0][1]), S = 0.1, key = (i, j) => i + "," + j, seen = new Set(), Q = [[Math.round(sx / S), Math.round(sy / S)]]; seen.add(key(...Q[0])); const pts = [];
  while (Q.length) { const [i, j] = Q.pop(); pts.push([i * S, j * S]); for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const n = key(i + a, j + b); if (!seen.has(n) && !bl((i + a) * S, (j + b) * S)) { seen.add(n); Q.push([i + a, j + b]); } } }
  const near = (x, y) => Math.min(...pts.map((p) => Math.hypot(p[0] - x, p[1] - y)));
  const out = []; entries.forEach((e) => { const f = free(e[0], e[1]); if (near(f[0], f[1]) > 0.2) out.push(`entry from ${e[2]} cut off`); if (f[2] > 0.8) out.push(`entry from ${e[2]} displaced ${f[2].toFixed(1)}`); });
  R[k].exits.forEach((e) => { const d = Math.min(...pts.map((p) => Math.hypot(p[0] - e[0], (p[1] - e[1]) * 1.2))); if (d > 0.5) out.push(`exit ${e[2]} at ${d.toFixed(2)}`); }); R[k].spots.forEach((s) => { const d = near(s[1], s[2]); if (d > 0.95) out.push(`spot ${s[0]} at ${d.toFixed(2)}`); });
  Object.entries(c.W).forEach(([a, w]) => Object.entries(w).forEach(([n, q]) => { if (q[0] === k) { const f = free(q[1], q[2]); if (f[2] > 0.5 || near(f[0], f[1]) > 0.5) out.push(`${n} act ${a} displaced ${f[2].toFixed(1)}`); } }));
  if (out.length) { nBad++; console.log(k, "·", out.join(" · ")); }
}
console.log(nBad ? "problems in " + nBad + " rooms" : "everything reachable");
