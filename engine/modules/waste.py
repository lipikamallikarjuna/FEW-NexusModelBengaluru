"""Solid waste and landfills: mass balance, legacy-dump biomining and landfill methane (IPCC first-order decay).

Flows per day: generated -> segregated (wet / dry) or mixed.
Processed = segregated wet x wet_processed + segregated dry x dry_recovery. Everything else is landfilled.
Methane follows the IPCC 2006 first-order decay (FOD) method: degradable carbon deposited each year decays at rate k;
CH4 = decayed DOC x F(0.5) x 16/12 x (1 - oxidation 0.1)."""
import math
ID = "waste"
METHODS = ["mfa", "ipcc_fod", "biomining"]
REQUIRES = ["population_m", "generation_kg_pc", "segregation_pct", "wet_share_pct", "wet_processed_pct", "dry_recovery_pct",
            "legacy_mt", "biomining_mt_per_yr", "doc_frac", "k_decay", "legacy_undecayed_frac"]
POP_GROWTH = 0.02  # placeholder, per year
DOCF, F_CH4, OX, MCF = 0.5, 0.5, 0.1, 0.8  # IPCC defaults (fraction decomposing, CH4 in gas, oxidation, unmanaged-deep MCF)


def run(p, years=range(2026, 2051)):
    rows, legacy = [], p["legacy_mt"]
    # decomposable degradable organic carbon (t): legacy dump stock (partly decayed) plus new deposits
    legacy_ddocm = p["legacy_mt"] * 1e6 * p["doc_frac"] * DOCF * MCF * p["legacy_undecayed_frac"]
    ddocm = 0.0
    for i, y in enumerate(years):
        pop = p["population_m"] * (1 + p.get("pop_growth_pct", POP_GROWTH * 100) / 100) ** i
        gen_tpd = pop * 1e6 * p["generation_kg_pc"] / 1000
        seg = gen_tpd * p["segregation_pct"] / 100
        wet_seg, dry_seg = seg * p["wet_share_pct"] / 100, seg * (1 - p["wet_share_pct"] / 100)
        processed = wet_seg * p["wet_processed_pct"] / 100 + dry_seg * p["dry_recovery_pct"] / 100
        landfilled = gen_tpd - processed
        # IPCC FOD on landfilled mass (organic share of the unprocessed stream approximated by wet share)
        deposited_ddocm = landfilled * 365 * p["doc_frac"] * DOCF * MCF
        decayed = (ddocm + legacy_ddocm) * (1 - math.exp(-p["k_decay"]))
        share_new = ddocm / (ddocm + legacy_ddocm) if ddocm + legacy_ddocm else 0
        ddocm = ddocm - decayed * share_new + deposited_ddocm
        legacy_ddocm -= decayed * (1 - share_new)
        ch4_kt = decayed * F_CH4 * 16 / 12 * (1 - OX) / 1000
        mined = min(legacy, p["biomining_mt_per_yr"])
        if legacy > 0: legacy_ddocm *= (1 - mined / legacy)  # biomining removes the remaining carbon with the waste
        legacy -= mined
        rows.append(dict(year=y, waste_tpd=gen_tpd, segregation_pct=p["segregation_pct"], processed_pct=100 * processed / gen_tpd,
                         landfilled_tpd=landfilled, legacy_waste_mt=legacy, landfill_ch4_kt=ch4_kt,
                         street_food_waste_index=landfilled / gen_tpd))
    return rows
