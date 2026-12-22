// Languages: English (the source) and Kannada. The Kannada text lives in i18n/kn.json as { "English text": "Kannada text" }.
// Three ways text gets translated:
//  1. t("English") in code, for text built with numbers or with a context: t("{n} terms explained", { n }) or t("Home", "crumb").
//  2. data-i18n="#key" on a static element in index.html: its whole inner HTML is replaced (used for the footer and the notice).
//  3. Everything else on the page: any text node or placeholder/title/label that exactly matches an English key is swapped,
//     and keys with {slots} match the same sentence with any number or word in the slot. A MutationObserver keeps this up
//     as pages draw. Missing translations stay in English, so a page is never broken or half-empty.
// The ಕನ್ನಡ / English button is in the header for everyone (KN_PUBLIC); ?lang=kn or ?lang=en in a link also picks the language.
// The choice lasts for the browser tab, and Kannada pages say the translation is still being reviewed.
import { getJSON } from "./fetch.js";
const KEY = "bnm-lang";
export const KN_PUBLIC = true;
let LANG = "en", DICT = {}, PATTERNS = [];

// The site opens in English; a choice made with the button lasts for this browser tab (sessionStorage), not for ever.
const q = new URLSearchParams(location.search).get("lang");
try {
  localStorage.removeItem(KEY);   // an older version kept the choice permanently; forget it
  LANG = q === "kn" || q === "en" ? q : sessionStorage.getItem(KEY) || "en";
  if (q) sessionStorage.setItem(KEY, q);
} catch { LANG = q === "kn" ? "kn" : "en"; }

export const lang = () => LANG;
export const showSwitch = () => KN_PUBLIC || LANG === "kn" || q === "kn";

const escRe = (x) => x.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
export async function loadLang() {
  document.documentElement.lang = LANG;
  if (LANG === "en") return;
  try { DICT = await getJSON(`i18n/${LANG}.json`); } catch { DICT = {}; }
  PATTERNS = Object.keys(DICT).filter((k) => /\{\w+\}/.test(k) && !k.startsWith("#")).map((k) => {
    const names = [...k.matchAll(/\{(\w+)\}/g)].map((m) => m[1]);
    return { re: new RegExp("^" + escRe(k).replace(/\\\{\w+\\\}/g, "(.+?)") + "$"), names, out: DICT[k] };
  });
}

const fill = (s, vars) => (vars ? s.replace(/\{(\w+)\}/g, (m, k) => (vars[k] ?? m)) : s);
// t("English", vars) or t("English", "context"): a context picks "English@context" first, for words with two meanings.
export function t(en, vars) {
  if (LANG === "en") return fill(en, typeof vars === "object" ? vars : null);
  const ctx = typeof vars === "string" ? vars : null, v = typeof vars === "object" ? vars : null;
  return fill((ctx && DICT[`${en}@${ctx}`]) || DICT[en] || en, v);
}

function tr(text) {
  const s = text.trim(); if (!s || !/[A-Za-z]/.test(s)) return null;
  if (DICT[s] && !s.startsWith("#")) return text.replace(s, DICT[s]);
  for (const p of PATTERNS) { const m = s.match(p.re); if (m) return text.replace(s, fill(p.out, Object.fromEntries(p.names.map((n, i) => [n, m[i + 1]])))); }
  return null;
}

const ATTRS = ["placeholder", "title", "aria-label"];
export function translateDom(root = document.body) {
  if (LANG === "en") return;
  root.querySelectorAll?.("[data-i18n]").forEach((el) => { const k = el.dataset.i18n; if (DICT[k] && !el.dataset.i18nDone) { el.innerHTML = DICT[k]; el.dataset.i18nDone = "1"; } });
  const w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, { acceptNode: (n) => (n.parentElement?.closest("script,style,[translate=no],.notr") ? NodeFilter.FILTER_REJECT : NodeFilter.FILTER_ACCEPT) });
  const todo = []; for (let n = w.nextNode(); n; n = w.nextNode()) { const x = tr(n.nodeValue); if (x !== null && x !== n.nodeValue) todo.push([n, x]); }
  todo.forEach(([n, x]) => (n.nodeValue = x));
  (root.querySelectorAll ? [root, ...root.querySelectorAll("[placeholder],[title],[aria-label]")] : []).forEach((el) => ATTRS.forEach((a) => {
    const v = el.getAttribute?.(a); if (v) { const x = tr(v); if (x !== null && x !== v) el.setAttribute(a, x); } }));
}

let queued = false;
export function watch() {
  if (LANG === "en") return;
  translateDom(document.body);
  new MutationObserver(() => { if (queued) return; queued = true; requestAnimationFrame(() => { queued = false; translateDom(document.body); }); })
    .observe(document.body, { childList: true, subtree: true, characterData: true });
}

export function setLang(l) {
  try { sessionStorage.setItem(KEY, l); } catch { /* ignore */ }
  const u = new URL(location.href); u.searchParams.delete("lang");   // keep the address clean; the choice is kept for this tab
  if (u.toString() === location.href) location.reload(); else location.href = u.toString();
}
