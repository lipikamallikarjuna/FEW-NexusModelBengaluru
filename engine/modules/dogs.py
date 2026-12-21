"""Free-roaming dog population with sterilisation (birth-death model with density dependence).

N = total dogs, S = sterilised dogs.
Births  = b x (N - S) x max(0, 1 - N/K)     (only fertile dogs reproduce; food and shelter limit births)
Deaths  = d x N
Inflow  = abandoned or strayed pets (fertile) per year
New sterilisations per year are capped by the fertile population.
Dogs moved to shelters (removed_pct_per_yr, optional) are taken evenly from neutered and fertile dogs.
K (carrying capacity) falls when street food waste falls - the link to the waste module.
Rabies itself is modelled in rabies.py; the flag here only records whether vaccination reaches the WHO target of 70%."""
ID = "dogs"
METHODS = ["dog_pop_model", "abc_cnvr", "mass_dog_vax"]
REQUIRES = ["dog_population", "carrying_capacity", "birth_rate", "death_rate", "sterilised_pct", "sterilisations_per_yr",
            "vaccination_pct", "bites_per_1000_dogs", "waste_food_cut_pct", "inflow_per_yr"]


def run(p, years=range(2026, 2051)):
    N = float(p["dog_population"]); S = N * p["sterilised_pct"] / 100
    K = p["carrying_capacity"] * (1 - p["waste_food_cut_pct"] / 100)
    rows = []
    for y in years:
        births = p["birth_rate"] * (N - S) * max(0.0, 1 - N / K)
        deaths_N, deaths_S = p["death_rate"] * N, p["death_rate"] * S
        ster = min(p["sterilisations_per_yr"], max(0.0, N - S))
        gone = N * p.get("removed_pct_per_yr", 0) / 100; gone_S = gone * S / N if N else 0.0
        N = max(0.0, N + births - deaths_N + p.get("inflow_per_yr", 0) - gone)
        S = min(N, max(0.0, S - deaths_S + ster - gone_S))
        rows.append(dict(year=y, dog_population=N, sterilised_pct=100 * S / N if N else 0,
                         bites_per_yr=N / 1000 * p["bites_per_1000_dogs"],
                         rabies_transmission_interrupted=p["vaccination_pct"] >= 70,
                         births=births, sterilised_in_year=ster, removed_in_year=gone))
    return rows
