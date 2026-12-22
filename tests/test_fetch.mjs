// Checks that the site retries temporary data failures and not permanent ones. Run: node tests/test_fetch.mjs
import { getJSON } from "../site/js/fetch.js";
const wait = [1, 1, 1], ok = { ok: true, status: 200, json: async () => ({ a: 1 }) }, bad = (status) => ({ ok: false, status });
const cut = { ok: true, status: 200, json: async () => { throw new SyntaxError("cut off"); } };
let fails = 0;
async function check(name, replies, wantOk, wantCalls) {
  let calls = 0;
  globalThis.fetch = async () => { const r = replies[Math.min(calls++, replies.length - 1)]; if (r === "drop") throw new TypeError("network"); return r; };
  const got = await getJSON("x.json", { wait }).then((v) => v.a === 1, () => false);
  if (got !== wantOk || calls !== wantCalls) { fails++; console.log("FAIL", name, { got, calls }); }
}
await check("works first time", [ok], true, 1);
await check("503 then fine", [bad(503), ok], true, 2);
await check("429 then fine", [bad(429), ok], true, 2);
await check("dropped connection then fine", ["drop", "drop", ok], true, 3);
await check("cut-off file then fine", [cut, ok], true, 2);
await check("missing file is not retried", [bad(404)], false, 1);
await check("gives up after three retries", [bad(503)], false, 4);
console.log(`${7 - fails}/7 data-loading checks pass`);
process.exit(fails ? 1 : 0);
