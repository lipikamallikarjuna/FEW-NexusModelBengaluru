"""Batch 2026-12-09: the project timeline. Bengaluru's big projects and schemes, planned against actual.

For every sector (water, floods and lakes, waste, energy, transport, food, housing and buildings, governance) the big projects
and schemes: the year each was announced or approved, its budget then, its first deadline, and where it stands now (done,
ongoing, delayed, stalled, revived, shelved, failed), with its current deadline and cost. Writes
cities/bengaluru/data/projects_timeline.json; engine/timeline.py works out the delay and the cost overrun, and the website
draws it on the "Promises" page (#/timeline).

Rules:
  - Every number comes from a source in the library. A value not found is left empty and listed in `to_find`; a field that does
    not apply to the project (a running scheme has no deadline, a plan has no budget) is listed in `not_applicable`.
  - Budgets and costs are in rupees crore of the day they were reported, not adjusted for inflation.
  - Years only: a project due in March 2030 counts as 2030. Delays are whole calendar years.
  - Most figures were read from news reports through search summaries. Where reports disagree, the notes say so; anything
    marked "to verify" should be checked against the agency's own documents (DPR, cabinet note, CAG report) before a paper
    cites it.
"""
import os, sys
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
from b2026_12_08b_roads_commute_links import E as _E
from methods import M
from engine.timeline import derive

BATCH = "2026-12-09-project-timeline"
AS_OF = "2026-12-09"
W, FL, SW, EN, TR, RD, FS, HO, GOV, MF = ("water_supply", "flooding_drainage", "solid_waste", "energy_power", "transport_traffic", "roads_infrastructure",
                                          "food_security", "housing_informal", "governance_data", "municipal_finance")
SUMMARY_NOTE = "Read from a search summary of the article; to verify against the original."


def E(*a):
    d = _E(*a)
    d["batch"] = BATCH
    return d


