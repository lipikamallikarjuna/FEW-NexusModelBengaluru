"""Check every source link once a week and record when it last worked.

    python3 tools/check_links.py

Reads the source library (registry/evidence.json) and the links in site/js/config.js (laws, tools).
Writes site/data/linkcheck.json:
  {"checked": "YYYY-MM-DD", "summary": {...}, "links": {"<url>": {"s": "ok|broken|unknown", "code": 200, "ok": "YYYY-MM-DD"}}}
"ok"      the page answered (2xx or a redirect);
"broken"  the page is gone (404 or 410) or the site no longer exists;
"unknown" the site refused an automatic check (many news sites block robots: 401, 403, 429, timeouts). Not a fault.
"ok" keeps the date the link last worked, carried over from earlier runs. Standard library only.
"""
import datetime as dt
import json
import re
import socket
import sys
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "site/data/linkcheck.json"
UA = {"User-Agent": "Mozilla/5.0 (compatible; BengaluruNexusModel-linkcheck/1.0; +https://github.com/lipikamallikarjuna/FEW-NexusModelBengaluru)",
      "Accept": "text/html,application/pdf,*/*;q=0.8"}


# Pages that refuse automatic checkers (they answer 404 or drop the connection to scripts) but were opened and
# confirmed live by hand. Each entry keeps the date it was confirmed; re-confirm them now and then.
CHECKED_BY_HAND = {
    "https://api.sci.gov.in/supremecourt/2025/41706/41706_2025_2_1501_71480_Judgement_19-May-2026.pdf": "2026-11-30",
    "https://api.sci.gov.in/supremecourt/2025/41706/41706_2025_3_301_65687_FinalOrder_07-Nov-2025.pdf": "2026-11-30",
    "https://cag.gov.in/en/audit-report/details/125921": "2026-11-30",
    "https://ourworldindata.org/grapher/ghg-per-kg-poore": "2026-11-30",
    "https://pub.gov.sg/Public/WaterLoop/Sustainability/3Rs": "2026-11-30",
}


def urls():
    ev = json.loads((ROOT / "registry/evidence.json").read_text())
    ev = ev if isinstance(ev, list) else list(ev.values())
    found = {e["url"] for e in ev if e.get("url", "").startswith("http")}
    found |= set(re.findall(r'"(https?://[^"\s]+)"', (ROOT / "site/js/config.js").read_text()))
    return sorted(u for u in found if "api.tomtom.com" not in u and "{" not in u)


def classify(code, err=None):
    if code and (200 <= code < 400):
        return "ok"
    if code in (404, 410) or isinstance(err, socket.gaierror):
        return "broken"
    return "unknown"


def check(url):
    for method in ("HEAD", "GET"):
        try:
            req = urllib.request.Request(url, headers=UA, method=method)
            with urllib.request.urlopen(req, timeout=25) as r:
                return url, r.status, None
        except urllib.error.HTTPError as e:
            if method == "HEAD" and e.code in (403, 405, 400, 501):
                continue          # some servers refuse HEAD; try a GET
            return url, e.code, None
        except urllib.error.URLError as e:
            return url, None, e.reason if isinstance(e.reason, Exception) else e
        except Exception as e:  # noqa: BLE001 - timeouts, resets
            return url, None, e
    return url, None, None


def summarise(old, results, today):
    links = {}
    for url, code, err in results:
        s = classify(code, err)
        prev = old.get(url, {})
        if s != "ok" and url in CHECKED_BY_HAND:
            links[url] = {"s": "ok", "code": code, "ok": CHECKED_BY_HAND[url], "hand": True}
            continue
        links[url] = {"s": s, "code": code, "ok": today if s == "ok" else prev.get("ok")}
    n = {k: sum(v["s"] == k for v in links.values()) for k in ("ok", "broken", "unknown")}
    return {"checked": today, "summary": {"total": len(links), **n}, "links": links}


def main():
    old = json.loads(OUT.read_text()).get("links", {}) if OUT.exists() else {}
    us = urls()
    print(f"checking {len(us)} links", flush=True)
    with ThreadPoolExecutor(max_workers=8) as ex:
        results = list(ex.map(check, us))
    res = summarise(old, results, dt.date.today().isoformat())
    OUT.write_text(json.dumps(res, separators=(",", ":")))
    print(res["summary"])
    for u, v in res["links"].items():
        if v["s"] == "broken":
            print("  broken:", v["code"], u)


if __name__ == "__main__":
    sys.exit(main())
