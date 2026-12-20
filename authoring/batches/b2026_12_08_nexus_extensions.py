"""Batch 2026-12-08: the city's hinterland, energy from waste, dairy, a drought stress test and who pays for water.

These feed engine/nexus.py and the 2050 pathway (engine/pathway.py):
  hinterland  farms that grow the city's food: groundwater pumped and its power, alternate wetting and drying of rice,
              solar farm pumps, treated city sewage sent to farm tanks (KC and HN Valley), agrivoltaics
  bioenergy   wet waste to biogas (bio-CNG) or compost, energy from sewage sludge
  dairy       milk the city drinks, the herd behind it, dung to biogas (One Health framing)
  stress      a drought year like 2024, and the price of water bought from tankers

Every value is sourced, derived (working shown) or an assumption with a tested range. Values marked "to verify" in the
notes come from a secondary copy of the source and should be checked against the original before publication.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from methods import M
from contexts import ctx

BATCH = "2026-12-08-nexus-extensions"


def E(id, title, authors, year, typ, pr, grade, kp, numbers, use, url, topics, place):
    return dict(id=id, title=title, authors=authors, year=year, type=typ, peer_reviewed=pr, evidence_grade=grade, key_points=kp, numbers=numbers,
                use_note=use, url=url, topics=topics, place=place, batch=BATCH)


EVIDENCE = [
 E("carrijo2017_awd", "Rice yields and water use under alternate wetting and drying irrigation: a meta-analysis", "Carrijo DR, Lundy ME, Linquist BA", 2017,
   "paper", True, "quasi_experimental", "Mild alternate wetting and drying (AWD) cut irrigation water use by 23.4% against continuous flooding; yields held under mild "
   "AWD but fell under severe drying, depending on soil.", "Water use -23.4% (mild AWD)", "Water saved by AWD on rice farms.",
   "https://pure.psu.edu/en/publications/rice-yields-and-water-use-under-alternate-wetting-and-drying-irri/", ["food_security", "groundwater_lakes"], "Global"),
 E("jiang2019_awd_ghg", "Water management to mitigate the global warming potential of rice systems: a global meta-analysis", "Jiang Y, Carrijo D, Huang S, et al.", 2019,
   "paper", True, "quasi_experimental", "Non-continuous flooding cut paddy methane by 53% but raised nitrous oxide by 105%; the methane cut grows with the number and "
   "severity of drying events. A 2025 review of 11 meta-analyses finds at least 50% less methane when done properly.", "CH4 -53%; N2O +105%",
   "Methane cut by AWD.", "https://pure.psu.edu/en/publications/water-management-to-mitigate-the-global-warming-potential-of-rice/", ["food_security", "climate_risk"], "Global"),
 E("dh_500mld_2024", "Bengaluru falling short by 500 MLD water: CM (Deccan Herald, March 2024)", "Deccan Herald", 2024, "news", False, "news",
   "In the 2024 drought the city was short of about 500 MLD against a need of 2,600 MLD: 1,470 MLD came from the Cauvery and 650 MLD from borewells. "
   "About 6,900 of 14,000 borewells had dried up. Cauvery drinking water was held.", "Shortfall 500 MLD; 6,900 of 14,000 borewells dry; Cauvery 1,470 MLD",
   "Drought-year stress test.", "https://www.deccanherald.com/india/karnataka/bengaluru/bengaluru-falling-short-by-500-mld-water-cm-2942294",
   ["water_supply", "groundwater_lakes", "climate_risk"], "Bengaluru"),
 E("dh_tanker_cap_2024", "Bengaluru water crisis: government caps water tanker prices (Deccan Herald, March 2024)", "Deccan Herald", 2024, "news", False, "news",
   "District administration capped a 6,000-litre tanker at Rs 600 within 5 km and Rs 750 within 5-10 km; a 12,000-litre tanker at Rs 1,000 and Rs 1,200.",
   "Rs 600 per 6,000 L (Rs 100/kL)", "Tanker price in a normal year (the cap).",
   "https://deccanherald.com/india/karnataka/bengaluru/bengaluru-water-crisis-government-caps-water-tanker-prices-in-the-city-2926362",
   ["water_supply", "poverty_livelihoods"], "Bengaluru"),
 E("hindu_tanker_2024", "Despite price cap, water continues to cost over Rs 2,000 per tanker load in Bengaluru (The Hindu, 14 March 2024)", "The Hindu", 2024,
   "news", False, "news", "12,000-litre tanker loads kept costing over Rs 2,000 despite the cap; residents said the cap was not enforced. Deccan Herald reported "
   "prices up to Rs 2,850 at the peak.", "Over Rs 2,000 per 12,000 L (about Rs 167/kL); up to Rs 2,850",
   "Tanker price in a drought year.", "https://www.pressreader.com/india/the-hindu-international-9BN2/20240314/281676849885283", ["water_supply", "poverty_livelihoods"], "Bengaluru"),
 E("cm_bwssb_tariff", "Should Bengalureans be grateful for BWSSB's water rates? (Citizen Matters)", "Citizen Matters", 2014, "news", False, "news",
   "BWSSB domestic tariff: Rs 7 per kL for the first 8 kL a month, Rs 11 for 8-25 kL, rising in higher slabs. Date and later revisions to verify.",
   "Rs 7/kL first slab", "Price of piped water for a small household (to verify against the current BWSSB tariff).",
   "https://citizenmatters.in/should-bengalureans-be-grateful-for-bwssb-s-water-rates/", ["water_supply", "poverty_livelihoods"], "Bengaluru"),
 E("pmo_indore_biocng_2022", "PM inaugurates Gobar-Dhan bio-CNG plant in Indore (PIB, 19 February 2022)", "Prime Minister's Office", 2022, "report", False, "descriptive",
   "550 tonnes a day of segregated wet waste; expected 17,000 kg a day of bio-CNG and 100 tonnes a day of compost. Other reports give 17,500-19,400 kg.",
   "550 t/day -> 17,000 kg bio-CNG + 100 t compost", "Bio-CNG yield from city wet waste.", "https://pib.gov.in/PressReleasePage.aspx?PRID=1799603",
   ["solid_waste", "energy_power"], "Indore"),
 E("ipcc2006_v5_ch4", "2006 IPCC Guidelines, Volume 5 (Waste), Chapter 4: Biological treatment of solid waste", "IPCC", 2006, "report", True, "descriptive",
   "Table 4.1 default factors, wet weight (60% moisture): composting 4 g CH4 (range 0.03-8) and 0.24 g N2O (0.06-0.6) per kg of waste treated; "
   "anaerobic digestion at biogas plants 0.8 g CH4 per kg (0-8), N2O negligible; the digestion factor already allows for gas recovered. Leaks are "
   "usually 0-10% of the methane made (5% default). Checked against the PDF.", "Compost 4 g CH4, 0.24 g N2O; AD 0.8 g CH4 per kg wet",
   "Emissions from composting and biogas plants.", "https://www.ipcc-nggip.iges.or.jp/public/2006gl/pdf/5_Volume5/V5_4_Ch4_Bio_Treat.pdf", ["solid_waste", "climate_risk"], "Global"),
 E("ipcc2006_v2_ch1", "2006 IPCC Guidelines, Volume 2 (Energy), Chapter 1: Introduction (default fuel factors)", "IPCC", 2006, "report", True, "descriptive",
   "Default net calorific values: natural gas 48.0 TJ per Gg, LPG 47.3 TJ per Gg. Default CO2 factors: natural gas 56,100 kg per TJ, LPG 63,100 kg per TJ.",
   "NG 48.0 GJ/t, 56.1 kg CO2/GJ; LPG 47.3 GJ/t, 63.1 kg CO2/GJ", "Fossil fuel replaced by biogas.",
   "https://www.ipcc-nggip.iges.or.jp/public/2006gl/pdf/2_Volume2/V2_1_Ch1_Introduction.pdf", ["energy_power", "climate_risk"], "Global"),
 E("dh_kc_hn_valley", "Govt working out treating Bengaluru wastewater for drinking, crops (Deccan Herald)", "Deccan Herald", 2023, "news", False, "news",
   "BWSSB is required to supply 730 MLD of treated sewage for the KC Valley and HN Valley projects but supplies 420 MLD, a shortfall of 310 MLD. HN Valley "
   "has filled 65 lakes in Chikkaballapur; KC Valley was built for 440 MLD to Kolar tanks.", "Required 730 MLD; supplied 420 MLD",
   "Treated city sewage sent to farm tanks.", "https://www.deccanherald.com/india/karnataka/bengaluru/govt-working-out-treating-bengaluru-wastewater-for-drinking-crops-2676023",
   ["wastewater_reuse", "groundwater_lakes", "farmer_welfare"], "Kolar and Chikkaballapur"),
 E("mongabay_kc_2023", "Should rural India drink urban wastewater? (Mongabay India, August 2023)", "Mongabay India", 2023, "news", False, "news",
   "KC Valley refills Kolar's tanks with secondary-treated Bengaluru sewage; groundwater has risen, but experts warn of hasty roll-out without prior studies "
   "and doubts over water quality. Citizen Matters reports monitoring lapses and data gaps.", "",
   "Water quality risk of farm reuse.", "https://india.mongabay.com/2023/08/should-rural-india-drink-urban-wastewater/", ["wastewater_reuse", "public_health"], "Kolar"),
 E("dh_stp_2029", "BWSSB to nearly double treated water capacity by 2029 (Deccan Herald)", "Deccan Herald", 2025, "news", False, "news",
   "34 sewage treatment plants with 1,348.5 MLD capacity treat 1,212.7 MLD today; 45 new plants of 1,163 MLD due by September 2029 would bring capacity to "
   "2,511 MLD. Sewage generated is put at 2,000-2,600 MLD.", "1,348.5 MLD capacity; 1,212.7 MLD treated; 2,511 MLD by 2029",
   "Sewage treated each year.", "https://deccanherald.com/india/karnataka/bengaluru/bwssb-to-nearly-double-treated-water-capacity-by-2029-4099524",
   ["wastewater_reuse"], "Bengaluru"),
 E("rsc2023_delhi_stp", "Energy self-sufficiency of a 564 MLD sewage treatment plant in Delhi (Sustainable Energy & Fuels, RSC, 2023)", "Sustainable Energy & Fuels", 2023,
   "paper", True, "descriptive", "Biogas from sludge digestion met about a third of the plant's electricity (energy self-sufficiency index 0.330). A common rule of "
   "thumb for large plants with digesters is a third to a half. The course lecture on safe drinking water notes over half a wastewater utility's power "
   "could come from the energy in sewage.", "Self-sufficiency 0.33", "Energy from sewage sludge.",
   "https://pubs.rsc.org/en/content/articlehtml/2023/se/d2se01028c", ["wastewater_reuse", "energy_power"], "Delhi"),
 E("wri_pavagada", "India: a large-scale solar park on drought-prone agricultural land (WRI)", "World Resources Institute", 2021, "report", False, "descriptive",
   "Pavagada solar park, Tumakuru, Karnataka: about 2,000-2,050 MW on about 13,000 acres leased from 1,800-3,000 farmers at Rs 21,000 per acre a year, rising "
   "5% every two years. Farming earned Rs 15,000-25,000 an acre before. Critics note lost farm work and few local jobs.",
   "2,050 MW on 13,000 acres; Rs 21,000/acre/yr", "Land per MW of solar; rent to farmers.",
   "https://www.wri.org/update/india-large-scale-solar-park-drought-prone-agricultural-land", ["energy_power", "farmer_welfare"], "Karnataka"),
 E("barron_gafford2019", "Agrivoltaics provide mutual benefits across the food-energy-water nexus in drylands", "Barron-Gafford GA, et al.", 2019, "paper", True,
   "before_after", "Crops grown under solar panels in Arizona needed less irrigation and kept panels cooler, so the panels produced more; some crops yielded "
   "more under the panels. Exact figures differ between summaries and are to verify against the paper; not used in calculations.", "",
   "Why agrivoltaics: food, water and power from the same land.", "https://www.nature.com/articles/s41893-019-0364-5", ["energy_power", "food_security"], "Arizona"),
 E("iwmi_dhundi", "Making money while the sun shines: how farmers in this Gujarat village use and sell clean energy (Mongabay India, 2019)", "Mongabay India", 2019,
   "news", False, "news", "Dhundi Solar Pump Irrigators' Cooperative: nine farmers sell surplus solar power to the utility under a 25-year agreement at Rs 4.63/kWh "
   "(plus an IWMI bonus of Rs 2.50); pumping less earns money, so the pump no longer rewards over-pumping. Scaled up through Gujarat's SKY scheme and PM-KUSUM. "
   "Mostly IWMI-reported; independent evaluation lacking.", "Rs 4.63/kWh buy-back; 56.4 kW", "Solar pumps that pay farmers to pump less.",
   "https://india.mongabay.com/2019/01/making-money-while-the-sun-shines-how-farmers-in-this-gujarat-village-use-and-sell-clean-energy/",
   ["energy_power", "groundwater_lakes", "farmer_welfare"], "Gujarat"),
 E("bahs2024_milk", "Basic Animal Husbandry Statistics 2024 (Lok Sabha / Rajya Sabha reply and summaries)", "Department of Animal Husbandry and Dairying", 2024, "report",
   False, "descriptive", "Karnataka 2023-24: milk production 13,463 thousand tonnes; 543 g per person a day available. India: 471 g. Yield per animal a day "
   "(secondary summary, to verify against BAHS tables): exotic and crossbred cows 8.43 kg, indigenous and non-descript 3.54 kg.",
   "Karnataka 543 g/person/day; yields 8.43 and 3.54 kg/day", "Herd needed to supply the city's milk.", "https://dahd.gov.in/sites/default/files/2025-04/RS1503.pdf",
   ["food_security", "stray_animals_onehealth"], "Karnataka"),
 E("iitd_biogas", "Biogas technology (IIT Delhi course notes, V.K. Vijay)", "Vijay VK", 2015, "report", False, "descriptive",
   "Cattle dung: about 10 kg per animal a day, about 0.036 m3 of biogas per kg (0.36 m3 per animal a day). Other sources give 15-20 kg of dung and up to "
   "0.04 m3 per kg.", "10 kg dung/day; 0.036 m3/kg", "Biogas from dung.", "https://web.iitd.ac.in/~vkvijay/files/Biogas%20technology.pdf",
   ["energy_power", "stray_animals_onehealth"], "India"),
 E("kerc_bescom_ip_2025", "KERC true-up for FY 2024-25: BESCOM irrigation pump set consumption", "Karnataka Electricity Regulatory Commission (via Power Peak Digest)", 2026,
   "report", False, "descriptive", "BESCOM's irrigation pump sets used 9,235 million units in 2024-25 against 7,815 approved; KERC put the overrun down to deficit "
   "rainfall and more groundwater pumping. Free power for pump sets up to 10 HP continues; the state's free farm power subsidy was Rs 16,021 crore for 2025-26.",
   "9,235 MU (BESCOM pump sets, FY25)", "Context: farm pumping power around Bengaluru.",
   "https://powerpeakdigest.com/kerc-concludes-fy25-apr-cycle-with-mixed-true-up-outcomes-across-all-licensees/", ["energy_power", "farmer_welfare", "groundwater_lakes"], "Karnataka"),
 E("cgwb_2024", "Dynamic Ground Water Resources of India 2024 (PIB release)", "Central Ground Water Board", 2025, "report", False, "descriptive",
   "India pumped about 245.64 billion m3 of groundwater in 2024, 60.47% of the extractable resource; most of it for irrigation.", "245.64 bcm; stage 60.47%",
   "Context: groundwater and farms.", "https://pib.gov.in/PressReleasePage.aspx?PRID=2206073", ["groundwater_lakes", "food_security"], "India"),
 E("fao_apfamgs", "Andhra Pradesh Farmer Managed Groundwater Systems (FAO evaluation 2008; World Bank note)", "FAO; Reddy and Reddy (World Bank)", 2008, "report",
   False, "before_after", "638 farmer committees and about 4,300 volunteers measured rain and well levels and budgeted crop water each season; FAO reported less "
   "pumping through crop changes and water-saving irrigation. A World Bank note found limited effect on groundwater levels in hard-rock areas.", "",
   "Farmers measuring and budgeting their own groundwater.", "https://admin.indiawaterportal.org/sites/default/files/iwp2/FAO_Evaluation_Report_APFAMGS_Nov_2008.pdf",
   ["groundwater_lakes", "farmer_welfare", "governance_data"], "Andhra Pradesh"),
 E("cui2018_stb", "Pursuing sustainable productivity with millions of smallholder farmers (Nature 555, 2018); Closing yield gaps in China by empowering smallholder farmers (Nature 537, 2016)",
   "Cui Z, Zhang H, Chen X, et al.; Zhang W, Cao G, Li X, et al.", 2018, "paper", True, "quasi_experimental",
   "Science and Technology Backyards: scientists live in villages and work with farmers. Across China's national programme, maize, rice and wheat yields rose "
   "10.8-11.5% while nitrogen use fell 14.7-18.1%.", "Yield +10.8-11.5%; N -14.7-18.1%", "Farmer co-learning: more food with less fertiliser.",
   "https://www.nature.com/articles/nature25785", ["food_security", "farmer_welfare"], "China"),
]


def P_(module, id, label, value, unit, status, low=None, high=None, source="", notes=""):
    d = dict(id=id, module=module, label=label, value=value, unit=unit, status=status, source=source, notes=notes)
    if low is not None: d.update(low=low, high=high)
    return d


H, B, D, S = "hinterland", "bioenergy", "dairy", "stress"
NEW_PARAMETERS = [
 # farms that grow the city's food
 P_(H, "gw_share", "Share of the irrigation water for the city's food that is groundwater", 0.6, "fraction", "assumption", 0.4, 0.8, "cgwb_2024",
    "Most of India's irrigation is groundwater; the share for Bengaluru's food basket is to verify"),
 P_(H, "pump_head_m", "Depth water is lifted by farm pumps", 100, "m", "assumption", 50, 200, "", "Hard-rock borewells around Bengaluru are often deeper"),
 P_(H, "pump_eff", "Farm pump set efficiency (wire to water)", 0.3, "fraction", "assumption", 0.2, 0.45, "", "Old, oversized pump sets on free power are often inefficient"),
 P_(H, "awd_water_cut_pct", "Irrigation water saved on rice under alternate wetting and drying", 23.4, "%", "sourced", 15, 30, "carrijo2017_awd", "Mild AWD"),
 P_(H, "awd_ch4_cut_pct", "Paddy methane cut by alternate wetting and drying", 53, "%", "sourced", 30, 70, "jiang2019_awd_ghg",
    "N2O rises (+105% from a small base); not counted"),
 P_(H, "rice_ch4_share", "Share of rice's farm greenhouse gas that is paddy methane", 0.6, "fraction", "assumption", 0.4, 0.8, "vetter2017_india_food"),
 P_(H, "awd_share_pct", "Share of the city's rice grown with alternate wetting and drying", 0, "%", "assumption", notes="Pathway choice"),
 P_(H, "solar_pump_pct", "Share of farm pumping for the city's food run on solar (feeder solar, KUSUM)", 5, "%", "assumption", 0, 15, "iwmi_dhundi"),
 P_(H, "farm_reuse_mld", "Treated city sewage sent to farm tanks (KC Valley and HN Valley)", 420, "MLD", "sourced", 300, 440, "dh_kc_hn_valley",
    "Supplied today; 730 MLD required by the two projects"),
 P_(H, "agrivoltaic_mw", "Agrivoltaics: solar over working farmland around the city", 0, "MW", "assumption", notes="Pathway choice"),
 P_(H, "ha_per_mw", "Land per MW of ground solar", 2.57, "ha/MW", "derived", 2.0, 3.0, "wri_pavagada", "Pavagada: 13,000 acres (5,261 ha) / 2,050 MW"),
 P_(H, "rent_rs_acre_yr", "Rent paid to farmers for solar land", 21000, "Rs/acre/yr", "sourced", source="wri_pavagada"),
 # energy from waste and sewage
 P_(B, "biogas_share_pct", "Share of processed wet waste sent to biogas (bio-CNG) instead of compost", 10, "%", "assumption", 0, 30, "dh_gba_biogas_2026",
    "GBA plans biogas for up to 3,000 t/day; today's share to verify"),
 P_(B, "cbg_yield", "Bio-CNG made per tonne of wet waste", 0.031, "t/t", "derived", 0.031, 0.035, "pmo_indore_biocng_2022", "Indore: 17,000-19,400 kg from 550 t"),
 P_(B, "cbg_gj_per_t", "Energy in a tonne of bio-CNG", 48, "GJ/t", "sourced", source="ipcc2006_v2_ch1", notes="Natural gas net calorific value"),
 P_(B, "gas_kg_co2_per_gj", "CO2 from natural gas (what bio-CNG replaces)", 56.1, "kg/GJ", "sourced", source="ipcc2006_v2_ch1",
    notes="IPCC 2006 Vol. 2 default for natural gas"),
 P_(B, "compost_ch4_g_kg", "Methane from composting", 4, "g/kg wet waste", "sourced", 0.03, 8, "ipcc2006_v5_ch4", "Table 4.1, wet weight"),
 P_(B, "compost_n2o_g_kg", "Nitrous oxide from composting", 0.24, "g/kg wet waste", "sourced", 0.06, 0.6, "ipcc2006_v5_ch4", "Table 4.1, wet weight"),
 P_(B, "ad_ch4_g_kg", "Methane leaking from biogas plants", 0.8, "g/kg wet waste", "sourced", 0, 8, "ipcc2006_v5_ch4", "Table 4.1, wet weight; already allows for gas recovered"),
 P_(B, "stp_cap_2026_mld", "Sewage treatment capacity today", 1348.5, "MLD", "sourced", source="dh_stp_2029"),
 P_(B, "stp_cap_2029_mld", "Sewage treatment capacity by 2029 (planned)", 2511, "MLD", "sourced", source="dh_stp_2029"),
 P_(B, "stp_kwh_m3", "Electricity used to treat sewage", 0.3, "kWh/m3", "assumption", 0.2, 0.45, "", "Activated-sludge plants; plant audits to verify"),
 P_(B, "sludge_selfsuff", "Share of a plant's electricity met by its sludge biogas", 0.33, "fraction", "sourced", 0.25, 0.5, "rsc2023_delhi_stp"),
 P_(B, "sludge_digester_pct", "Share of treated sewage at plants with sludge digesters and gas engines", 10, "%", "assumption", 0, 30, "", "Today's share to verify"),
 # dairy
 P_(D, "yield_crossbred", "Milk per crossbred or exotic cow a day", 10.71, "kg/day", "sourced", 9.5, 11.5, "bahs2025",
    "Karnataka 2024-25, BAHS 2025 Table 49(A); 9.57 in 2023-24. India 9.05"),
 P_(D, "yield_indigenous", "Milk per indigenous cow or buffalo a day", 4.14, "kg/day", "derived", 3.45, 4.95, "bahs2025",
    "Karnataka 2024-25, BAHS 2025 Tables 48-49: indigenous cows 3.45, non-descript 3.82, buffaloes 4.95 and 4.16, weighted by animals in milk"),
 P_(D, "crossbred_share", "Share of milking cows and buffaloes that are crossbred", 0.418, "fraction", "derived", 0.35, 0.6, "bahs2025",
    "Karnataka 2024-25, BAHS 2025 Table 48: 2.30 million crossbred of 5.51 million cows and buffaloes in milk (60% of cows alone); "
    "with the yields above this gives 13.85 million t of milk a year, against 13.84 in Table 50"),
 P_(D, "dung_kg_day", "Dung per animal a day", 15, "kg/day", "placeholder", 10, 20, "iitd_biogas", "10 kg (IIT Delhi notes) to 15-20 kg (other sources); middle used"),
 P_(D, "biogas_m3_kg", "Biogas per kg of fresh dung", 0.036, "m3/kg", "placeholder", 0.036, 0.04, "iitd_biogas"),
 P_(D, "biogas_mj_m3", "Energy in a m3 of biogas", 21.5, "MJ/m3", "derived", 20, 23, "", "About 60% methane x 35.8 MJ/m3"),
 P_(D, "lpg_kg_co2_per_gj", "CO2 from LPG (what dung biogas replaces)", 63.1, "kg/GJ", "sourced", source="ipcc2006_v2_ch1", notes="IPCC 2006 Vol. 2 default for LPG"),
 P_(D, "dung_biogas_pct", "Share of dung from the city's milk herd going to biogas", 5, "%", "assumption", 0, 15, "iitd_biogas"),
 # drought year and who pays
 P_(S, "drought_gw_cut_pct", "Safe groundwater yield lost in a drought year", 49, "%", "derived", 30, 60, "dh_500mld_2024", "2024: 6,900 of 14,000 borewells dried up"),
 P_(S, "drought_rain_cut_pct", "Rainwater harvested lost in a drought year", 30, "%", "assumption", 20, 50, "dh_500mld_2024"),
 P_(S, "drought_cauvery_cut_pct", "Cauvery supply cut in a drought year", 0, "%", "assumption", 0, 20, "dh_500mld_2024", "2024: drinking water from the Cauvery was held"),
 P_(S, "tanker_rs_kl", "Tanker water price, normal year (the price cap)", 100, "Rs/kL", "derived", 80, 131, "dh_tanker_cap_2024", "Rs 600 per 6,000 L"),
 P_(S, "tanker_drought_rs_kl", "Tanker water price, drought year", 167, "Rs/kL", "derived", 131, 238, "hindu_tanker_2024", "Over Rs 2,000 per 12,000 L; up to Rs 2,850"),
 P_(S, "piped_rs_kl", "Piped water, full cost per kL for a typical home", 17.8, "Rs/kL", "derived", 11, 20, "bwssb_tariff_2025",
    "BWSSB tariff from April 2025, for 14.8 kL a month (3.6 people at 135 L): Rs 263 a month = water Rs 163 (8.5/kL up to 8 kL, then 14/kL) "
    "+ sanitary charge 31.25% + meter charge Rs 50. Water alone is Rs 11/kL. Rises 3% each April; 2014 rates were Rs 7 and 11"),
 P_(S, "reach_gap_pts", "Smallest gap between the highest- and lowest-spending fifths read as a real difference", 8, "points", "assumption", 5, 12, "nss76_dwsh_2018",
    "Bengaluru fifths in the NSS 2018 survey have 99-292 households each: a share near 50% from 100 households has a standard error of about 5 points, "
    "so a gap between two fifths needs about 7-8 points to stand out. Screening rule, not a significance test"),
]

METHODS = [
 dict(M("adaptive_pathways", "Dynamic adaptive policy pathways (DAPP)", "systems", "framework", "Haasnoot et al. (2013), Global Environmental Change",
        "Find when each action stops meeting a goal (its tipping point) and which action to switch to, so a plan can adapt as the future unfolds",
        ["water_supply", "groundwater_lakes", "climate_risk"], twin="in_twin"), batch=BATCH),
 dict(M("clews", "CLEWs: climate, land, energy and water systems", "systems", "framework", "Howells et al. (2013), Nature Climate Change; UN DESA and KTH",
        "Links land, energy and water models (OSeMOSYS) for national planning; land is the fourth link, used here for agrivoltaics and the hinterland",
        ["energy_power", "food_security", "groundwater_lakes"], access="open"), batch=BATCH),
 dict(M("musiasem", "MuSIASEM: multi-scale integrated analysis of societal and ecosystem metabolism", "systems", "framework", "Giampietro and Mayumi",
        "Accounts for flows of energy, water, food and land against human time and land use across scales; data-heavy",
        ["water_supply", "energy_power", "food_security"]), batch=BATCH),
 dict(M("drought_stress_test", "Drought-year stress test", "systems", "method", "Stress testing in water planning; Bengaluru 2024 drought",
        "Rerun the plan in a bad year (less groundwater and rain) to see which strategies still hold", ["water_supply", "climate_risk"], twin="in_twin"), batch=BATCH),
 dict(M("energy_balance_biogas", "Biogas and compost greenhouse gas balance", "accounting_standards", "method", "IPCC 2006 Vol. 5 Ch. 4",
        "Emissions from composting and digestion per tonne, plus fossil gas replaced", ["solid_waste", "energy_power"], twin="in_twin"), batch=BATCH),
]


def C(id, title, place, ctxname, period, topics, itype, desc, status, summary, pre, lessons, levers, ev, grade="before_after", cost="medium", verification="verified"):
    return dict(id=id, title=title, place=place, period=period, topics=topics, intervention_type=itype, description=desc,
                outcome=dict(status=status, summary=summary, metrics=[]), context=ctx(ctxname), preconditions=pre, mechanism="", lessons=lessons,
                cost_class=cost, levers=levers, evidence_grade=grade, sources=[], verification=verification, evidence_ids=ev, batch=BATCH)


CASES = [
 C("dhundi_solar_coop", "Dhundi solar pump cooperative: farmers paid to pump less", dict(city="Dhundi", country="India", level="community"), "india", "2016-",
   ["energy_power", "groundwater_lakes", "farmer_welfare"], "market", "Grid-connected solar pumps; surplus power sold to the utility under a 25-year contract",
   "worked", "Farmers earn from unused sunshine, so the pump no longer rewards over-pumping; scaled up through Gujarat SKY and PM-KUSUM",
   ["metering", "cooperatives", "tariff_reform_ability"], "Make saved water earn money", [dict(module="hinterland", parameter="solar_pump_pct", value=50)],
   ["iwmi_dhundi"], grade="news"),
 C("kc_valley_reuse", "KC Valley and HN Valley: Bengaluru's treated sewage refills rural tanks", dict(city="Kolar", country="India", level="regional"), "karnataka",
   "2018-", ["wastewater_reuse", "groundwater_lakes", "farmer_welfare"], "infrastructure",
   "Secondary-treated sewage pumped to tanks in Kolar and Chikkaballapur to recharge groundwater for farms", "mixed",
   "Tanks and wells refilled, but supply is short of the design and water quality is disputed", ["stp_capacity", "open_data", "regulatory_capacity"],
   "Treat to the use; monitor openly", [dict(module="hinterland", parameter="farm_reuse_mld", value=730)], ["dh_kc_hn_valley", "mongabay_kc_2023"], grade="news", cost="high"),
 C("indore_biocng", "Indore bio-CNG plant: wet waste to vehicle gas", dict(city="Indore", country="India", level="city"), "madhya_pradesh", "2022-",
   ["solid_waste", "energy_power"], "infrastructure", "550 t/day of segregated wet waste to bio-CNG and compost (public-private partnership)", "worked",
   "About 17,000 kg of bio-CNG a day for city buses, built on Indore's strict source segregation", ["segregation_at_source", "land_availability"],
   "Segregation first; then biogas pays", [dict(module="bioenergy", parameter="biogas_share_pct", value=60)], ["pmo_indore_biocng_2022"], grade="news", cost="high"),
 C("pavagada_solar_park", "Pavagada solar park: farmland leased for power", dict(city="Pavagada", country="India", level="regional"), "karnataka", "2016-2019",
   ["energy_power", "farmer_welfare"], "infrastructure", "2,050 MW on 13,000 acres of drought-prone farmland leased from farmers", "mixed",
   "Steady rent, but farm work and local jobs were lost; panels replaced crops rather than sharing land with them", ["land_records", "land_availability"],
   "Agrivoltaics or rooftops keep the land farming", [], ["wri_pavagada"], grade="news", cost="high"),
 C("apfamgs", "Farmer-managed groundwater in Andhra Pradesh (APFAMGS)", dict(city="Andhra Pradesh", country="India", level="regional"), "india", "2003-2009",
   ["groundwater_lakes", "farmer_welfare", "governance_data"], "programme", "Farmers measure rain and well levels and budget crop water each season",
   "mixed", "Less pumping through crop choice in many villages; limited effect on water levels in hard rock", ["community_groups", "ngo_partners", "open_data"],
   "People who pump must see the water budget", [], ["fao_apfamgs"]),
 C("china_stb", "Science and Technology Backyards (China)", dict(city="Quzhou and nationwide", country="China", level="national"), "china", "2009-",
   ["food_security", "farmer_welfare"], "programme", "Scientists live in villages and co-design farm practice with smallholders", "worked",
   "Yields up 10.8-11.5% and nitrogen down 14.7-18.1% across the national programme", ["research_institutions", "public_trust"],
   "Knowledge travels by living together", [], ["cui2018_stb"], grade="quasi_experimental"),
]