EVIDENCE = [
 # transport: rail and metro
 E("mrt_suburban_2030", "Bengaluru Suburban Rail Project completion deadline extended to March 2030 (Metro Rail Today, 2026)", "Metro Rail Today", 2026, "news", False, "news",
   "Sanctioned in October 2020 at an estimated Rs 15,767 crore (K-RIDE) with an October 2026 deadline (some reports say December 2025); the target is now "
   "March 2030. Corridor 2 by December 2028, Corridor 4 by June 2029, Corridors 1 and 3 by March 2030. Causes: land, slow works, trains. " + SUMMARY_NOTE,
   "Rs 15,767 crore; due Oct 2026, now Mar 2030", "Timeline: suburban rail.",
   "https://metrorailtoday.com/news/bengaluru-suburban-rail-project-completion-deadline-extended-to-march-2030", [TR], "Bengaluru"),
 E("dh_suburban_long_halt", "Bengaluru suburban rail: the long halt before flag-off (Deccan Herald, 2022)", "Deccan Herald", 2022, "news", False, "news",
   "The 148-km suburban rail was first proposed in the early 1980s and approved only in 2020; it sat on discussion tables for about 40 years. " + SUMMARY_NOTE,
   "First proposed early 1980s; approved 2020", "Timeline: how long suburban rail was talked about.",
   "https://www.deccanherald.com/india/karnataka/bengaluru/bengaluru-suburban-rail-the-long-halt-before-flag-off-1148045.html", [TR], "Bengaluru"),
 E("dh_metro_ph1_2017", "Metro phase 1 comes on track, at a huge cost (Deccan Herald, 2017)", "Deccan Herald", 2017, "news", False, "news",
   "Phase 1 was approved by the Union Cabinet on 25 April 2006 at Rs 6,395 crore; extended to 42.2 km and revised to Rs 8,158 crore, then Rs 11,609 crore "
   "(January 2011 prices), with two more revisions; it opened in full in 2017 after a six-year delay. The Rs 6,395 crore and the approval date were read "
   "from an encyclopaedia summary; " + SUMMARY_NOTE, "Rs 6,395 crore (2006); six years late",
   "Timeline: metro phase 1.", "https://www.deccanherald.com/content/606783/metro-phase-come-track-huge.html", [TR], "Bengaluru"),
 E("dh_metro_ph2_delays_2024", "Bengaluru Metro Phase 2 delays push up cost by Rs 10,000 crore (Deccan Herald, 2024)", "Deccan Herald", 2024, "news", False, "news",
   "Phase 2 cost revised from Rs 30,695 crore to about Rs 40,614 crore after delays. The same reporting lists Phase 1 (42.3 km) at Rs 14,133.11 crore. " + SUMMARY_NOTE,
   "Phase 2 Rs 30,695 -> 40,614 crore; Phase 1 Rs 14,133 crore", "Timeline: metro costs.",
   "https://www.deccanherald.com/india/karnataka/bengaluru/bengaluru-metro-phase-2-delays-push-up-cost-by-rs-10000-cr-3307265", [TR, MF], "Bengaluru"),
 E("dh_metro_ph2_cabinet_2025", "Karnataka cabinet okays Rs 9,729.90 crore cost hike for Namma Metro's Phase 2 (Deccan Herald, 2025)", "Deccan Herald", 2025, "news", False, "news",
   "Phase 2 was approved in 2014 at Rs 26,405.14 crore (72 km); the cabinet approved a revised cost of Rs 40,425 crore against Rs 30,695.12 crore estimated "
   "earlier. " + SUMMARY_NOTE, "Rs 26,405 crore (2014) -> Rs 40,425 crore", "Timeline: metro phase 2 budget then and now.",
   "https://www.deccanherald.com/india/karnataka/bengaluru/karnataka-cabinet-okays-rs-972990-crore-cost-hike-for-namma-metros-phase-2-3553615", [TR, MF], "Bengaluru"),
 E("dh_metro_mess_2025", "Bengaluru's metro mess: deadlines and delays (Deccan Herald, 2025)", "Deccan Herald", 2025, "news", False, "news",
   "Phase 2 was promised for 2020, ahead of the 2018 assembly election; the Pink Line, due in 2020, slipped to 2026 and its estimate rose from Rs 8,730 crore "
   "(DPR) to Rs 17,346 crore. Phase 2 as a whole is now expected by mid-2027. " + SUMMARY_NOTE, "Phase 2 due 2020; Pink Line Rs 8,730 -> 17,346 crore",
   "Timeline: metro phase 2 deadline.", "https://www.deccanherald.com/india/karnataka/bengaluru/bengaluru-s-metro-mess-deadlines-and-delays-3500512", [TR], "Bengaluru"),
 E("swarajya_ph2ab_2021", "Modi cabinet approves much-awaited Bengaluru Metro Phase 2A and 2B (Swarajya, 2021)", "Swarajya", 2021, "news", False, "news",
   "The Union Cabinet approved Phase 2A (Silk Board-KR Puram) and 2B (to the airport), together about Rs 14,788 crore (another report says Rs 15,131 crore). "
   + SUMMARY_NOTE, "Rs 14,788 crore", "Timeline: Blue Line budget.",
   "https://swarajyamag.com/insta/bengaluru-metro-modi-cabinet-approves-much-awaited-phase-2a-2b-connecting-silk-board-k-r-puram-airport", [TR], "Bengaluru"),
 E("tnm_airport_metro_2025", "Karnataka government sets 2025 deadline for Bengaluru airport metro line (The News Minute, 2021)", "The News Minute", 2021, "news", False, "news",
   "The state set 2025 as the deadline for the airport metro line (Phase 2A and 2B). " + SUMMARY_NOTE, "Due 2025", "Timeline: Blue Line first deadline.",
   "https://www.thenewsminute.com/article/karnataka-government-sets-2025-deadline-bengaluru-airport-metro-line-148635", [TR], "Bengaluru"),
 E("oneindia_blue_2027", "Namma Metro Blue Line: Silk Board to airport route to open by December 2027 (OneIndia, 2025)", "OneIndia", 2025, "news", False, "news",
   "The Blue Line to the airport now has a December 2027 deadline; Phase 2A passenger service is expected in early to mid 2027. " + SUMMARY_NOTE,
   "Now due December 2027", "Timeline: Blue Line current deadline.",
   "https://www.oneindia.com/bengaluru/namma-metro-blue-line-bengaluru-s-silk-board-to-airport-route-to-open-by-december-2027-7854863.html", [TR], "Bengaluru"),
 E("pib_metro_ph3_2024", "Cabinet approves two corridors of Bangalore Metro Phase 3, 44.65 km with 31 stations (PIB, August 2024)", "Government of India (PIB)", 2024,
   "policy_document", False, "descriptive", "Total completion cost Rs 15,611 crore; to be operational by 2029.", "Rs 15,611 crore; due 2029",
   "Timeline: metro phase 3 budget and first deadline.",
   "https://pmindia.gov.in/en/news_updates/cabinet-approves-two-corridors-of-bangalore-metro-rail-project-phase-3-project-for-44-65-km-with-31stations", [TR], "Bengaluru"),
 E("dh_metro_ph3_2031", "Namma Metro Phase 3 deadline pushed to May 2031, cost up 5% (Deccan Herald, 2025)", "Deccan Herald", 2025, "news", False, "news",
   "Phase 3 is now expected by May 2031 (earlier 2029, then late 2030); the cost is about 5% above Rs 15,611 crore (exact figure not in the summary). " + SUMMARY_NOTE,
   "Due May 2031; cost about +5%", "Timeline: metro phase 3 current deadline.",
   "https://www.deccanherald.com/india/karnataka/bengaluru/namma-metro-phase-3-deadline-pushed-to-may-2031-cost-up-5-3691780", [TR], "Bengaluru"),
 E("dh_metro_ph3a_2024", "Metro Phase 3A to cost Rs 28,405 crore, 35% funded by loans (Deccan Herald, 2024)", "Deccan Herald", 2024, "news", False, "news",
   "The state cabinet cleared the 36.59-km Hebbal-Sarjapur line at Rs 28,405 crore; tentative deadline 2031 (five and a half years from approval). " + SUMMARY_NOTE,
   "Rs 28,405 crore; due 2031", "Timeline: metro phase 3A budget and first deadline.",
   "https://www.deccanherald.com/india/karnataka/bengaluru/metro-ph-3a-to-cost-rs-28-405-cr-35-funded-by-loans-3080860", [TR], "Bengaluru"),
 E("oneindia_ph3a_2033", "Hebbal-Sarjapur Red metro line may not be ready before 2033 as Centre's approval remains pending (OneIndia, 2026)", "OneIndia", 2026, "news", False,
   "news", "A revised DPR (January 2026) cut the estimate from Rs 28,405 crore to Rs 25,999 crore; the line now waits for central approval and may open by 2033 "
   "(Deccan Herald: April 2033). " + SUMMARY_NOTE, "Rs 25,999 crore; due 2033", "Timeline: metro phase 3A now.",
   "https://www.oneindia.com/bengaluru/hebbal-sarjapur-red-metro-line-may-not-be-ready-before-2033-as-centres-approval-remains-pending-8267363.html", [TR], "Bengaluru"),
 # transport: roads
 E("prr_bbc_reporting", "Peripheral Ring Road / Bengaluru Business Corridor: notifications, failed tenders and the HUDCO loan (Deccan Herald; Construction World; Business Today)",
   "Deccan Herald; Construction World; Business Today", 2025, "news", False, "news",
   "BDA issued a preliminary notification for 1,810 acres in 67 villages in April 2007 (another stretch was first notified in 2005) and had acquired about 3 acres "
   "by 2021. HUDCO agreed to lend Rs 27,000 crore (Rs 21,000 crore for land, Rs 6,000 crore for the road) for the then 73-km road; the cabinet approved a 117-km "
   "Bengaluru Business Corridor in October 2025. Lengths differ between reports. " + SUMMARY_NOTE,
   "Notified 2007; Rs 27,000 crore HUDCO loan", "Timeline: peripheral ring road.",
   "https://www.constructionworld.in/transport-infrastructure/highways-and-roads-infrastructure/hudco-approves-rs-270-bn-loan-for-peripheral-road-project/66984", [TR, RD], "Bengaluru"),
 E("dh_steel_flyover_2017", "Government formally scraps steel flyover (Deccan Herald, 2017)", "Deccan Herald", 2017, "news", False, "news",
   "The Rs 1,791 crore, 6.7-km steel flyover (Basaveshwara Circle-Hebbal), which needed about 800 trees cut, was dropped in March 2017 after citizen protests "
   "and formally scrapped by the cabinet; the contract had gone to L&T in 2016. Some reports give Rs 1,800 crore and 6.2 km. " + SUMMARY_NOTE,
   "Rs 1,791 crore; dropped March 2017", "Timeline: steel flyover.",
   "https://www.deccanherald.com/content/607176/government-formally-scraps-steel-flyover.html", [TR, RD], "Bengaluru"),
 E("tunnel_cabinet_reporting", "Tunnel road approvals: Rs 12,690 crore in principle (August 2024) and Rs 17,780 crore (May 2025) (Indian Infrastructure; The News Minute)",
   "Indian Infrastructure; The News Minute", 2025, "news", False, "news",
   "The cabinet approved the 18-km Hebbal-Silk Board twin tunnel in principle in August 2024 at Rs 12,690 crore and approved Rs 17,780 crore on 22 May 2025 "
   "(16.75 km); the tender estimate was Rs 17,698 crore and the lowest bids were 24-28% above it. " + SUMMARY_NOTE,
   "Rs 12,690 crore (2024) -> Rs 17,780 crore (2025)", "Timeline: tunnel road budget then and now.",
   "https://www.thenewsminute.com/karnataka/karnataka-cabinet-approves-rs-17780-cr-tunnel-project-in-bengaluru", [TR, RD], "Bengaluru"),
 E("ejipura_flyover_reporting", "The Ejipura (Koramangala) flyover: delays, debts and disputes (The News Minute; Deccan Herald; OneIndia)", "The News Minute; Deccan Herald; OneIndia",
   2025, "news", False, "news",
   "A 2.5-km elevated corridor awarded to Simplex for Rs 204 crore; work order 4 May 2017, deadline November 2019. The contract was ended and BSCPL appointed in "
   "November 2023, quoting about 44% above the estimate for the remaining work; about 60% was done by July 2025; the Deputy CM promised completion by June 2026. "
   "One report gives Rs 252 crore as the new total, not traced to its source. " + SUMMARY_NOTE,
   "Rs 204 crore; due Nov 2019; about 60% done Jul 2025", "Timeline: Ejipura flyover.",
   "https://www.thenewsminute.com/karnataka/delays-debt-disputes-inside-the-saga-of-bengalurus-ejipura-flyover", [TR, RD], "Bengaluru"),
 E("whitetopping_reporting", "White-topping of Bengaluru roads (The News Minute explainer; Deccan Herald 2025)", "The News Minute; Deccan Herald", 2025, "news", False, "news",
   "In 2016 the city chose to white-top 94.5 km at Rs 986.64 crore; phase 1 missed its deadline with about 15% done. In 2025 only 21.6 km (about 30%) of 143.68 km "
   "under white-topping was complete, and the government announced 500 km more at Rs 4,000 crore. " + SUMMARY_NOTE,
   "94.5 km for Rs 986.64 crore (2016); 21.6 of 143.68 km done (2025)", "Timeline: white-topping.",
   "https://www.thenewsminute.com/karnataka/why-white-topping-roads-bengaluru-riddled-problems-93374", [RD], "Bengaluru"),
 E("dh_tendersure_2018", "Rejigging TenderSURE project (Deccan Herald, 2018)", "Deccan Herald", 2018, "news", False, "news",
   "The first 25 TenderSURE roads (35 km) cost about Rs 10 crore a km, against Rs 2.5 crore for a normal city road; about 60% of the money goes to new underground "
   "utility lines. Later, 32 roads (about 59 km) were built under the Smart City mission for Rs 435 crore. " + SUMMARY_NOTE,
   "Rs 10 crore/km vs Rs 2.5 crore/km", "Timeline: TenderSURE.", "https://www.deccanherald.com/india/karnataka/bengaluru/rejigging-tendersure-project-711592.html",
   [RD], "Bengaluru"),
 E("orr_bus_lane_reporting", "Outer Ring Road bus priority lane: launched 2019, lost to metro works, being brought back (Deccan Herald; The Hans India)",
   "Deccan Herald; The Hans India", 2025, "news", False, "news",
   "The Silk Board-KR Puram bus lane opened in 2019 and cut bus travel time by about 15 minutes; it disappeared when metro construction took the road, and a "
   "redesigned lane is to return. " + SUMMARY_NOTE, "Bus trips about 15 minutes faster (2019)", "Timeline: ORR bus lane.",
   "https://www.deccanherald.com/india/karnataka/bengaluru/bus-priority-lanes-to-return-to-orr-tech-corridor-3625047", [TR], "Bengaluru"),
 E("ebus_pm_edrive_2026", "Centre flags delay in Bengaluru's 4,500 electric bus procurement; Rs 1,505 crore PM e-Drive incentives on hold (Swarajya, 2026)", "Swarajya", 2026,
   "news", False, "news", "The tender for 4,500 electric buses was completed in 2025 but BMTC had not issued work orders; the Ministry of Heavy Industries warned "
   "the buses could go to other states. Earlier, BMTC cancelled its FAME-II e-bus tender four times and lost FAME-I subsidy. " + SUMMARY_NOTE,
   "4,500 buses; Rs 1,505 crore incentives on hold", "Timeline: electric buses.",
   "https://swarajyamag.com/news-brief/centre-flags-delay-in-bengalurus-4500-electric-bus-procurement-rs-1505-crore-pm-e-drive-incentives-remain-on-hold", [TR, EN], "Bengaluru"),
 # water
 E("cauvery5_reporting", "Cauvery Stage V: approved 2014, commissioned 2024 (ThePrint; Deccan Herald)", "ThePrint; Deccan Herald", 2024, "news", False, "news",
   "Approved in 2014 for 775 MLD to the 110 villages; most reports put the cost at about Rs 5,550 crore (others Rs 4,336 crore awarded, Rs 5,052 crore in the 2017 "
   "DPR). Earlier targets were 2022, then March 2023 and May 2024; it was launched in October 2024. Covid labour shortages and the 2021-22 rains were blamed. "
   + SUMMARY_NOTE, "Rs 5,550 crore; due 2022; done Oct 2024", "Timeline: Cauvery Stage V.",
   "https://theprint.in/india/project-to-provide-cauvery-water-to-bengalurus-peripheral-areas-launched/2314754", [W], "Bengaluru"),
 E("cag_yettinahole_2025", "Performance audit of the Yettinahole integrated drinking water project, chapter II (CAG of India, 2025)", "Comptroller and Auditor General of India",
   2025, "report", False, "descriptive",
   "The approved estimate was revised from Rs 8,323.50 crore (July 2012) to Rs 12,912.36 crore (February 2014) and Rs 23,251.66 crore (January 2023), mostly from "
   "changes in scope, design and alignment and dearer land. The first DPRs set no completion date; the project was still in progress in December 2024. "
   "Read from a search summary of the audit.", "Rs 8,323.50 -> 23,251.66 crore", "Timeline: Yettinahole.",
   "https://cag.gov.in/uploads/download_audit_report/2025/6.-Chapter-II---Planning-and-Financial-Management-069c3d2da1892f3.81971865.pdf", [W, MF], "Karnataka"),
 E("yettinahole_deadlines", "Yettinahole deadlines: December 2023 (Lok Sabha reply) and end of 2027 (Legislative Council, The News Minute 2026)", "The News Minute; Lok Sabha", 2026,
   "news", False, "news", "An earlier official target was December 2023; in 2026 the government told the Legislative Council the project would be finished by the "
   "end of 2027. About Rs 17,147 crore of Rs 23,251.66 crore had been spent (Deccan Herald). " + SUMMARY_NOTE, "Due 2023; now end-2027",
   "Timeline: Yettinahole deadlines.", "https://www.thenewsminute.com/karnataka/yettinahole-project-delay-draws-sharp-criticism-in-karnataka-legislative-council", [W], "Karnataka"),
 E("kc_valley_reporting", "KC Valley: started 2016, inaugurated June 2018, still short of 440 MLD (The South First; Deccan Herald)", "The South First; Deccan Herald", 2025,
   "news", False, "news", "The Rs 1,280 crore project began in 2016 and should have been finished by 15 August 2017; it was dedicated on 7 June 2018. It was built "
   "for 440 MLD, but in 2025 the Chief Minister said only 290 MLD is supplied. Costs of Rs 1,270 and 1,342 crore also appear. " + SUMMARY_NOTE,
   "Rs 1,280 crore; due Aug 2017; done Jun 2018; 290 of 440 MLD", "Timeline: KC Valley.",
   "https://thesouthfirst.com/karnataka/ground-report-ambitious-irrigation-project-turns-fountain-of-woes-for-kolar-farmers/", [W, "wastewater_reuse"], "Kolar"),
 E("mekedatu_status", "Mekedatu balancing reservoir and drinking water project: status (Ministry of Jal Shakti, PIB 2021; Deccan Herald 2026)", "Ministry of Jal Shakti; Deccan Herald",
   2026, "policy_document", False, "descriptive", "The Central Water Commission gave in-principle clearance to prepare a DPR in October 2018; Karnataka sent the DPR in "
   "January 2019; it has not been cleared, Tamil Nadu objects, and the CWC returned it for revision. Cost not found in the summaries. " + SUMMARY_NOTE,
   "DPR sent Jan 2019; returned", "Timeline: Mekedatu.", "https://pib.gov.in/PressReleasePage.aspx?PRID=1736883", [W], "Karnataka"),
 # floods and lakes
 E("bellandur_reporting", "Bellandur lake rejuvenation: deadlines from 2022 to March 2026 (Deccan Herald; Swarajya; The South First)", "Deccan Herald; Swarajya; The South First",
   2025, "news", False, "news", "Work started in December 2020 with an August 2022 deadline; moved to December 2024, then March 2026. Desilting stopped for months "
   "over money; the government promised Rs 80 crore. Cost figures differ (Rs 100.3 crore for the project; about Rs 665 crore for Bellandur and Varthur together). "
   + SUMMARY_NOTE, "Due Aug 2022; then Dec 2024; then Mar 2026", "Timeline: Bellandur lake.",
   "https://www.deccanherald.com/india/karnataka/bengaluru/bengaluru-new-deadline-for-bellandur-lake-rejuvenation-set-to-march-2026-3800294", ["groundwater_lakes", FL], "Bengaluru"),
 E("swd_remodelling_reporting", "Storm-water drain remodelling: Rs 1,500 crore for 158 km (Deccan Herald, 2022-23)", "Deccan Herald", 2023, "news", False, "news",
   "In 2022 the Chief Minister promised Rs 1,500 crore to remodel 158 km of drains, mostly on the edge of the city, out of Rs 4,670 crore needed; the estimated "
   "cost of remodelling had tripled. A later report says 39% of the wall work was done and the three-year deadline was missed; encroachments slow the work. "
   + SUMMARY_NOTE, "Rs 1,500 crore for 158 km; Rs 4,670 crore needed", "Timeline: storm drains.",
   "https://www.deccanherald.com/india/karnataka/bengaluru/cost-of-remodelling-bengalurus-drains-jumps-three-times-1065065.html", [FL], "Bengaluru"),
 # waste
 E("bs_bidadi_2020", "KPCL to set up waste-to-energy plant at Rs 260 crore in Bengaluru (Business Standard, October 2020)", "Business Standard", 2020, "news", False, "news",
   "KPCL and the city were to share the Rs 260 crore cost equally; the foundation was laid in December 2020 and the plant was to come up within two years. "
   + SUMMARY_NOTE, "Rs 260 crore; due in about two years", "Timeline: Bidadi waste-to-energy plant.",
   "https://business-standard.com/article/current-affairs/kpcl-to-set-up-waste-to-energy-plant-at-rs-260-crore-in-bengaluru-120100901511_1.html", [SW, EN], "Bengaluru"),
 E("dh_mandur_saga_2025", "The saga of clearing legacy waste (Deccan Herald, 2025)", "Deccan Herald", 2025, "news", False, "news",
   "Biomining of the Mandur landfill was first announced in 2016 (the city then wanted a golf course on the land); the work began only in 2022, and a second phase "
   "is under way. Cost figures of Rs 89, 90 and 95 crore appear in different reports. " + SUMMARY_NOTE, "First announced 2016; began 2022",
   "Timeline: Mandur clean-up.", "https://www.deccanherald.com/india/karnataka/bengaluru/the-saga-of-clearing-legacy-waste-3427081", [SW], "Bengaluru"),
 # energy
 E("yelahanka_ccpp_reporting", "Yelahanka 370 MW gas power plant: foundation 2016, due 2018, opened 2024 (Deccan Herald; BusinessWorld)", "Deccan Herald; BusinessWorld", 2024,
   "news", False, "news", "Foundation stone laid in 2016 with completion due in May 2018; it missed several deadlines (April 2019, September 2023), partly over gas "
   "prices with GAIL, and was commissioned on 24 September 2024. A 2019 report put the cost at Rs 1,570 crore, the latest at Rs 2,500 crore (BHEL's EPC order "
   "alone was about Rs 1,202 crore). " + SUMMARY_NOTE, "Due 2018; done 2024; Rs 1,570 (2019) -> 2,500 crore", "Timeline: Yelahanka gas plant.",
   "https://businessworld.in/article/karnataka%E2%80%99s-first-gas-based-power-plant-yelahanka-ccpp-to-be-commissioned-on-24-september-534064", [EN], "Bengaluru"),
 E("mercom_surya_ghar_2026", "PM Surya Ghar rooftop solar reaches 2.4 million homes, 24% of target (Mercom, 2026)", "Mercom India", 2026, "news", False, "news",
   "The national scheme, launched in February 2024, aims at one crore rooftop systems by 2026-27; about 24% of the target was installed by early 2026. " + SUMMARY_NOTE,
   "1 crore homes by 2026-27; 24% done", "Timeline: rooftop solar target.",
   "https://mercomindia.com/pm-surya-ghar-rooftop-solar-reaches-2-4-million-homes-hits-24-of-target", [EN], "India"),
 # food
 E("tnm_indira_300_2023", "BBMP seeks Rs 300 crore for revival of Indira Canteens in Bengaluru (The News Minute, 2023)", "The News Minute", 2023, "news", False, "news",
   "The first canteen opened in Jayanagar on 16 August 2017; the network grew to 198. The government gave Rs 100 crore in 2017-18 and Rs 145 crore in 2018-19, "
   "but only Rs 60 crore of city money in 2022-23; mobile canteens shut. In 2023 the city sought Rs 300 crore to revive them. " + SUMMARY_NOTE,
   "Rs 100 crore (2017-18); Rs 300 crore sought (2023)", "Timeline: Indira canteens.",
   "https://www.thenewsminute.com/karnataka/bbmp-seeks-rs-300-crore-revival-indira-canteens-bengaluru-177860", [FS], "Bengaluru"),
 # housing and buildings
 E("one_lakh_housing_reporting", "Chief Minister's one lakh housing scheme for Bengaluru (Deccan Herald 2018; LiveLaw 2026)", "Deccan Herald; LiveLaw", 2026, "news", False, "news",
   "Announced in the 2017-18 budget (some reports say 2016) to build one lakh flats for low-income urban households in Bengaluru Urban; land shortage forced a redesign into "
   "G+14 towers; the High Court criticised the state for not finishing and ordered a refund to a buyer. " + SUMMARY_NOTE, "One lakh flats promised (2017)",
   "Timeline: one lakh housing.", "https://www.livelaw.in/high-court/karnataka-high-court/karnataka-high-court-raps-state-delayed-1lakh-bengaluru-housing-project-orders-refund-545483",
   [HO], "Bengaluru"),
 E("cm_ejipura_ews", "Ejipura EWS quarters: two decades on, still waiting for a home (Citizen Matters)", "Citizen Matters", 2023, "news", False, "news",
   "BBMP signed with Maverick Holdings in 2012: 1,512 homes for low-income families on 8 of 15.64 acres, the rest commercial. Over 900 families were evicted in January 2013; "
   "building began in 2017 and stopped in March 2020; only 141 flats exist. Year of the article to verify. " + SUMMARY_NOTE, "141 of 1,512 flats",
   "Timeline: Ejipura housing.", "https://citizenmatters.in/status-of-ews-ejipura-quarters-construction-bbmp-maverick-ppp/", [HO], "Bengaluru"),
 E("dh_akrama_sakrama_2017", "Apex court stays Akrama-Sakrama (Deccan Herald, January 2017)", "Deccan Herald", 2017, "news", False, "news",
   "The scheme to regularise building violations for a fee, made law in 2013, was stayed by the Supreme Court in January 2017; no applications may be processed "
   "until the appeal is heard. " + SUMMARY_NOTE, "Law 2013; stayed 2017", "Timeline: Akrama-Sakrama.",
   "https://www.deccanherald.com/india/apex-court-stays-akrama-sakrama-1986171", [HO, GOV], "Bengaluru"),
 # governance
 E("gba_polls_reporting", "Bengaluru civic polls: council lapsed September 2020; Supreme Court deadlines June 2026, then 31 December 2026 (Deccan Herald; Free Press Journal)",
   "Deccan Herald; Free Press Journal", 2026, "news", False, "news",
   "The BBMP council's term ended on 10 September 2020 and no election has been held since. The city was split into five corporations (369 wards) under the "
   "Greater Bengaluru Authority in September 2025. The Supreme Court set 30 June 2026 for the polls, then extended it to December 2026 (31 December). "
   + SUMMARY_NOTE, "Due Sep 2020; now by 31 Dec 2026", "Timeline: civic elections.",
   "https://www.deccanherald.com/india/karnataka/bengaluru/supreme-court-tells-karnataka-govt-to-complete-civic-polls-in-greater-bengaluru-authority-area-by-june-30-3859306",
   [GOV], "Bengaluru"),
 E("rmp_reporting", "Bengaluru's master plan: RMP 2031 draft (2017) withdrawn in 2020; RMP 2041 tenders from 2025 (The News Minute; Deccan Herald)", "The News Minute; Deccan Herald",
   2025, "news", False, "news", "The BDA published the draft Revised Master Plan 2031 in November 2017; the state withdrew it in July 2020, so plans are still "
   "approved under the 2015 plan. Tenders for RMP 2041 drew no bidders at first; the BDA is selecting an agency again, with less area after the GBA took planning "
   "powers. " + SUMMARY_NOTE, "Draft 2017; withdrawn 2020", "Timeline: master plan.",
   "https://www.deccanherald.com/india/karnataka/bengaluru/after-decades-delay-bengalurus-bda-floats-tender-for-new-city-master-plan-3691783", [GOV, "built_environment"], "Bengaluru"),
]

