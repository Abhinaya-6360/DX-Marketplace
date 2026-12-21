"""Build a marketer's deck from a CDS 2.0 source deck.

Usage:
  python build_deck.py plan.json output.pptx

Master deck (S001–S258, references/master-deck-slots.json) — use it first:
{
  "topic": "default",                 # default | ai | partner (violet is for ai and partner only)
  "slides": [
    {"source": "S002", "text": {"4": "Approvals, automated"}, "talk": "Open with the customer's world."},
    {"source": "S083"},
    {"new": {...}},                   # a slide the master deck doesn't have, built from CDS 2.0 (see deck_new.py)
    {"source": "S258"}
  ]
}
Classic deck (59 slides, references/deck-slots.json): sources are numbers 1–59 instead.

- "source" is the master label (S001–S258) or, for the classic deck, the slide number. One deck per plan.
  Slides appear in plan order; every slide not listed is removed.
- "text" maps shape id (from master-deck-slots.json, or deck_inventory.py) to new text. Use "\\n" for a new
  paragraph. Formatting comes from the first run of the matching paragraph, so fonts, sizes and colours
  stay on-brand. Shapes not listed keep their sample text.
  The layout adapts to the content. Master slides: the artwork is one picture, so a box grows only into the
  clear space Figma leaves under it, then steps down one or two type sizes. Classic slides: a box grows into
  free space below (the blocks under it move down), then steps down. Past that, check_deck.py asks you to shorten it.
- "new" builds a slide from CDS 2.0 tokens (deck_new.py); anything outside CDS is listed under To check.
- "talk" is added to the speaker notes under the slide's own note.
"""
import copy
import json
import sys
from pptx import Presentation
from deck_common import walk, fit_text, fit_fixed, fit_note, plan_deck, deck_path, master_index, master_slide


def set_text(shape, new_text):
    tf = shape.text_frame
    paras = tf.paragraphs
    lines = new_text.split("\n")
    # keep one template paragraph per new line (reuse the last one when there are more lines)
    templates = [copy.deepcopy(p._p) for p in paras]
    txBody = tf._txBody
    for p in list(paras):
        txBody.remove(p._p)
    for i, line in enumerate(lines):
        p_el = copy.deepcopy(templates[min(i, len(templates) - 1)])
        txBody.append(p_el)
    for p, line in zip(tf.paragraphs, lines):
        runs = p.runs
        if runs:
            runs[0].text = line
            for r in runs[1:]:
                r._r.getparent().remove(r._r)
        else:
            p.text = line


def blank_layout(prs):
    return min(prs.slide_layouts, key=lambda l: len(l.placeholders))


def main(plan_path, out_path):
    plan = json.load(open(plan_path))
    from check_system import guard; guard(plan, sys.argv, kind="deck")
    kind = plan_deck(plan)
    topic = plan.get("topic", "default")
    prs = Presentation(deck_path(kind))
    slides = list(prs.slides)
    index = (lambda src: master_index(src)) if kind == "master" else (lambda src: int(src) - 1)
    wanted = [s["source"] for s in plan["slides"] if "source" in s]
    if len(set(wanted)) != len(wanted):
        sys.exit("Each source slide can appear once. Duplicate slides in Zoho Show after import.")

    order = []                                   # sldId elements in plan order
    sld_ids = list(prs.slides._sldIdLst)
    for pos, item in enumerate(plan["slides"], 1):
        if "new" in item:
            if kind != "master":
                sys.exit(f"Slide {pos}: new slides are built on the master deck. Use S001–S258 sources in this plan.")
            from deck_new import add_new_slide
            slide, issues = add_new_slide(prs, blank_layout(prs), item["new"], topic, f"Slide {pos} (new)")
            for i in issues:
                print(f"  to check: {i}")
            order.append(prs.slides._sldIdLst[-1])
            continue
        src = item["source"]
        slide = slides[index(src)]
        order.append(sld_ids[index(src)])
        rooms = {sl["id"]: sl["room_pt"] for sl in master_slide(src)["slots"]} if kind == "master" else {}
        by_id = {}
        for sh in walk(slide.shapes):          # ids can repeat (a page number may share one): keep the first, as the inventory does
            by_id.setdefault(sh.shape_id, sh)
        top = lambda kv: by_id[int(kv[0])].top if int(kv[0]) in by_id else 0
        for sid, text in sorted(item.get("text", {}).items(), key=top):   # top to bottom, so moves add up
            sh = by_id.get(int(sid))
            if sh is None or not sh.has_text_frame or (kind == "master" and int(sid) not in rooms):
                sys.exit(f"Slide {src}: no text slot with id {sid}")
            sample = sh.text_frame.text
            set_text(sh, text)
            # the layout adapts to the content: grow into free space, then step down the type sizes
            if kind == "master":
                r = fit_fixed(sh, text, rooms[int(sid)], apply=True, sample=sample)
            else:
                r = fit_text(slide, sh, text, apply=True, sample=sample)
            if r and (r["steps"] or r["grow"]):
                print(f"  layout: slide {src} slot {sid}: {fit_note(r)}")
        if item.get("talk"):
            nf = slide.notes_slide.notes_text_frame
            nf.text = (nf.text + "\n\nTalk track: " if nf.text else "Talk track: ") + item["talk"]

    # reorder and drop
    sldIdLst = prs.slides._sldIdLst
    for el in list(sldIdLst):
        if all(el is not k for k in order):
            prs.part.drop_rel(el.rId)
        sldIdLst.remove(el)
    for el in order:
        sldIdLst.append(el)
    for n, slide in enumerate(prs.slides, 1):       # page numbers are live fields; store the right value for viewers that don't update them
        for t in slide._element.iter("{http://schemas.openxmlformats.org/drawingml/2006/main}fld"):
            if t.get("type") == "slidenum":
                for tx in t.iter("{http://schemas.openxmlformats.org/drawingml/2006/main}t"):
                    tx.text = str(n)
    prs.save(out_path)
    print(f"Saved {out_path}: {len(order)} slides ({kind} deck) — " + ", ".join(str(i.get("source", "new")) for i in plan["slides"]))


if __name__ == "__main__":
    import os; os.environ["CDS_ALLOW_VIOLATION"] = "1" if "--allow-violation" in sys.argv else os.environ.get("CDS_ALLOW_VIOLATION", ""); sys.argv = [x for x in sys.argv if x != "--allow-violation"]
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
