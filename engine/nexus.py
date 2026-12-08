"""The nexus beyond the city's own pipes and bins: the farms that feed it, energy from its waste, sewage and the dung of
its milk herd, a drought year and who pays for water. Inputs come from the batch 2026-12-08 (registry parameters
hinterland, bioenergy, dairy and stress). Same equations in site/js/pathway.js, tested against this file.

Hinterland (farms that grow the city's food, wherever they are):
  rice under alternate wetting and drying (AWD), share a:  rice water x rw,  rw = 1 - a x water cut
                                                          rice carbon x rc, rc = 1 - a x methane cut x methane share of rice's carbon
  groundwater pumped on farms (MLD)  = food irrigation water x groundwater share
  power to pump it (GWh a year)      = MLD x kWh per m3 x 365 / 1000,   kWh per m3 = 9.81 x lift (m) / (3,600 x pump efficiency)
  CO2 from that power (Mt)           = GWh x (1 - solar share) x grid factor / 1000      (outside the city: reported beside it)
  treated sewage sent to farm tanks  = the target, but never more than the treated sewage the city does not reuse itself
  agrivoltaics: GWh = MW x kWh per kW a year / 1000;  land kept farming (ha) = MW x ha per MW;  rent (Rs crore) = ha x 2.471 x rent / 1e7
Energy from waste and sewage (inside the city):
  wet waste processed is split: biogas share s to digesters, the rest composted
  bio-CNG (t/day) = wet x s x yield;   fossil gas replaced (Mt CO2) = t/day x 365 x GJ per t x kg CO2 per GJ / 1e9
  processing gas (Mt CO2e) = wet x [s x AD methane + (1 - s) x (compost methane + compost N2O)] with GWP 27 and 273 (IPCC AR6)
  sewage treated (MLD) = min(0.8 x water used, treatment capacity that year);  capacity rises on a line to the 2029 plan
  power from sludge (GWh) = treated x kWh per m3 x self-sufficiency x share with digesters x 365 / 1000
Dairy (One Health): milk the city drinks / milk per animal = herd; dung x share to biogas x m3 per kg = biogas,
  LPG replaced (Mt CO2) = m3 x MJ per m3 x 365 / 1000 x kg CO2 per GJ / 1e9     (outside the city: reported beside it)
Who pays: over-pumped water valued at the tanker price (Rs crore a year) = MLD x 1,000 kL x Rs per kL x 365 / 1e7."""
GWP_CH4, GWP_N2O = 27, 273   # IPCC AR6, 100 years (as the household and waste models)
SOLAR_KWH = 1533              # kWh per kW a year, as engine/pathway.py


def rice_factors(h):
    a = h["awd_share_pct"] / 100
    # carbon: methane falls, but field nitrous oxide rises (Jiang et al. 2019: +105% from a small base)
    return 1 - a * h["awd_water_cut_pct"] / 100, 1 - a * (h["awd_ch4_cut_pct"] / 100 * h["rice_ch4_share"] - h["awd_n2o_rise_pct"] / 100 * h["rice_n2o_share"])


def kwh_per_m3(h):
    return 9.81 * h["pump_head_m"] / (3600 * h["pump_eff"])


def hinterland(h, food_blue_mld, spare_treated_mld, grid):
    gw = food_blue_mld * h["gw_share"]
    gwh = gw * kwh_per_m3(h) * 365 / 1000
    agri = h["agrivoltaic_mw"] * SOLAR_KWH / 1000
    land = h["agrivoltaic_mw"] * h["ha_per_mw"]
    return dict(farm_gw_mld=gw, farm_pump_gwh=gwh, farm_pump_co2_mt=gwh * (1 - h["solar_pump_pct"] / 100) * grid / 1000,
                farm_reuse_mld=max(0.0, min(h["farm_reuse_mld"], spare_treated_mld)), agri_gwh=agri, agri_co2_mt=agri * grid / 1000,
                agri_land_ha=land, agri_rent_cr=land * 2.471 * h["rent_rs_acre_yr"] / 1e7)


def treated_mld(b, water_used_mld, year):
    cap = b["stp_cap_2026_mld"] + (b["stp_cap_2029_mld"] - b["stp_cap_2026_mld"]) * min(1.0, max(0.0, (year - 2026) / 3))
    return min(0.8 * water_used_mld, cap)


