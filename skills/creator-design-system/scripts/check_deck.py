"""Brand check for a deck built with build_deck.py.

Usage:
  python check_deck.py plan.json

Reports, in plain language:
  ERRORS   - must be fixed before handing over (text over capacity, structure)
  TO CHECK - things the marketer must replace or confirm (samples, images, numbers), and everything
             outside CDS 2.0 (colours, type sizes, fonts, red and violet use) with the CDS alternative
Exit code 1 if there are errors.
"""
import json
import sys
from pptx import Presentation
from deck_common import (FIXED_LABELS, walk, text_slots, sample_images, capacity, fit_text, fit_fixed, fit_note, screen_regions, slot_role,
                         DIVIDER_SLIDE, CLOSING_SLIDES, plan_deck, deck_path, master_index, master_slide)

COVERS = {1, 32, 33}
NUMBER_SLIDES = {5: "stat and its source", 20: "three numbers and their sources",
                 24: "result numbers", 42: "four outcome numbers and their sources",
                 43: "funnel counts", 21: "bar values (bars are shapes: resize by hand)",
                 41: "line values (lines are shapes: redraw by hand)", 22: "chart data",
                 27: "current prices", 19: "current certifications",
                 47: "numbers", 48: "rating (move the marker; edit the chart in Show)", 49: "cost figures",
                 51: "table figures (edit the table in Show)", 52: "percentages (edit each ring's chart data in Show)",
                 53: "chart data (edit in Show)", 55: "numbers and chart data (edit in Show)", 56: "current prices",
                 57: "bar values (bars are shapes: resize by hand)"}
# master-deck layouts whose numbers, logos or media need the marketer's confirmation
MASTER_NOTES = {
    "nums": "confirm every number and its source", "growth": "confirm the numbers and their source",
    "results": "confirm the results and their source", "sourced": "confirm the figure and its source",
    "sourced2": "confirm the figures and their source", "analyst": "confirm the analyst quote, report and year",
    "scale": "confirm the numbers", "table": "confirm the table figures", "case": "confirm the customer story and numbers with the customer",
    "quote": "confirm the quote and who said it", "logos": "only show customer or partner logos you have permission to use",
    "video": "the video is a placeholder (play button in the picture); add the real video in Zoho Show",
    "custom-build": "this slide's click-by-click animation isn't in the converted slide; add the builds in Zoho Show or keep it static",
}


def check_classic(plan, prs, errors, checks):
    order = [s["source"] for s in plan["slides"]]
    if DIVIDER_SLIDE in order:
        errors.append("Slide 31 (the divider) is still in the deck. Remove it.")
    if order and order[0] not in COVERS:
        errors.append(f"The deck should open with a cover (1, 32 or 33), not slide {order[0]}.")
    if order and order[-1] not in CLOSING_SLIDES:
        errors.append(f"The deck should close with 30 (Thank you) or 46 (Questions), not slide {order[-1]}.")
    if len([n for n in order if n in COVERS]) > 1:
        errors.append("More than one cover slide.")
    if 16 in order:
        checks.append("Slide 16 (AI) is included: keep it only if this deck is about AI (violet is for AI and partner content).")
    for pos, item in enumerate(plan["slides"], 1):
        n = item["source"]
        slide = prs.slides[n - 1]
        by_id = {}
        for sh in walk(slide.shapes):          # ids can repeat (a page number may share one): keep the first, as the inventory does
            by_id.setdefault(sh.shape_id, sh)
        new = {int(k): v for k, v in item.get("text", {}).items()}
        for sid, text in sorted(new.items(), key=lambda kv: by_id[kv[0]].top):
            sh = by_id[sid]
            r = fit_text(slide, sh, text, apply=True)     # same adaptation build_deck makes (in memory only)
            if r is None:
                errors.append(f"Slide {pos} (source {n}): text in slot {sid} is {len(text)} characters; it holds about {capacity(sh)}. "
                              "Even with the free space and two type sizes smaller it doesn't fit; shorten it (ask the person first).")
            elif r["steps"] or r["grow"]:
                checks.append(f"Slide {pos} (source {n}): slot {sid}: {fit_note(r)}, to suit the content. Look at it in place.")
        regions = screen_regions(n, slide)
        roles = {sh.shape_id: slot_role(n, slide, sh, regions) for sh in text_slots(slide)}
        if any(r == "screen" for r in roles.values()):
            checks.append(f"Slide {pos} (source {n}): the product screen is a drawn sample. Replace it with a real screenshot, or keep it only if it fits the story.")
        left = [sh.text_frame.text.strip() for sh in text_slots(slide)
                if sh.shape_id not in new and roles[sh.shape_id] == "content"]
        if left:
            short = "; ".join(t.replace("\n", " / ")[:40] for t in left[:4])
            checks.append(f"Slide {pos} (source {n}): {len(left)} slot(s) still have sample text — {short}{' …' if len(left) > 4 else ''}")
        imgs = sample_images(slide)
        if imgs:
            checks.append(f"Slide {pos} (source {n}): replace {len(imgs)} sample photo(s) with Replace image.")
        if n in NUMBER_SLIDES:
            checks.append(f"Slide {pos} (source {n}): confirm the {NUMBER_SLIDES[n]}. Never publish a number without a source.")


