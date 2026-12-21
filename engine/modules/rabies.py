"""Dog rabies, human deaths and cost under vaccination, neutering and sheltering.

The street-dog numbers come from dogs.py, year by year. Within each year a daily model follows the share of dogs that are
susceptible (s), incubating (e), infectious (i) and immune (v):
  new infections = beta x s x i          beta = R0 / infectious period (depends on the share infected, not on dogs per km2)
  incubating dogs become infectious after the incubation period; infectious dogs die
  a dose reaches a dog at random and protects vaccine_take_pct of the unprotected dogs it reaches; protection wanes
  pups and abandoned dogs arrive unprotected, so fast turnover of dogs erodes immunity
  a few rabid dogs arrive from outside the city
Dogs taken to shelters are immune in the same share as the rest, so removal does not raise the immune share.
Human deaths = rabid dogs x people bitten per rabid dog x share not treated x chance of rabies without treatment.
Neutered dogs are also vaccinated at the clinic, so neutering adds doses.
The effective reproduction number Re = R0 x s: below 1, each rabid dog infects fewer than one other and outbreaks die out.
Simplifications: the city is one well-mixed population, which greatly overstates outbreaks when Re is above 1.
Rows and totals therefore carry "grows": when it is true, the counts are not a forecast and must not be shown as one."""
from . import dogs

ID = "rabies"
METHODS = ["dog_rabies_seiv", "mass_dog_vax", "abc_cnvr"]
REQUIRES = ["campaign_pct_per_yr", "sheltered_pct_per_yr", "r0", "incubation_days", "infectious_days", "immunity_years", "vaccine_take_pct",
            "imported_rabid_per_yr", "bitten_per_rabid_dog", "death_untreated_pct", "treated_pct", "cost_dose_rs", "cost_sterilisation_rs",
            "cost_shelter_month_rs"]
LEVERS = ("campaign_pct_per_yr", "sheltered_pct_per_yr", "sterilisations_per_yr", "inflow_per_yr", "waste_food_cut_pct")


def _start(p, d):
    """Immune share and infected shares in balance under the present programme (first-year turnover and doses)."""
    N = d["dog_population"]; y1 = dogs.run(d, [0])[0]
    enter = (y1["births"] + d["inflow_per_yr"]) / N
    gain = p["vaccine_take_pct"] / 100 * (p["campaign_pct_per_yr"] / 100 + y1["sterilised_in_year"] / N)
    v = gain / (gain + enter + 1 / p["immunity_years"])
    re = p["r0"] * (1 - v)
    new = p["imported_rabid_per_yr"] / N / 365 / max(0.1, 1 - re)      # rabid dogs per dog per day, sustained by arrivals
    return v, new * p["incubation_days"], new * p["infectious_days"]


def run(p, d, years=range(2026, 2036), now=None):
    """p: rabies parameters; d: dogs parameters; now: present lever values used for the starting state (default: p and d themselves)."""
    now = now or {}
    v, e, i = _start({**p, **{k: x for k, x in now.items() if k in p}}, {**d, **{k: x for k, x in now.items() if k in d}})
    s = 1 - v - e - i
    pop = dogs.run({**d, "removed_pct_per_yr": p["sheltered_pct_per_yr"]}, years)
    beta, sig, alpha = p["r0"] / p["infectious_days"], 1 / p["incubation_days"], 1 / p["infectious_days"]
    wane, take = 1 / p["immunity_years"] / 365, p["vaccine_take_pct"] / 100
    prev, shelter, rows = float(d["dog_population"]), 0.0, []
    for r in pop:
        N = max(1.0, (prev + r["dog_population"]) / 2)
        enter = (r["births"] + d["inflow_per_yr"]) / N / 365
        doses = p["campaign_pct_per_yr"] / 100 * N
        dose = take * (doses + r["sterilised_in_year"]) / N / 365
        imp = p["imported_rabid_per_yr"] / N / 365
        rabid, top = 0.0, 0.0
        for _ in range(365):
            new, onset = beta * s * i, sig * e
            s, e, i, v = (s + enter - new - dose * s + wane * v, e + new - onset, i + onset + imp - alpha * i, v + dose * s - wane * v)
            t = s + e + i + v; s, e, i, v = s / t, e / t, i / t, v / t
            rabid += (onset + imp) * N; top = max(top, beta / alpha * s)
        bitten = rabid * p["bitten_per_rabid_dog"]
        deaths = bitten * (1 - p["treated_pct"] / 100) * p["death_untreated_pct"] / 100
        entered = shelter; shelter = shelter * (1 - d["death_rate"]) + r["removed_in_year"]
        cost = (doses * p["cost_dose_rs"] + r["sterilised_in_year"] * p["cost_sterilisation_rs"]
                + (entered + shelter) / 2 * 12 * p["cost_shelter_month_rs"]) / 1e7
        rows.append(dict(year=r["year"], dog_population=r["dog_population"], births=r["births"], immune_pct=100 * v, re=p["r0"] * s, rabid_dogs=rabid,
                         people_bitten=bitten, bites=r["bites_per_yr"], human_deaths=deaths, dogs_in_shelters=shelter, doses=doses, cost_cr=cost, grows=top >= 1))
        prev = r["dog_population"]
    return rows


def totals(rows):
    """Ten-year (or whole-run) sums used to compare strategies."""
    return dict(human_deaths=sum(r["human_deaths"] for r in rows), rabid_dogs=sum(r["rabid_dogs"] for r in rows), births=sum(r["births"] for r in rows), bites=sum(r["bites"] for r in rows),
                cost_cr=sum(r["cost_cr"] for r in rows), dogs_end=rows[-1]["dog_population"], re_end=rows[-1]["re"], immune_end=rows[-1]["immune_pct"],
                shelter_end=rows[-1]["dogs_in_shelters"], grows=any(r["grows"] for r in rows))


# Strategies compared on the Animals page. "set" gives lever values, "times" multiplies the present value; anything not named stays as it is.
STRATEGIES = [
    dict(id="present", name="Present programme continues", set={}),
    dict(id="half", name="Vaccination campaign halved", set={}, times={"campaign_pct_per_yr": 0.5}),
    dict(id="mass", name="Vaccinate 70% of street dogs every year", set={"campaign_pct_per_yr": 70}),
    dict(id="neuter", name="Neuter 60,000 dogs a year", set={"sterilisations_per_yr": 60000}),
    dict(id="both", name="Both: vaccinate 70% and neuter 60,000", set={"sterilisations_per_yr": 60000, "campaign_pct_per_yr": 70}),
    dict(id="shelter", name="Move 10% of street dogs to shelters every year", set={"sheltered_pct_per_yr": 10}),
]


def compare(p, d, years=range(2026, 2036)):
    """Every strategy against the present programme: deaths averted, extra cost and cost per death averted (None when nothing is averted)."""
    now = {k: ({**p, **d})[k] for k in LEVERS}
    out = []
    for st in STRATEGIES:
        ch = {**st["set"], **{k: f * now[k] for k, f in st.get("times", {}).items()}}
        t = totals(run({**p, **{k: x for k, x in ch.items() if k in p}}, {**d, **{k: x for k, x in ch.items() if k in d}}, years, now))
        base = out[0] if out else None
        averted = base["human_deaths"] - t["human_deaths"] if base else 0.0
        extra = t["cost_cr"] - base["cost_cr"] if base else 0.0
        out.append(dict(id=st["id"], name=st["name"], **t, deaths_averted=averted, extra_cost_cr=extra,
                        cost_per_death_averted_cr=extra / averted if averted > 1e-6 and extra > 0 and not t["grows"] else None))
    return out
