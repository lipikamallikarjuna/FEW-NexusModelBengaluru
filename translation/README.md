# Kannada translation

The site is written in English and can show Kannada. Untranslated text stays in English, so a page is never broken or half-empty.

## How it works

- `site/js/i18n.js` loads `site/i18n/kn.json` when the reader chooses Kannada and swaps the English on the page for the Kannada. Text built from numbers uses slots, so "First deadline {y}" is translated once and the year fills in. Numbers stay in the usual digits.
- `translation/kn_strings.py` is the source of the Kannada. Edit it there, then run `python3 translation/kn_strings.py` to rewrite `site/i18n/kn.json`.
- `translation/glossary_kn.csv` fixes how recurring terms are translated (ward, groundwater, lake, wet waste, street dog and so on), so the same word is used everywhere. Where people in Bengaluru say the English word (borewell, tanker, ward), the glossary keeps it.
- Source titles, citations, links, agency names and official ward names are not translated.
- No web font is loaded: phones and computers already have Kannada fonts, so the site still fetches nothing from a font service.

## The language button

The ಕನ್ನಡ / English button is in the header for everyone (`KN_PUBLIC = true` in `site/js/i18n.js`), and the site always opens in English; a reader's choice lasts while their browser tab is open. A link can also pick the language with `?lang=kn` or `?lang=en`. Until a fluent reader has reviewed the glossary and the phase 1 sheet, Kannada pages carry a notice that the translation was drafted with AI assistance and is being reviewed, with a link to the "Kannada correction" form.

## How we make sure it is right

1. **Glossary first.** A fluent reader approves `glossary_kn.csv` (change `status` from `draft` to `approved`, and fix the Kannada where needed) before more text is translated.
2. **Automatic checks** (`python3 tools/check_translation.py`, also run by `pytest`). Errors stop a push: a changed or missing number, rupee amount or percentage; a lost slot, link or symbol; an empty line. Warnings go to the reviewer: a line still mostly in English, a glossary term not used, a line much shorter or longer than usual.
3. **Human review.** `review_kn_phase1.csv` lists every English line next to its Kannada with columns to mark it right or offer better Kannada. It opens in Excel or Google Sheets.
4. **An independent second translation.** For the long text (phases 2 to 4), a second system such as AI4Bharat's IndicTrans2 translates the same English; lines where the two disagree in meaning go to the reviewer first.
5. **Corrections from readers** through the "Kannada correction" form on GitHub.

## Phases

1. Interface: menus, headings, buttons, topic names and descriptions, the footer. Done (239 lines), awaiting review.
2. The home, ward and topic pages: headline numbers, ward needs, the "Try it" panels.
3. Guides, promises, practices and cases (`site/data/content.json`, about 30,000 words), through a `content.kn.json` written by the authoring pipeline.
4. The long explanations (models, "How it works" pop-ups, the About page).
