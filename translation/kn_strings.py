# -*- coding: utf-8 -*-
"""Source of the Kannada interface text (phase 1: menus, headings, buttons, topic names and the footer).
Edit here, then run `python3 translation/kn_strings.py` to write site/i18n/kn.json, and `python3 tools/check_translation.py` to check it.
Keys are the exact English on the page; "English@context" picks a meaning where one English word has two (Home = house or home page);
keys with {slots} match the same sentence with any value in the slot; keys starting with # replace a whole block in index.html."""
import json, os

REPO = "https://github.com/lipikamallikarjuna/FEW-NexusModelBengaluru"
K = {
    # header and navigation
    "City": "ನಗರ", "Constituencies": "ಕ್ಷೇತ್ರಗಳು", "Wards": "ವಾರ್ಡ್‌ಗಳು", "Streets": "ಬೀದಿಗಳು", "You & home": "ನೀವು ಮತ್ತು ಮನೆ",
    "Trends": "ಪ್ರವೃತ್ತಿಗಳು", "Promises": "ಭರವಸೆಗಳು", "Combine": "ಜೋಡಿಸಿ",
    "Search or explain a word…": "ಹುಡುಕಿ ಅಥವಾ ಪದದ ಅರ್ಥ ತಿಳಿಯಿರಿ…", "Search": "ಹುಡುಕಿ", "Suggest a change": "ಬದಲಾವಣೆ ಸೂಚಿಸಿ",
    "Switch light and dark": "ಬೆಳಕು ಮತ್ತು ಕತ್ತಲೆ ವಿನ್ಯಾಸ ಬದಲಿಸಿ", "Switch light and dark theme": "ಬೆಳಕು ಮತ್ತು ಕತ್ತಲೆ ವಿನ್ಯಾಸ ಬದಲಿಸಿ",
    "Levels": "ಹಂತಗಳು", "Topics": "ವಿಷಯಗಳು", "Loading…": "ಲೋಡ್ ಆಗುತ್ತಿದೆ…", "Home@crumb": "ಮುಖಪುಟ",

    # topics: names and one-line descriptions
    "Water": "ನೀರು", "Flooding": "ಪ್ರವಾಹ", "Food": "ಆಹಾರ", "Energy": "ಇಂಧನ", "Traffic": "ಸಂಚಾರ", "Road safety": "ರಸ್ತೆ ಸುರಕ್ಷತೆ",
    "Roads": "ರಸ್ತೆಗಳು", "Waste": "ಕಸ", "Air & carbon": "ಗಾಳಿ ಮತ್ತು ಇಂಗಾಲ", "Animals": "ಪ್ರಾಣಿಗಳು",
    "Underserved communities": "ಸೌಲಭ್ಯ ವಂಚಿತ ಸಮುದಾಯಗಳು", "Crime": "ಅಪರಾಧ", "Women's safety": "ಮಹಿಳೆಯರ ಸುರಕ್ಷತೆ",
    "Trees & heat": "ಮರಗಳು ಮತ್ತು ಶಾಖ", "Buildings": "ಕಟ್ಟಡಗಳು", "Weather": "ಹವಾಮಾನ", "Budget": "ಬಜೆಟ್",
    "Where our water comes from, how much is lost, and rain we could keep": "ನಮ್ಮ ನೀರು ಎಲ್ಲಿಂದ ಬರುತ್ತದೆ, ಎಷ್ಟು ಪೋಲಾಗುತ್ತದೆ, ಮತ್ತು ನಾವು ಹಿಡಿದಿಡಬಹುದಾದ ಮಳೆ ನೀರು",
    "Streets and homes that flood when it rains hard": "ಜೋರು ಮಳೆ ಬಂದಾಗ ನೀರು ನುಗ್ಗುವ ಬೀದಿಗಳು ಮತ್ತು ಮನೆಗಳು",
    "Eating well and affordably, and the food we waste": "ಕೈಗೆಟುಕುವ ಬೆಲೆಯಲ್ಲಿ ಪೌಷ್ಟಿಕ ಆಹಾರ, ಮತ್ತು ನಾವು ವ್ಯರ್ಥ ಮಾಡುವ ಆಹಾರ",
    "Electricity, power cuts and solar on our roofs": "ವಿದ್ಯುತ್, ವಿದ್ಯುತ್ ಕಡಿತ ಮತ್ತು ನಮ್ಮ ಮೇಲ್ಛಾವಣಿಗಳ ಮೇಲಿನ ಸೌರ ವಿದ್ಯುತ್",
    "Getting around: buses, metro, jams and walking": "ಓಡಾಟ: ಬಸ್, ಮೆಟ್ರೋ, ಟ್ರಾಫಿಕ್ ಜಾಮ್ ಮತ್ತು ನಡಿಗೆ",
    "Crashes, deaths and the most dangerous stretches": "ಅಪಘಾತಗಳು, ಸಾವುಗಳು ಮತ್ತು ಅತ್ಯಂತ ಅಪಾಯಕಾರಿ ರಸ್ತೆ ಭಾಗಗಳು",
    "Footpaths, potholes and how roads are built": "ಪಾದಚಾರಿ ಮಾರ್ಗಗಳು, ರಸ್ತೆ ಗುಂಡಿಗಳು ಮತ್ತು ರಸ್ತೆಗಳನ್ನು ಹೇಗೆ ನಿರ್ಮಿಸಲಾಗುತ್ತದೆ",
    "Sorting, processing and the landfills outside the city": "ಕಸ ವಿಂಗಡಣೆ, ಸಂಸ್ಕರಣೆ ಮತ್ತು ನಗರದ ಹೊರಗಿನ ಭೂಭರ್ತಿ ಘಟಕಗಳು",
    "Fine dust and smoke we breathe, and the city's greenhouse gas": "ನಾವು ಉಸಿರಾಡುವ ಸೂಕ್ಷ್ಮ ಧೂಳು ಮತ್ತು ಹೊಗೆ, ಮತ್ತು ನಗರದ ಹಸಿರುಮನೆ ಅನಿಲ",
    "Street dogs, cattle and other animals; bites and rabies": "ಬೀದಿ ನಾಯಿಗಳು, ದನಕರುಗಳು ಮತ್ತು ಇತರ ಪ್ರಾಣಿಗಳು; ಕಡಿತ ಮತ್ತು ರೇಬೀಸ್",
    "People and areas that services reach last": "ಸೇವೆಗಳು ಕೊನೆಯದಾಗಿ ತಲುಪುವ ಜನರು ಮತ್ತು ಪ್ರದೇಶಗಳು",
    "Crime that is reported, solved and prevented": "ದಾಖಲಾದ, ಪತ್ತೆಯಾದ ಮತ್ತು ತಡೆಯಲಾದ ಅಪರಾಧಗಳು",
    "Safe streets, buses and homes for women and girls": "ಮಹಿಳೆಯರು ಮತ್ತು ಹೆಣ್ಣುಮಕ್ಕಳಿಗೆ ಸುರಕ್ಷಿತ ಬೀದಿಗಳು, ಬಸ್‌ಗಳು ಮತ್ತು ಮನೆಗಳು",
    "Shade, parks and hot streets": "ನೆರಳು, ಉದ್ಯಾನಗಳು ಮತ್ತು ಬಿಸಿ ಬೀದಿಗಳು",
    "Cool, water-wise buildings and big projects": "ತಂಪಾದ, ನೀರು ಉಳಿಸುವ ಕಟ್ಟಡಗಳು ಮತ್ತು ದೊಡ್ಡ ಯೋಜನೆಗಳು",
    "Forecasts, heavy rain, heat and the changing climate": "ಹವಾಮಾನ ಮುನ್ಸೂಚನೆ, ಭಾರಿ ಮಳೆ, ಬಿಸಿಲು ಮತ್ತು ಬದಲಾಗುತ್ತಿರುವ ಹವಾಗುಣ",
    "What the city plans to spend, and what it actually spends": "ನಗರ ಎಷ್ಟು ಖರ್ಚು ಮಾಡಲು ಯೋಜಿಸುತ್ತದೆ, ಮತ್ತು ನಿಜವಾಗಿ ಎಷ್ಟು ಖರ್ಚು ಮಾಡುತ್ತದೆ",

    # home page
    "See Bengaluru's problems in numbers and pictures, test what could fix them, and build a plan for your ward. Open to everyone; anyone can suggest changes.":
        "ಬೆಂಗಳೂರಿನ ಸಮಸ್ಯೆಗಳನ್ನು ಸಂಖ್ಯೆಗಳು ಮತ್ತು ಚಿತ್ರಗಳಲ್ಲಿ ನೋಡಿ, ಅವುಗಳನ್ನು ಸರಿಪಡಿಸಬಹುದಾದ ಉಪಾಯಗಳನ್ನು ಪರೀಕ್ಷಿಸಿ, ಮತ್ತು ನಿಮ್ಮ ವಾರ್ಡ್‌ಗೆ ಒಂದು ಯೋಜನೆ ರೂಪಿಸಿ. ಇದು ಎಲ್ಲರಿಗೂ ಮುಕ್ತ; ಯಾರು ಬೇಕಾದರೂ ಬದಲಾವಣೆಗಳನ್ನು ಸೂಚಿಸಬಹುದು.",
    "All topics": "ಎಲ್ಲಾ ವಿಷಯಗಳು", "Constituency": "ಕ್ಷೇತ್ರ", "28 MLA areas": "28 ಶಾಸಕರ ಕ್ಷೇತ್ರಗಳು", "Ward": "ವಾರ್ಡ್",
    "198 wards and plans": "198 ವಾರ್ಡ್‌ಗಳು ಮತ್ತು ಯೋಜನೆಗಳು", "Street": "ಬೀದಿ", "4,655 bus stops": "4,655 ಬಸ್ ನಿಲ್ದಾಣಗಳು",
    "Home": "ಮನೆ", "Your household": "ನಿಮ್ಮ ಮನೆ", "You": "ನೀವು", "What you can do": "ನೀವು ಏನು ಮಾಡಬಹುದು",
    "Pick a topic": "ಒಂದು ವಿಷಯವನ್ನು ಆಯ್ಕೆಮಾಡಿ", "The city at a glance": "ಒಂದೇ ನೋಟದಲ್ಲಿ ನಗರ", "Show on the map": "ನಕ್ಷೆಯಲ್ಲಿ ತೋರಿಸಿ",
    "Shade wards by topic": "ವಿಷಯದ ಪ್ರಕಾರ ವಾರ್ಡ್‌ಗಳಿಗೆ ಬಣ್ಣ ಕೊಡಿ", "No shading": "ಬಣ್ಣ ಬೇಡ", "Zoom in": "ಹಿಗ್ಗಿಸಿ", "Zoom out": "ಕುಗ್ಗಿಸಿ",

    # on every page
    "Words on this page": "ಈ ಪುಟದಲ್ಲಿರುವ ಪದಗಳು",
    "{n} short forms and technical terms explained": "{n} ಸಂಕ್ಷಿಪ್ತ ರೂಪಗಳು ಮತ್ತು ತಾಂತ್ರಿಕ ಪದಗಳ ವಿವರಣೆ",
    "Suggest for this page:": "ಈ ಪುಟಕ್ಕೆ ಸೂಚಿಸಿ:", "a model or method": "ಒಂದು ಮಾದರಿ ಅಥವಾ ವಿಧಾನ", "data": "ಮಾಹಿತಿ",
    "a plan, solution or case": "ಯೋಜನೆ, ಪರಿಹಾರ ಅಥವಾ ಉದಾಹರಣೆ", "a practice or tradition": "ಒಂದು ಪದ್ಧತಿ ಅಥವಾ ಸಂಪ್ರದಾಯ",
    "a project update": "ಯೋಜನೆಯ ಹೊಸ ಮಾಹಿತಿ", "a correction": "ಒಂದು ತಿದ್ದುಪಡಿ",
    "Published {y}: may be out of date; newer figures may exist": "{y}ರಲ್ಲಿ ಪ್ರಕಟವಾದದ್ದು: ಹಳೆಯದಾಗಿರಬಹುದು; ಹೊಸ ಅಂಕಿಅಂಶಗಳು ಇರಬಹುದು",
    "Link opened fine on {d}": "{d}ರಂದು ಕೊಂಡಿ ಸರಿಯಾಗಿ ತೆರೆಯಿತು",
    "ⓘ How this is worked out": "ⓘ ಇದನ್ನು ಹೇಗೆ ಲೆಕ್ಕ ಹಾಕಲಾಗಿದೆ", "How this is worked out": "ಇದನ್ನು ಹೇಗೆ ಲೆಕ್ಕ ಹಾಕಲಾಗಿದೆ",
    "ⓘ How it works": "ⓘ ಇದು ಹೇಗೆ ಕೆಲಸ ಮಾಡುತ್ತದೆ",

    # topic pages
    "Try it": "ಪ್ರಯತ್ನಿಸಿ", "Options": "ಆಯ್ಕೆಗಳು", "Worked elsewhere": "ಬೇರೆಡೆ ಯಶಸ್ವಿಯಾದವು", "Bengaluru now": "ಈಗಿನ ಬೆಂಗಳೂರು",
    "Money": "ಹಣ", "Tech & tools": "ತಂತ್ರಜ್ಞಾನ ಮತ್ತು ಸಾಧನಗಳು", "Laws": "ಕಾನೂನುಗಳು", "Facts & sources": "ಅಂಕಿಅಂಶಗಳು ಮತ್ತು ಮೂಲಗಳು",
    "What has been happening": "ಇಲ್ಲಿಯವರೆಗೆ ಏನಾಗಿದೆ", "Try it: what if…": "ಪ್ರಯತ್ನಿಸಿ: ಒಂದು ವೇಳೆ…", "Back to today": "ಇಂದಿನ ಸ್ಥಿತಿಗೆ ಹಿಂತಿರುಗಿ",
    "How this simulator works": "ಈ ಮಾದರಿ ಹೇಗೆ ಕೆಲಸ ಮಾಡುತ್ತದೆ", "Checked against the past": "ಹಿಂದಿನ ಅಂಕಿಅಂಶಗಳೊಂದಿಗೆ ತಾಳೆ",
    "Ward by ward": "ವಾರ್ಡ್‌ವಾರು", "Options to fix it": "ಸರಿಪಡಿಸುವ ಆಯ್ಕೆಗಳು", "Bengaluru today": "ಇಂದಿನ ಬೆಂಗಳೂರು",
    "See Bengaluru with this model ▸": "ಈ ಮಾದರಿಯಲ್ಲಿ ಬೆಂಗಳೂರನ್ನು ನೋಡಿ ▸", "What worked elsewhere": "ಬೇರೆಡೆ ಏನು ಯಶಸ್ವಿಯಾಯಿತು",
    "Try this here ▸": "ಇದನ್ನು ಇಲ್ಲಿ ಪ್ರಯತ್ನಿಸಿ ▸", "What failed, and why (to avoid)": "ಏನು ವಿಫಲವಾಯಿತು ಮತ್ತು ಏಕೆ (ತಪ್ಪಿಸಲು)",
    "What Bengaluru is doing now": "ಬೆಂಗಳೂರು ಈಗ ಏನು ಮಾಡುತ್ತಿದೆ", "Tech, apps and tools": "ತಂತ್ರಜ್ಞಾನ, ಆ್ಯಪ್‌ಗಳು ಮತ್ತು ಸಾಧನಗಳು",
    "Laws and rules": "ಕಾನೂನುಗಳು ಮತ್ತು ನಿಯಮಗಳು", "Traditional practices to learn from": "ಕಲಿಯಬಹುದಾದ ಸಾಂಪ್ರದಾಯಿಕ ಪದ್ಧತಿಗಳು",
    "How sure we are": "ನಾವು ಎಷ್ಟು ಖಚಿತವಾಗಿದ್ದೇವೆ", "Planned spending, 2026-27": "ಯೋಜಿತ ವೆಚ್ಚ, 2026-27",
    "Planned vs actually spent (2023-24)": "ಯೋಜಿಸಿದ್ದು ಮತ್ತು ನಿಜವಾಗಿ ಖರ್ಚಾದದ್ದು (2023-24)",

    # city, constituencies and wards
    "The whole city": "ಇಡೀ ನಗರ", "Assembly constituencies": "ವಿಧಾನಸಭಾ ಕ್ಷೇತ್ರಗಳು", "People (2011)": "ಜನಸಂಖ್ಯೆ (2011)",
    "Per km²": "ಪ್ರತಿ ಚ.ಕಿ.ಮೀ.ಗೆ", "Near a frequent bus": "ಆಗಾಗ್ಗೆ ಬಸ್ ಬರುವ ನಿಲ್ದಾಣದ ಸಮೀಪ",
    "Pick a ward to see what it needs most and build a costed plan for it.":
        "ಒಂದು ವಾರ್ಡ್ ಆಯ್ಕೆಮಾಡಿ: ಅದಕ್ಕೆ ಹೆಚ್ಚು ಅಗತ್ಯವಿರುವುದನ್ನು ನೋಡಿ, ಮತ್ತು ವೆಚ್ಚ ಸಹಿತ ಯೋಜನೆಯೊಂದನ್ನು ರೂಪಿಸಿ.",
    "Colour the map by": "ನಕ್ಷೆಗೆ ಬಣ್ಣ ಇದರ ಪ್ರಕಾರ", "Live near a frequent bus stop": "ಆಗಾಗ್ಗೆ ಬಸ್ ಬರುವ ನಿಲ್ದಾಣದ ಸಮೀಪ ವಾಸಿಸುವವರು",
    "Live near any bus stop": "ಯಾವುದಾದರೂ ಬಸ್ ನಿಲ್ದಾಣದ ಸಮೀಪ ವಾಸಿಸುವವರು", "Find a ward by name…": "ಹೆಸರಿನಿಂದ ವಾರ್ಡ್ ಹುಡುಕಿ…",
    "What this ward needs most": "ಈ ವಾರ್ಡ್‌ಗೆ ಹೆಚ್ಚು ಅಗತ್ಯವಿರುವುದು", "Options ▸": "ಆಯ್ಕೆಗಳು ▸", "Combine issues": "ಸಮಸ್ಯೆಗಳನ್ನು ಜೋಡಿಸಿ",
    "Options for this ward, by topic": "ಈ ವಾರ್ಡ್‌ಗೆ ಆಯ್ಕೆಗಳು, ವಿಷಯವಾರು", "+ Add to plan": "+ ಯೋಜನೆಗೆ ಸೇರಿಸಿ",
    "This ward": "ಈ ವಾರ್ಡ್", "Typical ward": "ಸಾಮಾನ್ಯ ವಾರ್ಡ್", "Compared with the city": "ನಗರದೊಂದಿಗೆ ಹೋಲಿಕೆ", "Map": "ನಕ್ಷೆ",
    "This ward's plan": "ಈ ವಾರ್ಡ್‌ನ ಯೋಜನೆ", "Street dogs": "ಬೀದಿ ನಾಯಿಗಳು",
    "Food, energy and water in this ward (estimate)": "ಈ ವಾರ್ಡ್‌ನಲ್ಲಿ ಆಹಾರ, ಇಂಧನ ಮತ್ತು ನೀರು (ಅಂದಾಜು)", "Food and waste": "ಆಹಾರ ಮತ್ತು ಕಸ",
    "From satellites: trees, heat and people": "ಉಪಗ್ರಹಗಳಿಂದ: ಮರಗಳು, ಶಾಖ ಮತ್ತು ಜನರು",
    "Streets, lights, toilets and parks (mapped)": "ಬೀದಿಗಳು, ದೀಪಗಳು, ಶೌಚಾಲಯಗಳು ಮತ್ತು ಉದ್ಯಾನಗಳು (ನಕ್ಷೆಯಲ್ಲಿರುವಂತೆ)",
    "Try numbers for this ward: water, waste and dogs": "ಈ ವಾರ್ಡ್‌ಗೆ ಸಂಖ್ಯೆಗಳನ್ನು ಬದಲಿಸಿ ನೋಡಿ: ನೀರು, ಕಸ ಮತ್ತು ನಾಯಿಗಳು",

    # streets, you, trends and combine
    "Streets and bus stops": "ಬೀದಿಗಳು ಮತ್ತು ಬಸ್ ನಿಲ್ದಾಣಗಳು", "Busiest stops": "ಅತಿ ಹೆಚ್ಚು ಜನರು ಬಳಸುವ ನಿಲ್ದಾಣಗಳು",
    "How service is spread": "ಸೇವೆ ಹೇಗೆ ಹಂಚಿಹೋಗಿದೆ", "What one person can do": "ಒಬ್ಬ ವ್ಯಕ್ತಿ ಏನು ಮಾಡಬಹುದು", "Do this week": "ಈ ವಾರ ಮಾಡಿ",
    "My week": "ನನ್ನ ವಾರ", "Habits I could change": "ನಾನು ಬದಲಿಸಬಹುದಾದ ಅಭ್ಯಾಸಗಳು", "Your home": "ನಿಮ್ಮ ಮನೆ", "Our household": "ನಮ್ಮ ಮನೆ",
    "What we could do": "ನಾವು ಏನು ಮಾಡಬಹುದು", "Compare trends": "ಪ್ರವೃತ್ತಿಗಳನ್ನು ಹೋಲಿಸಿ",
    "Combine choices across the city": "ನಗರದಾದ್ಯಂತದ ಆಯ್ಕೆಗಳನ್ನು ಜೋಡಿಸಿ",
    "Everything linked: people, water, waste, traffic and power": "ಎಲ್ಲವೂ ಪರಸ್ಪರ ಸಂಬಂಧಿತ: ಜನರು, ನೀರು, ಕಸ, ಸಂಚಾರ ಮತ್ತು ವಿದ್ಯುತ್",
    "Choices that help several problems": "ಹಲವು ಸಮಸ್ಯೆಗಳಿಗೆ ನೆರವಾಗುವ ಆಯ್ಕೆಗಳು",

    # 2050
    "Bengaluru 2026 → 2050": "ಬೆಂಗಳೂರು 2026 → 2050", "Today and two futures": "ಇಂದು ಮತ್ತು ಎರಡು ಭವಿಷ್ಯಗಳು",
    "What the nexus means in a city like this": "ಇಂತಹ ನಗರದಲ್ಲಿ ಆಹಾರ–ಇಂಧನ–ನೀರಿನ ನಂಟು ಎಂದರೆ ಏನು", "Who pays for water": "ನೀರಿಗೆ ಯಾರು ಹಣ ತೆರುತ್ತಾರೆ",
    "A drought year (stress test)": "ಬರಗಾಲದ ವರ್ಷ (ಒತ್ತಡ ಪರೀಕ್ಷೆ)", "Normal year": "ಸಾಮಾನ್ಯ ವರ್ಷ", "Drought year": "ಬರಗಾಲದ ವರ್ಷ",
    "Who each strategy reaches, by spending group": "ಪ್ರತಿ ಕಾರ್ಯತಂತ್ರ ಯಾರನ್ನು ತಲುಪುತ್ತದೆ, ಖರ್ಚಿನ ಗುಂಪುಗಳ ಪ್ರಕಾರ", "Strategy": "ಕಾರ್ಯತಂತ್ರ",
    "If the grid gets cleaner": "ಗ್ರಿಡ್ ಸ್ವಚ್ಛವಾದರೆ", "Today's grid": "ಇಂದಿನ ಗ್ರಿಡ್", "Cleaner grid": "ಸ್ವಚ್ಛ ಗ್ರಿಡ್",
    "Risks not yet in the numbers": "ಇನ್ನೂ ಲೆಕ್ಕಕ್ಕೆ ಸೇರದ ಅಪಾಯಗಳು", "Eight strategies": "ಎಂಟು ಕಾರ್ಯತಂತ್ರಗಳು", "What changes": "ಏನು ಬದಲಾಗುತ್ತದೆ",
    "Greenhouse gas (Mt CO₂e a year)": "ಹಸಿರುಮನೆ ಅನಿಲ (ವರ್ಷಕ್ಕೆ Mt CO₂e)", "Over-pumped groundwater (MLD)": "ಮಿತಿಮೀರಿ ಎತ್ತಿದ ಅಂತರ್ಜಲ (MLD)",
    "Waste to landfill (t/day)": "ಭೂಭರ್ತಿಗೆ ಹೋಗುವ ಕಸ (ಟನ್/ದಿನ)", "Rooftop solar (MW)": "ಮೇಲ್ಛಾವಣಿ ಸೌರ ವಿದ್ಯುತ್ (MW)",
    "Tree cover (% of the city)": "ಮರಗಳ ಹೊದಿಕೆ (ನಗರದ %)", "Ground temperature on hot-season mornings (°C)": "ಬೇಸಿಗೆಯ ಬೆಳಿಗ್ಗೆ ನೆಲದ ತಾಪಮಾನ (°C)",
    "Each strategy on one card": "ಪ್ರತಿ ಕಾರ್ಯತಂತ್ರ ಒಂದೇ ಕಾರ್ಡ್‌ನಲ್ಲಿ",
    "How long each step holds (adaptive pathways)": "ಪ್ರತಿ ಹೆಜ್ಜೆ ಎಷ್ಟು ಕಾಲ ಸಾಕಾಗುತ್ತದೆ (ಹೊಂದಿಕೊಳ್ಳುವ ಮಾರ್ಗಗಳು)",
    "Water: the order the steps come in": "ನೀರು: ಹೆಜ್ಜೆಗಳು ಬರುವ ಕ್ರಮ", "Carbon: strategies added one by one": "ಇಂಗಾಲ: ಒಂದೊಂದಾಗಿ ಸೇರಿಸಿದ ಕಾರ್ಯತಂತ್ರಗಳು",

    # promises
    "Promised, and delivered?": "ಕೊಟ್ಟ ಭರವಸೆ, ಮಾಡಿದ ಕೆಲಸ?", "The timeline": "ಕಾಲಾನುಕ್ರಮ", "Order:": "ಕ್ರಮ:",
    "Most late first": "ಹೆಚ್ಚು ವಿಳಂಬವಾದವು ಮೊದಲು", "Oldest first": "ಹಳೆಯವು ಮೊದಲು", "Biggest cost rise first": "ವೆಚ್ಚ ಹೆಚ್ಚು ಏರಿದವು ಮೊದಲು",
    "By status": "ಸ್ಥಿತಿಯ ಪ್ರಕಾರ", "What happened, and sources": "ಏನಾಯಿತು, ಮತ್ತು ಮೂಲಗಳು", "What the record says": "ದಾಖಲೆಗಳು ಏನು ಹೇಳುತ್ತವೆ",
    "Show sector": "ವಲಯ ತೋರಿಸಿ", "All {n}": "ಎಲ್ಲಾ {n}", "First deadline {y}": "ಮೊದಲ ಗಡುವು {y}", "Current deadline {y}": "ಈಗಿನ ಗಡುವು {y}",
    "Planned ₹{a} crore; now ₹{b} crore": "ಯೋಜಿತ ₹{a} ಕೋಟಿ; ಈಗ ₹{b} ಕೋಟಿ",

    # guides
    "Steps": "ಹಂತಗಳು", "What you need": "ಬೇಕಾಗುವುದು", "Good and bad": "ಒಳಿತು ಮತ್ತು ಕೆಡುಕು", "Downsides and risks": "ನ್ಯೂನತೆಗಳು ಮತ್ತು ಅಪಾಯಗಳು",
    "Money downsides": "ಹಣಕಾಸಿನ ನ್ಯೂನತೆಗಳು", "What it costs": "ಎಷ್ಟು ವೆಚ್ಚವಾಗುತ್ತದೆ",
    "What it takes: from plan to finished": "ಏನು ಬೇಕಾಗುತ್ತದೆ: ಯೋಜನೆಯಿಂದ ಮುಕ್ತಾಯದವರೆಗೆ", "Where the money goes": "ಹಣ ಎಲ್ಲಿಗೆ ಹೋಗುತ್ತದೆ",
    "Part": "ಭಾಗ", "Share": "ಪಾಲು", "Amount": "ಮೊತ್ತ", "How sure": "ಎಷ್ಟು ಖಚಿತ", "Contract and money": "ಗುತ್ತಿಗೆ ಮತ್ತು ಹಣ",
    "Materials, equipment and people": "ಸಾಮಗ್ರಿಗಳು, ಉಪಕರಣಗಳು ಮತ್ತು ಕಾರ್ಮಿಕರು",
    "What it should cost, and what it is costing": "ಎಷ್ಟು ವೆಚ್ಚವಾಗಬೇಕು, ಮತ್ತು ಈಗ ಎಷ್ಟು ಆಗುತ್ತಿದೆ",
    "Paid elsewhere or in Bengaluru": "ಬೇರೆಡೆ ಅಥವಾ ಬೆಂಗಳೂರಿನಲ್ಲಿ ಪಾವತಿಸಿದ್ದು", "Cost per unit": "ಪ್ರತಿ ಘಟಕದ ವೆಚ್ಚ",
    "Why it usually runs late": "ಸಾಮಾನ್ಯವಾಗಿ ಏಕೆ ತಡವಾಗುತ್ತದೆ", "What to check as a resident": "ನಿವಾಸಿಯಾಗಿ ನೀವು ಏನು ಪರಿಶೀಲಿಸಬೇಕು",
    "Rules that apply": "ಅನ್ವಯವಾಗುವ ನಿಯಮಗಳು", "Where it has been done": "ಇದನ್ನು ಎಲ್ಲಿ ಮಾಡಲಾಗಿದೆ",
    "Traditional practices behind it": "ಇದರ ಹಿಂದಿನ ಸಾಂಪ್ರದಾಯಿಕ ಪದ್ಧತಿಗಳು", "From a source": "ಮೂಲದಿಂದ ಪಡೆದದ್ದು", "A ward": "ಒಂದು ವಾರ್ಡ್",
    "Try it: your home, a street, a ward or the whole city": "ಪ್ರಯತ್ನಿಸಿ: ನಿಮ್ಮ ಮನೆ, ಒಂದು ಬೀದಿ, ಒಂದು ವಾರ್ಡ್ ಅಥವಾ ಇಡೀ ನಗರ",

    # models, about and search
    "Models and data": "ಮಾದರಿಗಳು ಮತ್ತು ಮಾಹಿತಿ", "Models by topic": "ವಿಷಯವಾರು ಮಾದರಿಗಳು", "Models behind the 2050 view": "2050ರ ನೋಟದ ಹಿಂದಿನ ಮಾದರಿಗಳು",
    "Methods used across topics": "ಎಲ್ಲಾ ವಿಷಯಗಳಲ್ಲಿ ಬಳಸಿದ ವಿಧಾನಗಳು", "How fresh the sources are": "ಮೂಲಗಳು ಎಷ್ಟು ಇತ್ತೀಚಿನವು",
    "How solid the inputs are": "ಬಳಸಿದ ಅಂಕಿಅಂಶಗಳು ಎಷ್ಟು ವಿಶ್ವಾಸಾರ್ಹ", "Data": "ಮಾಹಿತಿ", "Source": "ಮೂಲ", "Year": "ವರ್ಷ",
    "About the Bengaluru Nexus Model": "Bengaluru Nexus Model ಬಗ್ಗೆ", "What it is": "ಇದು ಏನು", "In numbers": "ಸಂಖ್ಯೆಗಳಲ್ಲಿ", "Limits": "ಮಿತಿಗಳು",
    "Where this could go": "ಇದು ಮುಂದೆ ಏನಾಗಬಹುದು", "Next areas to add": "ಮುಂದೆ ಸೇರಿಸಬೇಕಾದ ವಿಷಯಗಳು",
    "What more data would unlock": "ಹೆಚ್ಚಿನ ಮಾಹಿತಿ ಸಿಕ್ಕರೆ ಏನು ಸಾಧ್ಯವಾಗುತ್ತದೆ", "Help build it": "ಇದನ್ನು ಬೆಳೆಸಲು ಕೈಜೋಡಿಸಿ",
    "Used it? Please let me know": "ಬಳಸಿದ್ದೀರಾ? ದಯವಿಟ್ಟು ನನಗೆ ತಿಳಿಸಿ", "How to cite": "ಉಲ್ಲೇಖಿಸುವುದು ಹೇಗೆ", "Contribute": "ಕೊಡುಗೆ ನೀಡಿ",
    "Search and explain": "ಹುಡುಕಿ ಮತ್ತು ಅರ್ಥ ತಿಳಿಯಿರಿ",

    # whole blocks in index.html
    "#kn_note": ("ಕನ್ನಡ ಆವೃತ್ತಿ ಸಿದ್ಧವಾಗುತ್ತಿದೆ. ಸದ್ಯಕ್ಕೆ ಮೆನುಗಳು, ಶೀರ್ಷಿಕೆಗಳು ಮತ್ತು ಗುಂಡಿಗಳು ಮಾತ್ರ ಕನ್ನಡದಲ್ಲಿವೆ; ಉಳಿದ ಪಠ್ಯ ಇನ್ನೂ ಇಂಗ್ಲಿಷ್‌ನಲ್ಲಿದೆ. "
                 "ಈ ಅನುವಾದವನ್ನು ಕೃತಕ ಬುದ್ಧಿಮತ್ತೆಯ (AI) ನೆರವಿನಿಂದ ಮಾಡಲಾಗಿದ್ದು, ಕನ್ನಡ ಬಲ್ಲವರ ಪರಿಶೀಲನೆಗೆ ಕಾಯುತ್ತಿದೆ. ತಪ್ಪು ಕಂಡರೆ "
                 f'<a href="{REPO}/issues/new?template=9_kannada_correction.yml" target="_blank" rel="noopener">ತಿದ್ದುಪಡಿ ಸೂಚಿಸಿ</a>.'),
    "#footer_1": ('ಪ್ರತಿ ಸಂಖ್ಯೆಯೂ ಅದರ ಮೂಲಕ್ಕೆ ಕೊಂಡಿ ಹೊಂದಿದೆ; "to verify" (ಪರಿಶೀಲಿಸಬೇಕಿದೆ) ಎಂದು ಗುರುತಿಸಿದವುಗಳನ್ನು ಇನ್ನೂ ಪರಿಶೀಲಿಸಲಾಗುತ್ತಿದೆ. '
                  "ಸಲಹೆಗಳನ್ನು ಪರಿಶೀಲಿಸಿ ನಿಯಮಿತ ನವೀಕರಣಗಳಲ್ಲಿ ಸೇರಿಸಲಾಗುತ್ತದೆ. ಇಲ್ಲಿನ ಅಂಕಿಅಂಶಗಳು ಸೂಚಕ ಮಾತ್ರ, ವೃತ್ತಿಪರ ಸಲಹೆಯಲ್ಲ: "
                  f'<a href="{REPO}/blob/main/DISCLAIMER.md" target="_blank" rel="noopener">ಹಕ್ಕು ನಿರಾಕರಣೆ</a> ನೋಡಿ. '
                  "ತುರ್ತು ಸಂದರ್ಭಗಳಿಗೆ ಇದನ್ನು ಬಳಸಬೇಡಿ: ಅಧಿಕೃತ ಎಚ್ಚರಿಕೆಗಳನ್ನು ಪಾಲಿಸಿ. ಕುಕೀಗಳು ಅಥವಾ ಟ್ರ್ಯಾಕರ್‌ಗಳಿಲ್ಲ; ನಿಮ್ಮ ಆಯ್ಕೆಗಳು ನಿಮ್ಮ ಬ್ರೌಸರ್‌ನಲ್ಲೇ ಉಳಿಯುತ್ತವೆ "
                  f'(<a href="{REPO}/blob/main/PRIVACY.md" target="_blank" rel="noopener">ಗೌಪ್ಯತೆ</a>).'),
    "#footer_2": (f'© 2026 Lipika Mallikarjuna · ಕೋಡ್ <a href="{REPO}" target="_blank" rel="noopener">AGPL-3.0 (ಮೂಲ ಕೋಡ್)</a> · ಪಠ್ಯ CC BY-SA 4.0 · '
                  "ವಾರ್ಡ್ ನಕ್ಷೆಗಳು © DataMeet (CC BY-SA) · ಬಸ್ ಮಾಹಿತಿ Vonter/bmtc-gtfs · ಮೂಲ ನಕ್ಷೆ © OpenStreetMap ಕೊಡುಗೆದಾರರು, © CARTO · "
                  '<a href="#/models">ಮಾದರಿಗಳು ಮತ್ತು ಮಾಹಿತಿ</a> · <a href="#/about">ಈ ತಾಣದ ಬಗ್ಗೆ</a> · '
                  'ಉಲ್ಲೇಖ: <a href="https://doi.org/10.5281/zenodo.24698519" target="_blank" rel="noopener">doi:10.5281/zenodo.24698519</a>'),
}

if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "site", "i18n", "kn.json")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8") as f: json.dump(K, f, ensure_ascii=False, indent=1)
    print(f"wrote {out}: {len(K)} strings")