def bioenergy(b, wet_tpd, treated, grid):
    s = b["biogas_share_pct"] / 100
    cbg = wet_tpd * s * b["cbg_yield"]
    ch4 = wet_tpd * (s * b["ad_ch4_g_kg"] + (1 - s) * b["compost_ch4_g_kg"]) / 1000   # t a day
    n2o = wet_tpd * (1 - s) * b["compost_n2o_g_kg"] / 1000
    sludge = treated * b["stp_kwh_m3"] * b["sludge_selfsuff"] * b["sludge_digester_pct"] / 100 * 365 / 1000
    return dict(cbg_tpd=cbg, cbg_co2_mt=cbg * 365 * b["cbg_gj_per_t"] * b["gas_kg_co2_per_gj"] / 1e9,
                wet_process_mt=(ch4 * GWP_CH4 + n2o * GWP_N2O) * 365 / 1e6, sewage_treated_mld=treated, sludge_gwh=sludge, sludge_co2_mt=sludge * grid / 1000)


def dairy(d, milk_kg_person_day, pop_m):
    milk = milk_kg_person_day * pop_m * 1000                       # t a day
    yld = d["crossbred_share"] * d["yield_crossbred"] + (1 - d["crossbred_share"]) * d["yield_indigenous"]
    herd = milk * 1000 / yld
    m3 = herd * d["dung_kg_day"] * d["dung_biogas_pct"] / 100 * d["biogas_m3_kg"]
    return dict(milk_tpd=milk, dairy_herd_k=herd / 1000, dung_biogas_m3pd=m3, dung_co2_mt=m3 * d["biogas_mj_m3"] * 365 / 1000 * d["lpg_kg_co2_per_gj"] / 1e9)


def tanker_value_cr(s, overdraft_mld, drought=False):
    return overdraft_mld * 1000 * (s["tanker_drought_rs_kl"] if drought else s["tanker_rs_kl"]) * 365 / 1e7


def water_bills_by_group(s, hh, fractiles):
    """The same water (norm litres a day per person) as a share of spending in each spending group (HCES fractiles, urban
    Karnataka): piped, tanker in a normal year, tanker in a drought. Same household size and use for every group, so the
    differences come from spending alone."""
    kl = hh["water_lpcd"] * hh["household_size"] * 365 / 12 / 1000
    out = []
    for f in fractiles:
        budget = f["mpce"] * hh["household_size"]
        out.append(dict(group=f["range"], mpce=f["mpce"], budget_rs=budget, piped_share=kl * s["piped_rs_kl"] / budget,
                        tanker_share=kl * s["tanker_rs_kl"] / budget, drought_share=kl * s["tanker_drought_rs_kl"] / budget))
    return out


def water_bill(s, hh, drought=False):
    """Share of a low-income household's monthly spending that goes on water: piped vs bought from tankers."""
    kl = hh["water_lpcd"] * hh["household_size"] * 365 / 12 / 1000
    budget = hh["mpce_urban"] * hh["seg_low_mult"] * hh["household_size"]
    t = s["tanker_drought_rs_kl"] if drought else s["tanker_rs_kl"]
    return dict(kl_month=kl, budget_rs=budget, piped_rs=kl * s["piped_rs_kl"], tanker_rs=kl * t,
                piped_share=kl * s["piped_rs_kl"] / budget, tanker_share=kl * t / budget)


# Who each 2050 strategy reaches, by spending fifth. Each strategy that works through the home is tied to one item of the
# NSS 2018 housing survey (tools/nss76_water.py): the share of people in each fifth the strategy can reach directly.
# Strategies that work through farms, the grid or city plants are not tied to a home, so they have no item.
REACH = [
    dict(id="water", item="piped_home_use", reach="Main water for the home is piped",
         why="Leak fixes, more supply and the free first tier reach homes on the piped network."),
    dict(id="waste", item="city_garbage_pickup", reach="Garbage is collected by the city",
         why="Sorting at home and wet-waste processing start from homes the city already collects from."),
    dict(id="energy", item="own_house_with_roof", reach="Owns an independent house (a roof of its own for solar)",
         why="Rooftop solar needs a roof you own. Paying for the panels is a further barrier this item does not show."),
    dict(id="trees", item="sheet_roof", reach="Lives under a metal or asbestos sheet roof",
         why="The hottest homes; cool roofs and shade help them most."),
]


def who_gains(access, gap_pts):
    """For each strategy with a survey item: the share of people it reaches in each spending fifth, the gap between the
    richest and the poorest fifth (points), and which way it leans. Gaps under gap_pts are treated as even (sample size)."""
    out = []
    for r in REACH:
        f = [g[r["item"]] for g in access["fifths"]]
        gap = (f[-1] - f[0]) * 100
        lean = "even" if abs(gap) < gap_pts else ("richer" if gap > 0 else "poorer")
        out.append(dict(r, fifths=f, all=access["all"][r["item"]], gap_pts=gap, lean=lean))
    return out
