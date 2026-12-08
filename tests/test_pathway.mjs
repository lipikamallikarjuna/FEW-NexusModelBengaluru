// Checks the website's 2050 pathway (site/js/pathway.js) against the Python twin (site/data/pathway.json).
// Run: node tests/test_pathway.mjs
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { pathway } from "../site/js/pathway.js";

const root = path.dirname(path.dirname(fileURLToPath(import.meta.url)));
const pw = JSON.parse(fs.readFileSync(path.join(root, "site/data/pathway.json")));
const Pr = JSON.parse(fs.readFileSync(path.join(root, "site/data/params.json")));
const vals = (m) => Object.fromEntries(Object.entries(Pr[m]).map(([k, v]) => [k, v.value]));
const P = { ...Object.fromEntries(["links", "water", "waste", "air", "traffic"].map((m) => [m, vals(m)])), ...(pw.food_inputs || {}), ...(pw.nexus_inputs || {}) };
const full = Object.fromEntries(pw.strategies.map((s) => [s.id, 1])), half = Object.fromEntries(pw.strategies.map((s) => [s.id, 0.5]));
let checks = 0, fails = 0;
for (const [name, st, ref, dr, cg] of [["bau", {}, pw.bau], ["pathway", full, pw.pathway], ["half", half, pw.fixture_half],
  ["drought bau", {}, pw.drought.bau, true], ["drought pathway", full, pw.drought.pathway, true],
  ["cleaner grid bau", {}, pw.clean_grid.bau, false, true], ["cleaner grid pathway", full, pw.clean_grid.pathway, false, true]]) {
  const js = pathway(P, pw, st, undefined, dr, cg);
  ref.forEach((row, i) => Object.keys(row).forEach((k) => { checks++; const a = js[i][k], b = row[k];
    if (!(Math.abs(a - b) <= 1e-6 * Math.max(1, Math.abs(b)))) { fails++; console.log("MISMATCH", name, row.year, k, a, b); } }));
}
console.log(`${checks - fails}/${checks} pathway checks match the Python model`);
process.exit(fails ? 1 : 0);