# Projects. Sectors: water, floods_lakes, waste, energy, transport, food, housing_buildings, governance.
# Statuses: done, ongoing (on track or no deadline passed), delayed (past its first deadline, still being built), stalled (stopped, not formally dropped),
#           revived (stopped or shrunk, then brought back), shelved (dropped by the government), failed (did not deliver what it promised).
# Related cases in the library (registry/cases.json); kept apart from `sources`, which are evidence ids only.
CASE_IDS = {"bellandur_lake", "mandur_landfill", "tender_sure", "bengaluru_orr_bus_lane", "bengaluru_cmp_2020", "indira_canteens", "ejipura_eviction",
            "bengaluru_cauvery_5", "namma_metro", "bangalore_metro_ph1_2", "kc_valley_reuse", "bengaluru_bidadi_wte", "bengaluru_rajakaluve"}


def P(id, name, sector, agency, announced_year, budget_cr_then, first_deadline, status, current_deadline, cost_cr_now, what_happened, sources,
      completed_year=None, stopped_year=None, announced_note="", talked_since="", to_find=(), not_applicable=(), notes=""):
    return dict(id=id, name=name, sector=sector, agency=agency, announced_year=announced_year, announced_note=announced_note, talked_since=talked_since,
                budget_cr_then=budget_cr_then, first_deadline=first_deadline, status=status, current_deadline=current_deadline, completed_year=completed_year,
                stopped_year=stopped_year, cost_cr_now=cost_cr_now, what_happened=what_happened, sources=[x for x in sources if x not in CASE_IDS], cases=[x for x in sources if x in CASE_IDS], to_find=list(to_find),
                not_applicable=list(not_applicable), notes=notes)


