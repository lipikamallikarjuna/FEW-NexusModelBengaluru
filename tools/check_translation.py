"""Automatic checks on the Kannada translation (site/i18n/kn.json), run before every push and by the tests.

Errors (the check fails):
  - a number, rupee amount or percentage in the English is missing or changed in the Kannada;
  - a {slot} is missing, renamed or added;
  - a link (href) or the number of links differs, or a symbol the page relies on (▸, →, ⓘ, ₹, +, %) is lost;
  - a translation is empty, or a #block key has no matching data-i18n element in index.html.
Warnings (shown, for the reviewer):
  - the Kannada has little Kannada script (an untranslated line);
  - a glossary term in the English is not rendered with its agreed Kannada (or an accepted alternative);
  - the Kannada is much shorter or longer than usual for its English.
Usage: python3 tools/check_translation.py [--strict]   (--strict also fails on warnings)"""
import csv, html, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KN = os.path.join(ROOT, "site", "i18n", "kn.json")
INDEX = os.path.join(ROOT, "site", "index.html")
GLOSSARY = os.path.join(ROOT, "translation", "glossary_kn.csv")

NUM = re.compile(r"\d[\d,.]*\d|\d")
SLOT = re.compile(r"\{(\w+)\}")
HREF = re.compile(r'href="([^"]+)"')
SYMBOLS = ["▸", "→", "ⓘ", "₹", "+", "%", "°C", "CO₂"]   # km² may become ಚ.ಕಿ.ಮೀ. (checked below)
KANNADA = re.compile(r"[ಀ-೿]")
LATIN_OK = {"Bengaluru Nexus Model", "GitHub", "MLD", "MW", "PM2.5", "CO₂e", "AI", "AGPL-3.0", "CC BY-SA", "DataMeet", "OpenStreetMap", "CARTO", "doi", "Lipika Mallikarjuna", "Vonter/bmtc-gtfs", "to verify"}


def english_blocks():
    src = open(INDEX, encoding="utf-8").read()
    return {m.group(1): m.group(2).strip() for m in re.finditer(r'data-i18n="(#[\w]+)"[^>]*>(.*?)</p>', src, re.S)}


def glossary():
    if not os.path.exists(GLOSSARY): return []
    rows = list(csv.DictReader(open(GLOSSARY, encoding="utf-8")))
    return [r for r in rows if r["english"] and r["kannada"] and r["kannada"] != r["english"]]


def text(x): return html.unescape(re.sub(r"<[^>]+>", " ", x))


def check(kn=None):
    kn = kn if kn is not None else json.load(open(KN, encoding="utf-8"))
    blocks, gl, errors, warnings = english_blocks(), glossary(), [], []
    for key, k in kn.items():
        if key.startswith("#"):
            if key not in blocks: errors.append(f"{key}: no element with data-i18n=\"{key}\" in index.html"); continue
            en = blocks[key]
        else:
            en = key.split("@")[0]
        if not k.strip(): errors.append(f"{key!r}: empty translation"); continue
        en_t, k_t = text(en), text(k)
        a, b = sorted(NUM.findall(en_t)), sorted(NUM.findall(k_t))
        if a != b: errors.append(f"{key[:70]!r}: numbers differ (English {a}, Kannada {b})")
        if sorted(SLOT.findall(en)) != sorted(SLOT.findall(k)): errors.append(f"{key[:70]!r}: slots differ")
        if "km²" in en and "km²" not in k and "ಚ.ಕಿ.ಮೀ" not in k: errors.append(f"{key[:70]!r}: unit km² lost")
        if key.startswith("#") and not en:   # a Kannada-only block (the translation notice): nothing to compare
            continue
        if HREF.findall(en) != HREF.findall(k): errors.append(f"{key[:70]!r}: links differ")
        for s in SYMBOLS:
            if en.count(s) > k.count(s): errors.append(f"{key[:70]!r}: symbol {s!r} lost")
        letters = [c for c in SLOT.sub("", k_t) if c.isalpha()]
        rest = k_t
        for ok in LATIN_OK: rest = rest.replace(ok, "")
        if letters and len(KANNADA.findall(k_t)) / len(letters) < 0.5 and re.search(r"[A-Za-z]{3}", rest):
            warnings.append(f"{key[:70]!r}: mostly not in Kannada script")
        if len(en_t) > 25:
            r = len(k_t) / len(en_t)
            if r < 0.6 or r > 2.2: warnings.append(f"{key[:70]!r}: length ratio {r:.2f} is unusual")
        en_g = en_t.replace("Bengaluru Nexus Model", "")   # the product name stays in English
        for g in gl:
            flags = 0 if g["english"].isupper() else re.I   # acronyms match only in capitals
            if re.search(r"(?<![A-Za-z])" + re.escape(g["english"]) + r"(?![A-Za-z-])", en_g, flags):
                ok = [g["kannada"]] + [x.strip() for x in g.get("also_accept", "").split(";") if x.strip()]
                stems = [o[:max(2, len(o) - 2)] for o in ok]   # allow Kannada case endings on the agreed word
                if not any(s in k for s in stems): warnings.append(f"{key[:70]!r}: glossary term '{g['english']}' not rendered as {ok[0]}")
    return errors, warnings


if __name__ == "__main__":
    errors, warnings = check()
    for w in warnings: print("warning:", w)
    for e in errors: print("ERROR:", e)
    n = len(json.load(open(KN, encoding="utf-8")))
    print(f"{n} strings checked: {len(errors)} errors, {len(warnings)} warnings")
    sys.exit(1 if errors or ("--strict" in sys.argv and warnings) else 0)
