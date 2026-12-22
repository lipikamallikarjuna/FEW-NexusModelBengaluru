"""Batch 2026-12-21: evidence and parameters for the rabies model (engine/modules/rabies.py).

The transmission values come from a model fitted to Tamil Nadu (Fitzpatrick et al. 2016, tables read in full). Bengaluru supplies the number of
dogs, the doses given, the measured immunity and the sheltering cost. Items read only as search summaries say "to verify"."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

BATCH = "2026-12-21-animals-rabies"
AN, PH = "stray_animals_onehealth", "public_health"
SUMMARY = " Read from a search summary; to verify against the original."


def EV(id, title, authors, year, type, grade, key, use, url, topics=(AN, PH), place="Bengaluru", peer=False):
    return dict(id=id, title=title, authors=authors, year=year, type=type, peer_reviewed=peer, evidence_grade=grade, key_points=key,
                use_note=use, topics=list(topics), place=place, url=url, batch=BATCH)


EVIDENCE = [
 EV("fitzpatrick_rabies_tn_2016", "One Health approach to cost-effective rabies control in India (PNAS, 2016)", "Fitzpatrick MC, Shah HA, Pandey A, Bilinski AM, and others", 2016, "paper", "modelled",
    "A transmission model fitted to Tamil Nadu gave a basic reproduction number of 1.41 (95% interval 1.39 to 1.45), a mean incubation period of 22.0 days, an infectious period of 3.32 days, "
    "0.506 people bitten per rabid dog and a 15.9% chance of rabies in a bitten person who is not treated. Vaccinating as few as 7% of dogs a year was projected to cut human deaths by 70% within five years. "
    "Vaccination alone dominated vaccination with neutering on cost at low targets. Yearly operating cost was about $2.06 million for 200,000 dogs caught and vaccinated.",
    "Transmission parameters of the rabies model.", "https://doi.org/10.1073/pnas.1604975113", place="Tamil Nadu", peer=True),
 EV("hampson_rabies_2009", "Transmission Dynamics and Prospects for the Elimination of Canine Rabies (PLoS Biology, 2009)", "Hampson K, Dushoff J, Cleaveland S, Haydon DT, and others", 2009, "paper", "descriptive",
    "Contact tracing in rural Tanzania put the basic reproduction number at about 1.1 to 1.3, and outbreaks elsewhere gave 1.05 to 1.85. The share of dogs that must be immune was 20% to 45%. "
    "The authors advise vaccinating 60% of dogs in yearly campaigns so that immunity stays above that level between campaigns.",
    "Range tested for the reproduction number.", "https://doi.org/10.1371/journal.pbio.1000053", place="Tanzania", peer=True),
 EV("blr_dog_immunity_2023", "Assessment of Immune Responses to Rabies Vaccination in Free-Ranging Dogs in Bengaluru, India (Vaccines, 2023)", "Vaccines 11(5), 888", 2023, "paper", "descriptive",
    "Blood from 240 street dogs in vaccinated wards of all eight zones showed adequate antibodies in 171 (71%) by the reference RFFIT test and 209 (87%) by ELISA. By zone the RFFIT share ran from 53.7% in "
    "Rajarajeshwari Nagar to 86.4% in Bengaluru West. In two wards without mass vaccination 13 of 20 dogs (65%) had adequate antibodies.",
    "Immune response of Bengaluru's street dogs.", "https://doi.org/10.3390/vaccines11050888", peer=True),
 EV("blr_pep_preprint_2025", "Assessing the burden of dog bites and utilisation of post-exposure prophylaxis in Bengaluru district (preprint, 2025)", "Darshan R, Bharti O, John D", 2025, "paper", "modelled",
    "A survey of 420 households in 30 wards found 38 people bitten; 92.1% started the vaccine and 88.6% of those completed it, while 42.1% of severe exposures received immunoglobulin. "
    "A decision-tree model estimated 1.17 human rabies deaths a year in the district. This preprint has not been peer reviewed, and only its abstract was read.",
    "Independent estimate of human rabies deaths in Bengaluru.", "https://doi.org/10.21203/rs.3.rs-7181784/v1"),
 EV("icmr_bites_theprint_2024", "Under 50% pet dogs vaccinated against rabies, 60% bite victims don't complete vaccine course: ICMR survey (ThePrint, 2024)", "ThePrint", 2024, "news", "news",
    "In a national survey, 1,253 of 1,576 dog-bite victims (79.5%) received at least one dose of rabies vaccine, about 40% completed the course and about 5% received immunoglobulin.",
    "Share of bitten people who are treated.", "https://theprint.in/health/under-50-pet-dogs-vaccinated-against-rabies-60-bite-victims-dont-complete-vaccine-course-icmr-survey/2324991", place="India"),
 EV("dh_bbmp_arv_2024", "BBMP to roll out Shwana app for dog sterilisation, vaccination (Deccan Herald, September 2024)", "DHNS", 2024, "news", "news",
    "In 2024-25 up to September, 13,390 dogs had been neutered and 43,656 vaccinated against rabies by the BBMP." + SUMMARY,
    "Doses given by the present campaign.", "https://www.deccanherald.com/india/karnataka/bengaluru/bbmp-to-roll-out-shwana-app-for-dog-sterilisation-vaccination-3193501"),
 EV("dh_challenge_street_dogs_2023", "The challenge of managing street dogs (Deccan Herald)", "DHNS", 2023, "news", "news",
    "The BBMP reported vaccinating 94,192 dogs in 2020-21 and 1.7 lakh in 2021-22." + SUMMARY,
    "Range of yearly doses.", "https://www.deccanherald.com/amp/story/india%2Fkarnataka%2Fbengaluru%2Fthe-challenge-of-managing-street-dogs-1194927.html"),
 EV("hansindia_shelter_cost_2025", "After SC fiat, civic officials to offer street dogs chicken rice twice a day (The Hans India, December 2025)", "The Hans India", 2025, "news", "news",
    "City officials put the cost of keeping a dog in a shelter at Rs 3,035 a month, covering food, staff, medicines, cleaning and administration, with a one-time Rs 300 to catch, transport and vaccinate each dog. "
    "Officials counted 2,206 street dogs on government premises.",
    "Cost of sheltering and of a caught-and-vaccinated dog.", "https://www.thehansindia.com/karnataka/after-sc-fiat-civic-officials-to-offer-street-dogs-chicken-rice-twice-a-day-1030324"),
 EV("gibson_goa_2022", "Elimination of human rabies in Goa, India through an integrated One Health approach (Nature Communications, 2022)", "Gibson AD, Yale G, Corfmat J, and others", 2022, "paper", "before_after",
    "After state-wide dog vaccination, education and surveillance, monthly dog rabies cases in Goa fell by 92%, and recorded human deaths fell from 17 in 2014 to none in 2018 and 2019. "
    "Vaccination cost about $3.45 per dog." + SUMMARY,
    "Evidence that vaccinating street dogs works at the scale of an Indian state.", "https://doi.org/10.1038/s41467-022-30371-y", place="Goa", peer=True),
 EV("changalucha_pep_2019", "The need to improve access to rabies post-exposure vaccines: Lessons from Tanzania (Vaccine, 2019)", "Changalucha J, Steenson R, Grieve E, Cleaveland S, and others", 2019, "paper", "descriptive",
    "The chance of developing rabies after a probable exposure was 0.165, with bites to the head carrying the greatest risk." + SUMMARY,
    "Upper value for the chance of rabies without treatment.", "https://pmc.ncbi.nlm.nih.gov/articles/PMC6863041", place="Tanzania", peer=True),
 EV("morters_density_2013", "Evidence-based control of canine rabies: a critical review of population density reduction (Journal of Animal Ecology, 2013)", "Morters MK, Restif O, Hampson K, and others", 2013, "paper", "expert_opinion",
    "Field evidence shows that reducing the number of dogs by killing them does not control rabies, while vaccination is the most effective means of control." + SUMMARY,
    "Basis for modelling infection by the share of dogs infected and not by their density.", "https://www.ncbi.nlm.nih.gov/pmc/articles/PMC3579231/", place="Global", peer=True),
 EV("bali_rabies_2013", "Response to a Rabies Epidemic, Bali, Indonesia, 2008-2011 (Emerging Infectious Diseases, 2013)", "Putra AAG, Hampson K, Girardi J, Hiby E, and others", 2013, "paper", "before_after",
    "Island-wide vaccination reached about 70% of dogs, and human deaths fell from 4.3 a month before it to 1.1 a month in the second campaign. About 108,000 dogs had been killed first, which the authors found ineffective and possibly counterproductive.",
    "Effect of removing dogs on rabies.", "https://wwwnc.cdc.gov/eid/article/19/4/12-0380", place="Bali", peer=True),
 EV("paul_pups_2016", "High early life mortality in free-ranging dogs is largely influenced by humans (Scientific Reports, 2016)", "Paul M, Sen Majumder S, Sau S, Nandi AK, Bhadra A", 2016, "paper", "descriptive",
    "Of 364 pups from 95 litters followed in seven places in West Bengal, about 19% survived to reproductive age, and people influenced 63% of the deaths. Read from the authors' published dataset description (Zenodo 4968438).",
    "Welfare: survival of pups born on the street.", "https://doi.org/10.1038/srep19641", topics=(AN,), place="West Bengal", peer=True),
 EV("abc_secondary_benefits_2014", "Disease control through fertility control: secondary benefits of animal birth control in Indian street dogs (reported by Faunalytics)", "Yoak AJ, Reece JF, Gehrt SD, Hamilton IM", 2014, "paper", "descriptive",
    "In Jaipur, Jodhpur and Sawai Madhopur, street dogs in cities with neutering programmes had better body condition and fewer open wounds and fleas, but carried more ticks. Read in a summary by Faunalytics.",
    "Welfare effect of neutering programmes.", "https://faunalytics.org/disease-control-through-fertility-control-secondary-benefits-of-animal-birth-control-in-indian-street-dogs/", topics=(AN,), place="Rajasthan", peer=True),
 EV("goa_neuter_trial_2025", "Small-scale neutering of strays has short-term benefits (University of Edinburgh, 2025)", "Royal (Dick) School of Veterinary Studies", 2025, "website", "quasi_experimental",
    "At five paired sites in Goa, neutering half to two-thirds of the females reduced puppies, deaths of young dogs and barking, but the number of adult dogs did not change over two years.",
    "Welfare effect of neutering, and the limits of small programmes.", "https://vet.ed.ac.uk/news-events/2025/small-scale-neutering-of-strays-has-short-term-benefits", topics=(AN,), place="Goa"),
 EV("ka_rabies_deaths_2024", "India's stray dog crisis: over 37 lakh bites, 54 rabies deaths in 2024, with district figures from Karnataka reports", "NewsMobile; News Karnataka", 2025, "news", "news",
    "Reports of human rabies deaths in Bengaluru Urban district in 2024 conflict: a Lok Sabha reply is quoted as giving 16, and News Karnataka gives 6 without naming a source. Nine were reported for January to June 2025. "
    "The city's Epidemic Diseases Hospital admits patients from other districts, and another report found no death within BBMP limits in the first half of 2025." + SUMMARY,
    "Records set beside the rabies model.", "https://www.newsmobile.in/nation/indias-stray-dog-crisis-over-37-lakh-bites-54-rabies-deaths-in-2024/"),
]

TN = "fitzpatrick_rabies_tn_2016"


def P(id, label, value, unit, status, source, low, high, notes=""):
    return dict(id=id, module="rabies", label=label, value=value, unit=unit, status=status, source=source, low=low, high=high, notes=notes)


NEW_PARAMETERS = [
 P("campaign_pct_per_yr", "Street dogs vaccinated each year by the campaign", 31.3, "%", "derived", "dh_bbmp_arv_2024", 0, 80,
   "43,656 doses in April to September 2024, doubled to a year (87,312) and divided by 279,335 dogs; neutered dogs are vaccinated in addition. Earlier years imply 34% to 61%."),
 P("sheltered_pct_per_yr", "Street dogs moved to shelters each year", 0, "%", "assumption", "sc_stray_judgment_2026", 0, 20,
   "The court orders remove dogs from schools, hospitals and stations; officials counted 2,206 dogs on government premises, under 1% of the city's dogs."),
 P("r0", "Dogs infected by one rabid dog when none is immune (R0)", 1.41, "dogs", "sourced", TN, 1.05, 1.85, "Tamil Nadu 1.41; range from outbreaks worldwide (hampson_rabies_2009)"),
 P("incubation_days", "Days from infection to illness in a dog", 22, "days", "sourced", TN, 19.9, 24.8),
 P("infectious_days", "Days a rabid dog can infect others", 3.32, "days", "sourced", TN, 2.82, 3.35),
 P("immunity_years", "Years that a vaccinated dog stays protected", 3, "years", "assumption", TN, 1.5, 4,
   "Trials cited by the source show at least three years of protection; the range allows for shorter protection in street dogs."),
 P("vaccine_take_pct", "Vaccinated dogs that become protected", 80, "%", "assumption", "blr_dog_immunity_2023", 65, 100,
   "Between the 71% (RFFIT) and 87% (ELISA) measured in Bengaluru; also the lower-efficacy case tested for Tamil Nadu."),
 P("imported_rabid_per_yr", "Rabid dogs arriving from outside the city each year", 15, "dogs", "assumption", TN, 5, 60,
   "Tamil Nadu assumption of 0.25 a day for 1.65 million dogs, scaled to 279,335 dogs (15.4 a year)."),
 P("bitten_per_rabid_dog", "People bitten by each rabid dog", 0.506, "people", "sourced", TN, 0.443, 0.566, "Taken by the source from rural Tanzania; not measured in a dense city."),
 P("death_untreated_pct", "Chance of rabies in a bitten person who is not treated", 15.9, "%", "sourced", TN, 15.6, 16.5, "Upper value from changalucha_pep_2019"),
 P("treated_pct", "Bitten people who receive rabies vaccine", 79.5, "%", "sourced", "icmr_bites_theprint_2024", 44.6, 92.1,
   "National share with at least one dose, treated here as protective, which is optimistic. Low: Tamil Nadu 2003. High: Bengaluru preprint."),
 P("cost_dose_rs", "Cost to catch and vaccinate one dog", 300, "Rs", "sourced", "hansindia_shelter_cost_2025", 200, 900,
   "Low is an assumption; high is near the $10 per dog implied for Tamil Nadu in 2015."),
 P("cost_sterilisation_rs", "Cost to neuter and vaccinate one dog", 1650, "Rs", "sourced", "awbi_abc_rate_2025", 976, 2500, "Low is the 2021 rate; high is an assumption."),
 P("cost_shelter_month_rs", "Cost to keep one dog in a shelter for a month", 3035, "Rs", "sourced", "hansindia_shelter_cost_2025", 2000, 4500, "The range is an assumption."),
]

PARAM_UPDATES = {("dogs", "vaccination_pct"): dict(value=41, status="derived", source="dh_bbmp_arv_2024",
    notes="Campaign and neutering doses for April to September 2024, doubled (114,092), divided by 279,335 dogs.")}
METHODS = [dict(id="dog_rabies_seiv", name="Dog rabies transmission model (susceptible, incubating, infectious, vaccinated)", family="health", kind="model",
    origin="Compartmental epidemic models (Kermack and McKendrick); rabies form after Hampson 2009 and Fitzpatrick 2016",
    description="Follow rabies through street dogs under vaccination, neutering and sheltering, and estimate human deaths and cost", topics=[AN, PH],
    maturity="established", twin_status="in_twin", access="open", scale="city", verification="to_verify")]
METHOD_UPDATES = {"mass_dog_vax": dict(twin_status="in_twin")}