RAW = [
 # water
 P("cauvery_stage_5", "Cauvery water, Stage V (775 MLD for the 110 villages)", "water", "BWSSB (JICA loan)", 2014, 5550, 2022, "done", None, None,
   "Approved in 2014 and due by 2022; the water was switched on in October 2024, but many homes in the villages are still not connected.",
   ["cauvery5_reporting", "promise_of_cauvery_stage_v", "bengaluru_cauvery_5"], completed_year=2024, to_find=["cost_cr_now"],
   notes="Rs 5,550 crore is the figure most reports give (others: Rs 4,336 crore awarded, Rs 5,052 crore in the 2017 DPR). The 2022 target is the earliest found in "
         "news; check the JICA loan papers for the original date."),
 P("cauvery_stage_6", "Cauvery water, Stage VI (500 MLD more)", "water", "BWSSB", 2026, 6939, None, "ongoing", None, 6939,
   "Cleared by the state cabinet in 2026 at Rs 6,939 crore; the detailed project report is ready and no finish date has been published.",
   ["dh_cauvery6_cabinet"], to_find=["first_deadline", "current_deadline"]),
 P("water_resilience_wb", "Bengaluru Water Resilience Programme (World Bank)", "water", "GBA, BWSSB (World Bank loan)", 2025, None, 2031, "ongoing", None, None,
   "A USD 426 million World Bank loan approved in June 2025 for pipes, meters, storm drains and lakes; drain works began in 2026.",
   ["wb_kwsrp_2025", "wb_kwsrp_pid"], to_find=["budget_cr_then", "cost_cr_now", "current_deadline"],
   notes="USD 426 million loan plus USD 180 million from the government (not converted to crore here). The 2031 end date is the one in the library's project list; "
         "to verify against the programme document."),
 P("yettinahole", "Yettinahole drinking water project (to Kolar, Chikkaballapur and Bengaluru Rural)", "water", "Visvesvaraya Jala Nigam (state)", 2012, 8323.5, 2023, "delayed", 2027,
   23251.66, "The estimate nearly tripled in ten years; the CAG found no completion date in the first plans, and the state now says end-2027.",
   ["cag_yettinahole_2025", "yettinahole_deadlines"],
   notes="A regional scheme that feeds districts around the city rather than the city itself. The 2023 deadline is from a Lok Sabha reply; the CAG says the first DPRs "
         "set no date. Larger figures (Rs 25,151 and about 30,000 crore) appear in some reports but are not official revisions."),
 P("kc_valley", "KC Valley: treated Bengaluru sewage to Kolar's tanks", "water", "Minor Irrigation Department", 2016, 1280, 2017, "done", None, None,
   "Finished a year late in 2018; tanks and wells around Kolar filled up, but it sends about 290 of the 440 MLD it was built for, and water quality is disputed.",
   ["kc_valley_reporting", "dh_kc_hn_valley", "mongabay_kc_2023", "kc_valley_reuse"], completed_year=2018, to_find=["cost_cr_now"],
   notes="Other cost figures: Rs 1,270 and Rs 1,342 crore. A second phase (Rs 455 crore) was approved later."),
 P("mekedatu", "Mekedatu reservoir and drinking water project", "water", "Cauvery Neeravari Nigam (state)", 2019, None, None, "stalled", None, None,
   "The project report went to the Central Water Commission in January 2019; Tamil Nadu objects and the Commission sent it back for revision.",
   ["mekedatu_status"], announced_note="Year the project report was submitted.", to_find=["budget_cr_then", "cost_cr_now"], not_applicable=["first_deadline", "current_deadline"]),
 # floods and lakes
 P("bellandur_lake", "Bellandur lake clean-up (desilting and de-weeding)", "floods_lakes", "BDA", 2020, None, 2022, "delayed", 2026, None,
   "Started in December 2020 for August 2022; the deadline moved to December 2024 and then March 2026, and work stopped for months for lack of money.",
   ["bellandur_reporting", "bellandur_lake"], to_find=["budget_cr_then", "cost_cr_now"],
   notes="Whether the March 2026 deadline was met was not found; the delay is counted to today. The NGT had earlier ordered the clean-up done by 2020."),
 P("swd_remodelling", "Remodelling the storm-water drains (158 km)", "floods_lakes", "BBMP / GBA", 2022, 1500, 2025, "delayed", None, None,
   "Rs 1,500 crore promised after the 2022 floods for 158 km of drains, out of Rs 4,670 crore needed; the three-year deadline was missed and encroachments slow the work.",
   ["swd_remodelling_reporting", "iisc_flood_sensors", "cag_2021_stormwater", "bengaluru_rajakaluve"], to_find=["current_deadline", "cost_cr_now"],
   notes="First deadline = 2022 + the three years reported; to verify against the sanction order."),
 # waste
 P("mandur_cleanup", "Clearing the Mandur landfill (biomining 20 lakh tonnes)", "waste", "BBMP / BSWML", 2016, None, None, "ongoing", None, 95,
   "Dumping at Mandur ended after protests in 2014; clearing the old waste was announced in 2016 but began only in 2022, at about Rs 95 crore.",
   ["dh_mandur_saga_2025", "dh_mandur_biomining", "mandur_landfill"], to_find=["budget_cr_then", "first_deadline", "current_deadline"],
   notes="Other reports give Rs 89 and Rs 90 crore."),
 P("bidadi_wte", "Bidadi waste-to-energy plant (11.5 MW)", "waste", "KPCL and BBMP / GBA", 2020, 260, 2022, "done", None, 314.74,
   "Due in two years from December 2020; it started in June 2024 and has burnt 1.68 lakh tonnes of dry rejects, costing about a fifth more.",
   ["bs_bidadi_2020", "dh_bidadi_wte", "bidadi_wte_cost", "bengaluru_bidadi_wte"], completed_year=2024),
 P("gba_biogas", "Biogas from the city's wet waste", "waste", "GBA / BSWML", 2026, None, None, "ongoing", None, None,
   "Plans for biogas from up to 3,000 tonnes a day of wet waste; land of 2-3 acres a corporation is still being found.",
   ["dh_gba_biogas_2026"], to_find=["budget_cr_then", "cost_cr_now", "first_deadline", "current_deadline"]),
 # energy
 P("yelahanka_gas_plant", "Yelahanka 370 MW gas power plant", "energy", "KPCL", 2016, 1570, 2018, "done", None, 2500,
   "Due in May 2018; it missed several dates, partly over the gas price, and opened in September 2024.",
   ["yelahanka_ccpp_reporting"], completed_year=2024, announced_note="Foundation stone.",
   notes="The budget 'then' is the earliest figure found (a 2019 report), not the 2016 estimate, which is still to find. BHEL's EPC order alone was about Rs 1,202 crore."),
 P("rooftop_solar", "Rooftop solar under PM Surya Ghar (BESCOM area)", "energy", "BESCOM (national scheme)", 2024, None, 2027, "ongoing", None, None,
   "About 22,219 rooftop systems (460 MWp) in Bengaluru by April 2026, but only about 7% of 75,000 applications became installations.",
   ["bescom_solar_2026", "mercom_surya_ghar_2026"], to_find=["current_deadline"], not_applicable=["budget_cr_then", "cost_cr_now"],
   notes="The 2027 date is the national target (one crore homes by 2026-27); no Bengaluru target was found."),
 # transport
 P("metro_phase_1", "Namma Metro Phase 1 (Purple and Green lines, 42 km)", "transport", "BMRCL", 2006, 6395, 2011, "done", None, 14133.11,
   "Opened in full in 2017, six years late, at more than twice the first budget; land alone cost Rs 6,603 crore more, and riders were about half of forecast.",
   ["dh_metro_ph1_2017", "dh_metro_ph2_delays_2024", "cag_metro_7_2026", "bangalore_metro_ph1_2"], completed_year=2017,
   notes="First deadline = 2017 opening minus the six-year delay the report gives. To verify all figures against CAG Report 7 of 2026."),
 P("metro_phase_2", "Namma Metro Phase 2 (Yellow and Pink lines, extensions)", "transport", "BMRCL", 2014, 26405.14, 2020, "delayed", 2027, 40425,
   "Promised for 2020; the Yellow Line opened in August 2025 and the Pink Line is due in 2026-27, with the cost up by half.",
   ["dh_metro_ph2_cabinet_2025", "dh_metro_mess_2025", "dh_metro_ph2_delays_2024", "cag_metro_7_2026"],
   notes="Another revision gives Rs 40,614.27 crore. 2027 is when the last Phase 2 line (Pink) is expected."),
 P("metro_phase_2ab", "Namma Metro Phase 2A and 2B: Blue Line to the airport", "transport", "BMRCL", 2021, 14788, 2025, "delayed", 2027, None,
   "Approved in 2021 for 2025; the Silk Board-KR Puram part is expected in 2027 and the airport line by December 2027.",
   ["swarajya_ph2ab_2021", "tnm_airport_metro_2025", "oneindia_blue_2027"], to_find=["cost_cr_now"],
   notes="Another report gives Rs 15,131 crore for the budget."),
 P("metro_phase_3", "Namma Metro Phase 3 (Orange Line, 44.65 km)", "transport", "BMRCL", 2024, 15611, 2029, "delayed", 2031, None,
   "Approved by the Union Cabinet in August 2024 for 2029; now May 2031 after disputes over the project's structure, at about 5% more.",
   ["pib_metro_ph3_2024", "dh_metro_ph3_2031"], to_find=["cost_cr_now"]),
 P("metro_phase_3a", "Namma Metro Phase 3A: Red Line, Hebbal to Sarjapur", "transport", "BMRCL", 2024, 28405, 2031, "delayed", 2033, 25999,
   "Cleared by the state in 2024; a cheaper revised plan (Rs 25,999 crore) still waits for the Centre, and the opening has slipped to 2033.",
   ["dh_metro_ph3a_2024", "oneindia_ph3a_2033"]),
 P("suburban_rail", "Bengaluru Suburban Railway (148 km)", "transport", "K-RIDE", 2020, 15767, 2026, "delayed", 2030, None,
   "Talked about since the early 1980s and approved in 2020 for 2026; now due in stages from December 2028 to March 2030.",
   ["mrt_suburban_2030", "dh_suburban_long_halt"], talked_since="early 1980s", to_find=["cost_cr_now"],
   notes="Some reports give December 2025 as the first deadline."),
 P("prr_bbc", "Peripheral Ring Road, renamed Bengaluru Business Corridor", "transport", "BDA", 2007, None, None, "revived", None, 27000,
   "Land notified in 2007 but only about 3 acres taken by 2021; after failed tenders it was renamed, funded by a Rs 27,000 crore HUDCO loan and re-approved at 117 km in 2025.",
   ["prr_bbc_reporting"], announced_note="Preliminary land notification (April 2007).", to_find=["budget_cr_then", "first_deadline", "current_deadline"],
   notes="'Cost now' is the HUDCO loan (Rs 21,000 crore land, Rs 6,000 crore road), not a full project cost."),
 P("steel_flyover", "Steel flyover, Basaveshwara Circle to Hebbal (6.7 km)", "transport", "BDA", 2016, 1791, None, "shelved", None, None,
   "Dropped in March 2017, a year after it was approved, after citizens protested the cost and the 800 trees it would cut.",
   ["dh_steel_flyover_2017"], stopped_year=2017, to_find=["first_deadline"], not_applicable=["cost_cr_now"],
   notes="Year of approval (2016, contract to L&T) to verify."),
 P("tunnel_road", "North-south tunnel road, Hebbal to Silk Board", "transport", "GBA / B-SMILE", 2024, 12690, 2026, "delayed", 2030, 17780,
   "Approved in principle in 2024 at Rs 12,690 crore; the cost was raised to Rs 17,780 crore in 2025, bids came in higher still, and the target moved from October 2026 to 2030.",
   ["tunnel_cabinet_reporting", "tunnel_road_reporting"]),
 P("ejipura_flyover", "Ejipura-Koramangala elevated corridor (2.5 km)", "transport", "BBMP / GBA", 2017, 204, 2019, "delayed", 2026, None,
   "Due in November 2019; the first contractor was dropped, the rest re-tendered at about 44% above estimate, and it was about 60% built in mid-2025.",
   ["ejipura_flyover_reporting"], to_find=["cost_cr_now"],
   notes="June 2026 was the latest promised date; it has passed, so the delay is counted to today. One report's Rs 252 crore total is not yet traced."),
 P("white_topping", "White-topping (concrete) of main roads", "transport", "BBMP / GBA", 2016, 986.64, None, "ongoing", None, None,
   "94.5 km were planned in 2016; by 2025 only about 30% of the roads then under work were done, and 500 km more were announced at Rs 4,000 crore.",
   ["whitetopping_reporting"], to_find=["first_deadline", "current_deadline", "cost_cr_now"]),
 P("tendersure", "TenderSURE footpath-and-utility streets", "transport", "BBMP; Smart City", 2011, None, None, "ongoing", None, None,
   "Good streets were built at about Rs 10 crore a km, four times a normal road; the model has spread slowly.",
   ["dh_tendersure_2018", "tender_sure"], to_find=["budget_cr_then", "cost_cr_now"], not_applicable=["first_deadline", "current_deadline"],
   notes="Start year from the library's case record (2011-); to verify."),
 P("orr_bus_lane", "Outer Ring Road bus priority lane", "transport", "BBMP, BMTC, traffic police", 2019, None, None, "revived", None, None,
   "Opened in 2019 and cut bus trips by about 15 minutes; it vanished under metro works and a redesigned lane is being brought back.",
   ["orr_bus_lane_reporting", "bengaluru_orr_bus_lane"], to_find=["budget_cr_then", "cost_cr_now"], not_applicable=["first_deadline", "current_deadline"]),
 P("electric_buses", "4,500 electric buses for BMTC (PM e-Drive)", "transport", "BMTC (central scheme)", 2025, None, None, "delayed", None, None,
   "The tender was done in 2025 but work orders were not issued, so Rs 1,505 crore of central incentives are on hold; earlier e-bus tenders were cancelled four times.",
   ["ebus_pm_edrive_2026"], to_find=["budget_cr_then", "cost_cr_now", "first_deadline", "current_deadline"]),
 P("mobility_plan_2020", "Comprehensive Mobility Plan 2020 (73% of trips by public transport by 2035)", "transport", "DULT", 2020, None, 2035, "revived", None, None,
   "Six years on, experts say only 20-30% of its aims were met; it is being redone with the new master plan.",
   ["dult_cmp_2020", "print_cmp_review_2026", "bengaluru_cmp_2020"], to_find=["current_deadline"], not_applicable=["budget_cr_then", "cost_cr_now"]),
 # food
 P("indira_canteens", "Indira Canteens (cheap meals)", "food", "BBMP / GBA", 2017, 100, None, "revived", None, None,
   "198 canteens opened from August 2017; money dried up and mobile canteens closed; revived from 2023, with quality complaints in 2026.",
   ["tnm_indira_300_2023", "indira_canteens"], to_find=["cost_cr_now"], not_applicable=["first_deadline", "current_deadline"],
   notes="Budget 'then' is the 2017-18 state allocation (Rs 100 crore a year); Rs 145 crore in 2018-19; Rs 300 crore sought in 2023."),
 P("school_eggs", "An egg with school meals, six days a week", "food", "Education Department; Azim Premji Foundation", 2024, 1500, None, "ongoing", None, None,
   "Eggs in seven northern districts from 2021 and statewide from 2024; the Foundation pays for four days for three years, and an audit found most schools visited not following the rules.",
   ["udayavani_eggs_2024", "dh_preprimary_eggs_2025", "apf_egg_audit_2025", "deb6_fortification"], to_find=["cost_cr_now"],
   not_applicable=["first_deadline", "current_deadline"],
   notes="Budget 'then' is the Foundation's Rs 1,500 crore for about three years, not the state's share."),
 # housing and buildings
 P("one_lakh_housing", "Chief Minister's one lakh homes for Bengaluru", "housing_buildings", "Rajiv Gandhi Housing Corporation", 2017, None, None, "delayed", None, None,
   "Promised in 2017 for the urban poor; land shortages forced tall towers instead, and in 2026 the High Court rapped the state for delays.",
   ["one_lakh_housing_reporting"], to_find=["budget_cr_then", "cost_cr_now", "first_deadline", "current_deadline"]),
 P("ejipura_ews", "Ejipura homes for low-income families (EWS quarters, 1,512 flats)", "housing_buildings", "BBMP with Maverick Holdings", 2012, None, None, "stalled", None, None,
   "Over 900 families were evicted in 2013; building stopped in 2020 and only 141 of 1,512 flats stand.",
   ["cm_ejipura_ews", "ejipura_eviction"], stopped_year=2020, to_find=["first_deadline"], not_applicable=["budget_cr_then", "cost_cr_now", "current_deadline"],
   notes="A public-private deal: the builder got land for commercial use instead of payment."),
 P("akrama_sakrama", "Akrama-Sakrama: regularising building violations for a fee", "housing_buildings", "State Urban Development Department", 2013, None, None, "stalled", None, None,
   "Made law in 2013 and stayed by the Supreme Court in January 2017; it has been stuck in court since.",
   ["dh_akrama_sakrama_2017"], stopped_year=2017, not_applicable=["budget_cr_then", "cost_cr_now", "first_deadline", "current_deadline"]),
 # governance
 P("civic_elections", "Elections to the city council", "governance", "State Election Commission; state government", 2015, None, 2020, "delayed", 2026, None,
   "The council's term ended in September 2020 and no election has been held since; the Supreme Court has now set 31 December 2026.",
   ["gba_polls_reporting"], announced_note="Year the last council was elected: its five-year term ended in September 2020 (derived).",
   not_applicable=["budget_cr_then", "cost_cr_now"]),
 P("gba_split", "Greater Bengaluru Authority and five city corporations", "governance", "State government", 2024, None, None, "done", None, None,
   "The BBMP was replaced by five corporations (369 wards) under the Greater Bengaluru Authority in September 2025, still with no elected councillors.",
   ["gba_polls_reporting"], completed_year=2025, announced_note="Greater Bengaluru governance law (year to verify).",
   not_applicable=["budget_cr_then", "cost_cr_now", "first_deadline", "current_deadline"]),
 P("master_plan", "City master plan (RMP 2031, now RMP 2041)", "governance", "BDA", 2017, None, None, "revived", None, None,
   "The 2031 draft was withdrawn in 2020, so the city still runs on the 2015 plan; work on a 2041 plan restarted in 2025.",
   ["rmp_reporting"], to_find=["first_deadline", "current_deadline"], not_applicable=["budget_cr_then", "cost_cr_now"]),
]


