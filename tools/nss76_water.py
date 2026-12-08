"""Where households get their water, by spending fifth: NSS 76th round (July-December 2018), Schedule 1.2 unit-level data.

Reads data_raw/nss76/CSV_DSHH_76.zip (public-use CSVs from microdata.gov.in, catalogue 153) and writes
cities/bengaluru/data/nss76_water_by_spending.json for urban Karnataka and for Bengaluru Urban district (NSS district 18).

Shares are of people (household weight x household size). Spending fifths are ranked by monthly spending per person
(usual monthly consumer expenditure / household size) within each area. Source codes (Schedule 1.2, block 5, items 1 and 17):
piped into dwelling 02, to yard or plot 03, from neighbour 04, public tap 05; tube well 06, hand pump 07, wells 08-09; tanker 10-11; bottled 01.
"""
import io, json, os, sys, zipfile
import numpy as np, pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ZIP = os.path.join(ROOT, "data_raw", "nss76", "CSV_DSHH_76.zip")
OUT = os.path.join(ROOT, "cities", "bengaluru", "data", "nss76_water_by_spending.json")
PIPED_IN, PIPED_ANY, BORE, TANKER = {2, 3}, {2, 3, 4, 5}, {6, 7, 8, 9}, {10, 11}


def load(zpath=ZIP):
    z = zipfile.ZipFile(zpath)
    rd = lambda n: pd.read_csv(io.BytesIO(z.read(next(f for f in z.namelist() if n in f))), dtype=str)
    h3, h5 = rd("L03_"), rd("L05_")
    m = h3[["HHID", "State", "Sector", "DistrictCode", "HH_size", "Total_Monthly_expenditure", "Multiplier"]].merge(
        h5[["HHID", "source_drinking_water", "source_water_notdrinking", "Access_source_water", "water_sufficient"]], on="HHID")
    m = m[(m.State == "29") & (m.Sector == "2")].copy()
    for c in ["HH_size", "Total_Monthly_expenditure", "Multiplier"]: m[c] = pd.to_numeric(m[c])
    m["mpce"] = m.Total_Monthly_expenditure / m.HH_size
    m["wp"] = m.Multiplier * m.HH_size
    for c, s in [("d", "source_drinking_water"), ("o", "source_water_notdrinking"), ("acc", "Access_source_water"), ("suf", "water_sufficient")]:
        m[c] = pd.to_numeric(m[s], errors="coerce")
    return m


def summarise(g, label):
    w = lambda x: round(float((x * g.wp).sum() / g.wp.sum()), 3)
    return dict(group=label, n=int(len(g)), mpce=int(round((g.mpce * g.wp).sum() / g.wp.sum())),
                piped_home_use=w(g.o.isin(PIPED_IN)), borewell_home_use=w(g.o.isin(BORE)), tanker_home_use=w(g.o.isin(TANKER)),
                piped_drinking=w(g.d.isin(PIPED_ANY)), bottled_drinking=w(g.d == 1), public_source=w(g.acc.isin({4, 5})), not_enough=w(g.suf == 2))


def run(m):
    out = dict(source="nss76_dwsh_2018", year="July-December 2018", note="Shares of people; fifths by spending per person within each area")
    for name, sub in [("urban_karnataka", m), ("bengaluru_urban", m[m.DistrictCode == "2918"])]:
        sub = sub.sort_values("mpce")
        q = np.minimum(np.ceil(sub.wp.cumsum() / sub.wp.sum() * 5).astype(int), 5)
        out[name] = dict(all=summarise(sub, "All"), fifths=[summarise(g, f"Fifth {k}") for k, g in sub.groupby(q)])
    return out


if __name__ == "__main__":
    r = run(load(sys.argv[1] if len(sys.argv) > 1 else ZIP))
    json.dump(r, open(OUT, "w"), indent=1)
    print("wrote", OUT, {k: r[k]["all"]["n"] for k in ("urban_karnataka", "bengaluru_urban")})
