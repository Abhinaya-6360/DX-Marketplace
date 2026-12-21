# Decks for Zoho Show

Every deck starts from the **Zoho Creator master deck 2026**:
`assets/deck/CDS-2.0-Creator-Master-Deck-2026.pptx`, 258 slides (S001–S258) converted from the
CDS-2.0 Figma file (the source of truth, page "Master deck 2026 · All slides"). Each slide is the Figma
artwork as one picture, with every text layer on top as editable Zoho Puvi text at its exact Figma
position. Its slots are in `references/master-deck-slots.json`; you can see every slide in
`assets/deck/master-previews/sheet-01.jpg` … `sheet-09.jpg` (30 labelled thumbnails each).

The 258 slides are the foundation, not a cage. Start every deck from them wherever one fits. When the
story needs something they don't have, build a new slide from CDS 2.0 (tokens in
`design-system/tokens.json`, rules in `references/`) with a `"new"` entry in the plan. Anything outside
CDS 2.0 — an off-palette colour, a type size off the scale, another font, red or violet outside their
allowed uses — is never allowed silently: check_deck lists it under "To check" with the CDS 2.0
alternative, and you tell the person.

The older 59-slide deck (`CDS-2.0-Creator-Deck-All-Slides.pptx`, the "classic deck") is still there,
described at the end. Use it only when someone asks for it. One deck per plan.

## Workflow (master deck)

1. **Get the brief.** Audience, goal, the one message, length (minutes or slides), date, presenter, and
   any real numbers, quotes, screenshots or photos. Ask for what's missing in one message; don't guess facts.
2. **Find the slides.** `python scripts/deck_inventory.py master` prints all 258 with layout and title;
   look at the contact sheets for the ones that fit. Keep the flow problem → product → proof → close,
   open on a cover or statement slide (S003 is the cover) and close on S258 (Thank you) or a question slide.
3. **Read the slots.** `python scripts/deck_inventory.py S003 S045 …` prints each slide's text slots:
   shape id, sample text, size, max characters, role, and `room_pt` (clear space under the box inside
   the artwork). Write new text for every `content` slot, under its max. `label` slots (small caps tags)
   and `source` lines change only when the content does; `screen` slots are text inside a drawn product
   screen — leave them unless the screen changes. The footer (logo, zoho.com/creator, page number) is
   not a slot; the page number numbers itself.
4. **Write plan.json** (format in `scripts/build_deck.py`): `{"topic": "default", "slides": [{"source":
   "S003", "text": {"<id>": "…"}, "talk": "…"}, …]}`. Set `"topic": "ai"` or `"partner"` for AI or partner
   decks (violet is only for those). For a slide the master deck doesn't have, use `{"new": {…}}` (format in
   `scripts/deck_new.py`): CDS text styles, colour tokens, cards, one red button, the master footer.
5. **Build:** `python scripts/build_deck.py plan.json <name>.pptx`
6. **Check:** `python scripts/check_deck.py plan.json`. Fix every error and rebuild.
7. **Hand over** the .pptx with: how to import (Zoho Show → Import), and the "To check" list in plain
   language, grouped by slide — including everything outside CDS 2.0 and its CDS alternative.

## Master deck rules

- The artwork is a picture: nothing in it moves. A text box grows only into its `room_pt`, then the type
  steps down at most two sizes (never under 12 pt). Past that check_deck reports an error: shorten the
  text, after asking the person. Never add text boxes on a master slide.
- To change a picture, chart, logo or icon in the artwork, the person edits the slide in Show (or the
  design team updates Figma). Say so under To check; don't fake it with shapes on top.
- Numbers, quotes, analyst claims, customer stories and logos: only what the person gave, with a source.
  check_deck flags these layouts (nums, growth, results, sourced, analyst, case, quote, logos, table, scale).
- Video slides (13) are placeholders with a play button; the real video goes in Show.
- Custom-build slides (S083, S087, S099, S101, S102, S104) animate click by click in the master deck; the
  converted slides are static. The animation is described in each slide's speaker notes.
- Violet: slides that use it are marked `"violet": true` in master-deck-slots.json; use them only in AI or
  partner decks. Red only on the main call to action.
- The skill's copy of the master deck is on CDS 2.0 where Figma wasn't: type sizes snapped to the CDS
  scale (display numbers at most 88 px), Zoho Puvi only, CDS colours, and the CDS `star` icon for ★
  (S093–S095). The contact sheets show the Figma originals, so some type there looks larger.
- Each source slide once per deck. For a second copy, duplicate it in Show.
- Talk tracks go in the speaker notes under the slide's own note (master slide, layout, Figma link).

---

# Classic deck (59 slides)

`assets/deck/CDS-2.0-Creator-Deck-All-Slides.pptx` — the 58 slides marketers had in Zoho Show before the
master deck (30 standard + 15 extras + 13 infographics), plus slide 31, a divider that never stays in a
finished deck. Plans for it use numbers (1–59) as sources. Use it only when asked.

## Workflow (classic deck)

1. **Get the brief.** Audience, goal, the one message, length (minutes or slides), date,
   presenter, and any real numbers, quotes, screenshots or photos. Ask for what's missing
   in one message; don't guess facts.
2. **Pick an outline** below and adjust it to the brief. Keep the standard flow:
   problem → product → proof → close. One cover, one close.