def check_master(plan, prs, errors, checks):
    topic = plan.get("topic", "default")
    labels = [s["source"] for s in plan["slides"] if "source" in s]
    layouts = {lab: master_slide(lab)["layout"] for lab in labels}
    first = plan["slides"][0] if plan["slides"] else {}
    if "source" in first and layouts[first["source"]] not in ("cover", "section", "statement", "topic"):
        checks.append(f"The deck opens with {first['source']} ({layouts[first['source']]}). A deck usually opens on a cover or a statement slide.")
    for pos, item in enumerate(plan["slides"], 1):
        if "new" in item:
            from deck_new import validate_new
            checks.extend(validate_new(item["new"], topic, f"Slide {pos} (new)"))
            checks.append(f"Slide {pos} (new): a new slide built from CDS 2.0. Show it to the design team before it goes out.")
            continue
        lab = item["source"]
        info = master_slide(lab)
        slide = prs.slides[master_index(lab)]
        by_id = {}
        for sh in walk(slide.shapes):
            by_id.setdefault(sh.shape_id, sh)
        slots = {sl["id"]: sl for sl in info["slots"]}
        new = {int(k): v for k, v in item.get("text", {}).items()}
        for sid, text in new.items():
            if sid not in slots:
                errors.append(f"Slide {pos} ({lab}): no text slot {sid}. Slots: {', '.join(str(k) for k in slots)}.")
                continue
            sh = by_id[sid]
            r = fit_fixed(sh, text, slots[sid]["room_pt"], apply=True)
            if r is None:
                errors.append(f"Slide {pos} ({lab}): text in slot {sid} is {len(text)} characters; the space holds about {slots[sid]['max_chars']}. "
                              "Even two type sizes smaller it doesn't fit the space in the artwork; shorten it (ask the person first).")
            elif r["steps"] or r["grow"]:
                checks.append(f"Slide {pos} ({lab}): slot {sid}: {fit_note(r).replace(' (blocks below moved down)', '')}, to suit the content. Look at it in place.")
        left = [sl["sample"].strip() for sid, sl in slots.items() if sid not in new and sl["role"] in ("content", "source")
                and sl["sample"].strip().lower() not in FIXED_LABELS]
        if left:
            short = "; ".join(t.replace("\n", " / ")[:40] for t in left[:4])
            checks.append(f"Slide {pos} ({lab}): {len(left)} slot(s) still have sample text — {short}{' …' if len(left) > 4 else ''}")
        if any(sl["role"] == "screen" for sl in slots.values()):
            checks.append(f"Slide {pos} ({lab}): the product screen in the artwork is a drawn sample; keep it only if it matches the story.")
        if any(sl["role"] == "source" and sid not in new for sid, sl in slots.items()):
            checks.append(f"Slide {pos} ({lab}): the source line is the master deck's; change it if your numbers come from elsewhere.")
        note = MASTER_NOTES.get(info["layout"])
        if note:
            checks.append(f"Slide {pos} ({lab}, {info['layout']}): {note}.")
        for o in info.get("off_system", []):
            checks.append(f"Slide {pos} ({lab}): outside CDS 2.0 in the master slide itself — {o}")
        if topic not in ("ai", "partner") and info.get("violet"):
            checks.append(f"Slide {pos} ({lab}): this slide uses violet, which is for AI and partner content. Keep it only if this deck is about AI or a partner.")


def main(plan_path):
    plan = json.load(open(plan_path))
    kind = plan_deck(plan)
    prs = Presentation(deck_path(kind))
    errors, checks = [], []
    labels = [s["source"] for s in plan["slides"] if "source" in s]
    if len(set(labels)) != len(labels):
        errors.append("Each source slide can appear once.")
    (check_master if kind == "master" else check_classic)(plan, prs, errors, checks)

    print("BRAND CHECK")
    print("Errors:" if errors else "Errors: none")
    for e in errors:
        print("  ✗", e)
    print("To check before sending:" if checks else "To check: none")
    for c in checks:
        print("  •", c)
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
