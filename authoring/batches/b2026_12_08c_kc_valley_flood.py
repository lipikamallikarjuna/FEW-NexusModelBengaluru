"""Batch 2026-12-08c: a routed storm-drain model for the Koramangala-Challaghatta (K&C) valley.

The K&C valley is the city's largest drainage valley. Rain on paved streets runs into the K-100 and Challaghatta drains, through
Madiwala and Agara lakes into Bellandur lake, then Varthur lake and out of the city. The new model follows a storm through that chain
every five minutes: where drains overflow onto streets, how high the lakes rise and when they spill.

Sizes come from open sources (IISc, CSE, Citizen Matters). Drain capacities and lake outlet sizes are placeholders: the city's
drain survey (BBMP / GBA storm-water master plan) is not public. The split of the valley into its four parts is an assumption.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from b2026_12_08b_roads_commute_links import E as _E, P_

BATCH = "2026-12-08c-kc-valley-flood"
F = "flooding_drainage"


def E(*a):
    d = _E(*a)
    d["batch"] = BATCH
    return d


EVIDENCE = [
 E("iisc_etr116_bellandur", "Bellandur and Varthur Lakes Rejuvenation Blueprint (IISc ENVIS Technical Report 116, 2017)", "Ramachandra T.V. et al.", 2017, "report",
   False, "descriptive", "The Koramangala-Challaghatta valley is the largest of Bengaluru's three main valleys, about 255 sq km of the 741 sq km city. "
   "Bellandur lake covers 366.89 ha (906 acres 25 guntas) in the village land records. Other IISc pages give 290 sq km for the valley.",
   "K&C valley 255 sq km; Bellandur lake 366.89 ha", "Flooding: size of the valley and of its biggest lake.",
   "https://wgbis.ces.iisc.ac.in/energy/water/paper/ETR116/sec2.html", [F, "groundwater_lakes"], "Bengaluru"),
 E("cse_bellandur_catchment", "Cases on protection of lakes: Bellandur (Centre for Science and Environment)", "Centre for Science and Environment", 2016,
   "website", False, "descriptive", "The catchment of Bellandur tank is about 148 sq km. Wider boundaries in other sources give up to 279-287 sq km.",
   "Bellandur catchment about 148 sq km", "Flooding: how much of the valley drains into Bellandur.",
   "https://www.cseindia.org/cases-on-protection-of-lakes-2572", [F, "groundwater_lakes"], "Bengaluru"),
 E("cm_k100_drain", "Tracing the K-100 storm-water drain network (Citizen Matters)", "Citizen Matters", 2023, "news", False, "descriptive",
   "The K-100 is the first primary storm-water drain of the Koramangala valley. It runs from near Majestic to Bellandur lake and serves "
   "a catchment of 32 sq km.", "K-100 catchment 32 sq km", "Flooding: the central-city branch of the valley.",
   "https://citizenmatters.in/the-k-100-drain-tour/", [F], "Bengaluru"),
 E("iisc_etr131_koramangala", "Koramangala floods (IISc ENVIS Technical Report 131)", "Ramachandra T.V. et al.", 2017, "report", False, "modelled",
   "The Koramangala drain narrowed from 45 m (land records) to about 20 m. Restored channels 15-18 m wide with up to 2 m of water "
   "would carry up to about 62 cubic metres a second. A modelled figure for a restored channel, not a measured capacity.",
   "Channel 45 m to 20 m; restored channel up to 61.96 m3/s", "Flooding: a rough size for a main drain's capacity.",
   "https://wgbis.ces.iisc.ac.in/energy/water/paper/ETR131/section3.html", [F], "Bengaluru"),
 E("iisc_madiwala_lake", "Madiwala lake extent (IISc wetlands study)", "Ramachandra T.V. et al.", 2016, "report", False, "descriptive",
   "Madiwala lake: total extent 272 acres (110.07 ha), of which about 200 acres (80.93 ha) is water spread and 72 acres wetland.",
   "Madiwala 110 ha (81 ha water spread)", "Flooding: lake storage in the Challaghatta branch.",
   "https://wgbis.ces.iisc.ac.in/energy/water/paper/ETR95/wetlands.html", [F, "groundwater_lakes"], "Bengaluru"),
 E("wiki_lakes_blr", "Lakes in Bangalore and Agara Lake (Wikipedia)", "Wikipedia contributors", 2025, "website", False, "descriptive",
   "Varthur lake 180.40 ha, the second largest in the city; Agara lake 80 acres (32 ha). Encyclopaedia figures; to verify against "
   "the lake authority's records.", "Varthur 180.4 ha; Agara 32 ha", "Flooding: lake storage downstream of Bellandur.",
   "https://en.wikipedia.org/wiki/Agara_Lake", [F, "groundwater_lakes"], "Bengaluru"),
 E("dh_drains_75mm", "Monsoon flood fury: not yet battle ready (Deccan Herald)", "Deccan Herald", 2019, "news", False, "news",
   "Older drains were designed for peak rain of about 75 mm an hour; peaks over the last decade have been around 125 mm an hour. "
   "Other officials and experts quote 60-70 mm an hour. Year of the article to verify.", "Drains built for 75 mm/h; recent peaks about 125 mm/h",
   "Flooding: design storm and recent storms.", "https://www.deccanherald.com/specials/point-blank/monsoon-flood-fury-not-yet-battle-ready-734464.html",
   [F], "Bengaluru"),
 E("bbmp_swd_masterplan", "Master plan project report on remodelling of storm water drains (BBMP)", "Bruhat Bengaluru Mahanagara Palike", 2012, "report",
   False, "descriptive", "About 840 km of storm-water drains in the BBMP area: 415 km primary and 425 km secondary. The CAG audit (2021) gives 842 km "
   "and 856.74 km including drains outside the city used in the hydraulic study. Drain capacities by reach are in the master plan, which "
   "is not openly published.", "840 km of drains (415 primary, 425 secondary)", "Flooding: the drain network; where capacities would come from.",
   "https://www.slideshare.net/slideshow/master-plan-project-report-on-remodeling-of-storm-water-drainsbbmp/70542920", [F], "Bengaluru"),
]

NEW_PARAMETERS = [
 P_("flood", "storm_hours", "How long the storm lasts", 2, "hours", "assumption", 1, 6,
    notes="Bengaluru's floods mostly follow 1-3 hour cloudbursts; May 2022 brought about 100 mm in 1.5 hours (news)"),
 P_("flood", "lake_drawdown_m", "How far lakes are lowered before the rains", 0, "m", "assumption", 0, 1.5,
    notes="0 = lakes kept full, as most are today (sewage inflow keeps them topped up)"),
 P_("flood", "lake_bank_m", "How far a lake can rise before it spills onto land around it", 1.0, "m", "placeholder", 0.5, 2,
    notes="Bund heights are not published; to verify with the lake authority"),
]

CASES, PLAYBOOKS = [], []