3. **Read the slots.** `references/deck-slots.json` lists every slide's text slots with their
   shape id, sample text and max characters. For the slides you chose, write the new text
   for each slot, under its max. Skip a slot only if its sample still fits the story.
4. **Write plan.json** (format in `scripts/build_deck.py`) with slides in order, the text by
   shape id, and a one- or two-sentence talk track per slide.
5. **Build:** `python scripts/build_deck.py plan.json <name>.pptx`
6. **Check:** `python scripts/check_deck.py plan.json`. Fix every error and rebuild.
7. **Hand over** the .pptx with: how to import (Zoho Show → Import), and the "To check"
   list from the check, in plain language, grouped by slide.

Run the scripts from the skill's `scripts/` folder (they find the source deck themselves).
To check the look, render slides to images with LibreOffice (`soffice --headless
--convert-to pdf`) and view them.

## The slides (classic)

Standard 1–30 (in order): 1 Cover · 2 Agenda · 3 Section divider · 4 Full-bleed statement ·
5 Problem · 6 Problem and solution · 7 Overview (six capabilities) · 8 Three ways to start ·
9 Text + image · 10 Timeline (five steps) · 11 Roadmap (by quarter) · 12 Feature list ·
13 Video · 14 Callouts (parts of a screen) · 15 Platform orbit · 16 AI (Zia) — AI decks only ·
17 Mobile app · 18 Integrations · 19 Security and compliance · 20 Three points (numbers) ·
21 Bar chart · 22 Donut chart · 23 Team · 24 Testimonial · 25 Case study · 26 Logo wall ·
27 Pricing · 28 Demo · 29 Next steps · 30 Thank you (closing, Zoho logo).

31 is the divider between standard and extras. It never stays in a finished deck.

Extras 32–46: 32 Event opener (replaces the cover) · 33 Title on photo (replaces the cover) ·
34 Section divider · dark · 35 Solution (three pillars) · 36 Use cases · 37 Before and after ·
38 Product · Midnight · 39 Screenshot on pattern · 40 Layers · 41 Line chart · 42 ROI ·
43 Funnel · 44 Comparison table (Creator against three alternatives) · 45 Pull quote ·
46 Questions (closing, big question mark).

Infographics 47–59: 47 Stepped stats · 48 Rating gauge · 49 Cost breakdown · 50 SWOT ·
51 Data table · 52 Progress rings · 53 Overview with chart · 54 Three points as bubbles ·
55 KPI dashboard (bar and line chart) · 56 Pricing plans · 57 Bar chart with a highlight ·
58 Partners (partner content only) · 59 Matrix (where we fit).
Use an infographic when the brief has real numbers, a comparison or a structure to show;
it replaces a plain text slide, never adds filler.

## Story outlines (classic deck)

| Deck | Slides, in order |
| --- | --- |
| Product or feature launch | 1 · 5 · 6 · 12 or 14 · 8 · 54 · 20 or 47 · 24 · 28 · 29 · 30 |
| Customer pitch | 1 · 2 · 5 · 6 · 53 · 59 · 15 · 18 · 19 · 24 or 25 · 26 · 56 or 27 · 49 · 29 · 30 |
| Webinar or event talk | 32 · 2 · 3 · 4 · 9 · 10 · 13 · 23 · 46 |
| Internal update | 1 · 2 · 55 · 11 · 52 · 51 or 57 · 50 · 29 · 30 |
| Partner (Powered by Zoho Creator) | 1 · 5 · 35 · 36 · 25 · 58 · 45 · 28 · 30 |
| Business case or QBR | 1 · 5 · 55 · 51 · 49 · 42 · 48 · 29 · 30 |

Add 16 (AI) only to decks about AI. Use 3 (or 34 on dark decks) before each section in
decks longer than about 12 slides.

## Deck rules (classic)

- Text: aim for each slot's max. The layout adapts when text runs longer: build_deck grows the
  box into free space below it (the blocks stacked under it move down with it; inside a card the
  card keeps its padding so a row of cards stays equal), then steps the type down at most two of
  the deck's sizes (60, 44, 40, 36, 28, 24, 20, 18, 16, 14, 12 pt; never under 12 pt), and keeps
  titles to three lines. With less text than the sample the blocks under it close up, so a
  title keeps its normal gap to the paragraph below. It prints each change as a `layout:` line and check_deck lists it under
  To check. If it still doesn't fit, check_deck reports an error: shorten it, after asking the
  person. Never add text boxes.
- Colour: theme colours only. Red only on the main call to action. Violet only for AI and
  partner content.
- Numbers on 5, 20, 24, 42, 43, 47–57 and charts: use only numbers the marketer gave, with a source.
  Otherwise leave the sample and flag it.
- Charts: 22, 48, 52, 53 and 55 and the tables on 44 and 51 are real charts and tables, editable
  in Show. The bars on 21 and 57 and the lines on 41 are shapes; resize them only if asked,
  otherwise flag them. Move the marker on 48 to the rating.
- Samples to flag: "Photo (replace)" images, product screens drawn with shapes (8, 12, 14,
  17, 28, 38, 39), partner and customer logos (18, 25, 26, 58), prices (27, 56), cost figures (49), certifications (19),
  presenter details (1, 30).
- Each source slide can be used once. If the story needs a second copy, tell the marketer to
  duplicate it in Show.