def _complete(p):
    """Store the derived numbers next to the raw ones (engine/timeline.py recomputes and checks them)."""
    y = int(AS_OF[:4])
    return dict(p, **{k: v for k, v in derive(p, y).items() if k in ("delay_years", "overrun_pct")})


TIMELINE = dict(
    as_of=AS_OF, batch=BATCH,
    about="Bengaluru's big projects and schemes, planned against actual: when each was announced, its budget then, its first deadline, and where it stands now.",
    rules=["Budgets and costs are rupees crore of the day, not adjusted for inflation.",
           "Delay = year finished (or the current deadline, or this year if that has passed or none is set) minus the first deadline, in whole years.",
           "Cost overrun = cost now / budget then - 1, only when both are known.",
           "Empty values are listed under to_find (not yet found) or not_applicable."],
    sectors=dict(water="Water", floods_lakes="Floods and lakes", waste="Waste", energy="Energy", transport="Transport", food="Food",
                 housing_buildings="Housing and buildings", governance="Governance"),
    projects=[_complete(p) for p in RAW])

EXTRA_FILES = {"cities/bengaluru/data/projects_timeline.json": TIMELINE}

METHODS = [
 dict(M("project_timeline", "Project timeline: planned against actual (delay and cost overrun)", "systems", "model", "This project; reference-class view of project delivery",
        "Delay = finish (or current deadline, or today) - first deadline; overrun = cost now / budget then - 1; median delay of late projects",
        [GOV, MF, TR, W], twin="in_twin"), batch=BATCH),
]
