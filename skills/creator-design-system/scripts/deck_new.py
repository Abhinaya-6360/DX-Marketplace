"""New slides for the master deck, built only from CDS 2.0 (tokens.json), with every value outside it flagged.

When a deck needs a slide the 258 master slides don't have, describe it in the plan instead of a source:

  {"new": {
     "background": "base/white",            # a colour token, or a linear gradient: brand-depth, midnight, ai, soft-blue, soft-violet, soft-yellow
     "elements": [
       {"type": "text", "text": "Approvals, automated", "style": "h2/semibold", "colour": "role/text/body",
        "x": 120, "y": 130, "w": 1680, "h": 80, "align": "left"},
       {"type": "card", "fill": "blue/10", "radius": "large", "stroke": "grey/40", "x": 120, "y": 300, "w": 820, "h": 520},
       {"type": "button", "text": "Start free trial", "x": 120, "y": 880, "w": 320, "h": 72},
       {"type": "line", "colour": "grey/40", "x": 120, "y": 260, "w": 1680},
       {"type": "image", "path": "/path/screenshot.png", "x": 1000, "y": 300, "w": 800, "h": 520}
     ],
     "footer": true,                       # the master deck's footer: Creator logo, zoho.com/creator, page number
     "talk": "One or two sentences for the speaker notes."}}

Positions and sizes are Figma px on the 1920x1080 master grid (1 px = 0.5 pt); keep 120 px side margins,
titles at y 130 like the master slides. Text styles are the CDS ones (h1-h6, display, text-*), colours
are token names, radius is xs/small/medium/large/full. A button is the main call to action: red/90,
white text, radius xs, one per slide. Raw values (a hex colour, a px size, another font) still render,
but each one is reported under "To check" with the CDS alternative.
"""
import json
import re
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Emu, Pt
from deck_common import SKILL_DIR

PX = 6350
TOK = json.load(open(SKILL_DIR / "design-system" / "tokens.json"))
COLOURS = {k: v.lower() for k, v in TOK["colour"].items()}
COLOURS.update({f"role/{k}": v["value"].lower() for k, v in TOK["role"].items()})
STYLES = TOK["textStyles"]
SCALE = sorted({v["size"] for v in STYLES.values()})
RADIUS = TOK["radius"]
LINEAR = {k: v["css"] for k, v in TOK["gradients"].items() if v["css"].startswith("linear-gradient")}
FOOTER = {"logo_light": SKILL_DIR / "assets" / "deck" / "master-footer-logo.png",
          "logo_dark": SKILL_DIR / "assets" / "deck" / "master-footer-logo-white.png"}


def _cs():
    import check_system
    return check_system


def colour(value, issues, where, what="colour"):
    """A token name or hex -> '#rrggbb'. Anything outside CDS is reported with the nearest token."""
    v = str(value).strip()
    if v.lower() in COLOURS:
        return COLOURS[v.lower()]
    if f"role/{v.lower()}" in COLOURS:
        return COLOURS[f"role/{v.lower()}"]
    cs = _cs()
    if re.fullmatch(r"#?[0-9a-fA-F]{6}", v):
        h = cs.norm("#" + v.lstrip("#"))
        if h not in cs.ALLOWED:
            k = cs.nearest(h)
            issues.append(f"{where}: {what} {h} isn't a CDS 2.0 colour. Use {k} ({COLOURS[k]}).")
        return h
    issues.append(f"{where}: {what} '{v}' isn't a CDS 2.0 colour token. Use a name from tokens.json (e.g. grey/160, blue/100).")
    return COLOURS["grey/160"]


def text_style(el, issues, where):
    """(size_px, line_px, weight, letter_spacing_pct) from a CDS text style; raw sizes are flagged."""
    name = el.get("style")
    if name in STYLES:
        s = STYLES[name]
        ls = float(str(s.get("letterSpacing", "0%")).rstrip("%") or 0)
        return s["size"], s["lineHeight"], s["weight"], ls
    size = el.get("size")
    if name:
        issues.append(f"{where}: text style '{name}' isn't in CDS 2.0. Use one of h1–h6, display/xl, display/l, text-xl/large/medium/regular/small (e.g. h2/semibold).")
    if size is None:
        return 40, 48, "regular", 0
    size = float(size)
    if size not in SCALE:
        near = min(SCALE, key=lambda s: abs(s - size))
        issues.append(f"{where}: type size {size:g}px is off the CDS 2.0 scale. Use {near}px (a CDS text style).")
    return size, round(size * 1.2), el.get("weight", "regular"), 0


def _fill(shape, hexcol):
    shape.fill.solid()
    shape.fill.fore_color.rgb = RGBColor.from_string(hexcol.lstrip("#").upper())


def _gradient(slide, css, prs):
    m = re.match(r"linear-gradient\(\s*(\d+)deg\s*,\s*(#[0-9a-fA-F]{6})\s*,\s*(#[0-9a-fA-F]{6})\s*\)", css)
    bg = slide.background.fill
    bg.gradient()
    bg.gradient_angle = (int(m.group(1)) - 90) % 360 if m else 0
    stops = bg.gradient_stops
    stops[0].color.rgb = RGBColor.from_string(m.group(2)[1:].upper())
    stops[0].position = 0
    stops[1].color.rgb = RGBColor.from_string(m.group(3)[1:].upper())
    stops[1].position = 1.0
    return m.group(2).lower(), m.group(3).lower()


def _text(slide, el, issues, where, bg_hexes, topic):
    size, line, weight, ls = text_style(el, issues, where)
    if el.get("font") and not str(el["font"]).startswith("Zoho Puvi"):
        issues.append(f"{where}: font '{el['font']}' isn't in CDS 2.0. Use Zoho Puvi.")
    col = colour(el.get("colour", "role/text/body"), issues, where)
    cs = _cs()
    if cs.is_violet(col) and topic not in ("ai", "partner"):
        issues.append(f"{where}: violet text is for AI and partner content only. Use blue/100 or grey/160.")
    if cs.is_red(col) and not el.get("_button"):
        issues.append(f"{where}: red is only for the main call to action (or a form error). Use grey/160 or blue/100.")
    for b in bg_hexes:
        r, ok = cs.aa(col, b, large=size >= 24 or (size >= 19 and weight in ("semibold", "bold")))
        if not ok:
            issues.append(f"{where}: text {col} on {b} is {r:.1f}:1, under WCAG AA. Pick a pair from `python scripts/check_system.py pairs`.")
            break
    x, y, w, h = (float(el.get(k, d)) for k, d in (("x", 120), ("y", 130), ("w", 1680), ("h", line)))
    tb = slide.shapes.add_textbox(Emu(round(x * PX)), Emu(round(y * PX)), Emu(round(w * PX)), Emu(round(h * PX)))
    tb.name = el.get("name", "New text")
    tf = tb.text_frame
    tf.word_wrap = True
    bp = tf._txBody.bodyPr
    for k in ("lIns", "tIns", "rIns", "bIns"):
        bp.set(k, "0")
    if el.get("valign") in ("middle", "center"):
        bp.set("anchor", "ctr")
    for i, line_text in enumerate(str(el.get("text", "")).split("\n")):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = {"center": PP_ALIGN.CENTER, "right": PP_ALIGN.RIGHT}.get(el.get("align", "left"), PP_ALIGN.LEFT)
        p.line_spacing = Pt(line * 0.5)
        r = p.add_run()
        r.text = line_text
        r.font.size = Pt(size * 0.5)
        r.font.bold = weight in ("semibold", "bold")
        r.font.color.rgb = RGBColor.from_string(col[1:].upper())
        if ls:
            r._r.get_or_add_rPr().set("spc", str(int(round(ls / 100 * size * 50))))
        if el.get("font") and not str(el["font"]).startswith("Zoho Puvi"):
            r.font.name = el["font"]
    return tb


def add_new_slide(prs, layout, spec, topic, where):
    """Build one new slide. Returns (slide, issues)."""
    issues = []
    slide = prs.slides.add_slide(layout)
    for ph in list(slide.placeholders):
        ph._element.getparent().remove(ph._element)
    bg = spec.get("background", "base/white")
    if bg in LINEAR:
        if bg == "ai" and topic != "ai":
            issues.append(f"{where}: the AI gradient is for AI content only. Use brand-depth or midnight.")
        bg_hexes = _gradient(slide, LINEAR[bg], prs)
    elif bg in TOK["gradients"]:
        issues.append(f"{where}: background '{bg}' is a mesh/radial gradient that slides can't draw. Use a master slide with that background, or brand-depth, midnight or soft-blue.")
        bg_hexes = ("#ffffff",)
        slide.background.fill.solid(); slide.background.fill.fore_color.rgb = RGBColor(255, 255, 255)
    else:
        h = colour(bg, issues, where, "background")
        slide.background.fill.solid(); slide.background.fill.fore_color.rgb = RGBColor.from_string(h[1:].upper())
        bg_hexes = (h,)
    cs = _cs()
    dark = sum(cs.lum(h) for h in bg_hexes) / len(bg_hexes) < 0.35
    buttons = 0
    for i, el in enumerate(spec.get("elements", []), 1):
        kind = el.get("type", "text")
        w_ = f"{where} element {i} ({kind})"
        if kind == "text":
            _text(slide, el, issues, w_, bg_hexes, topic)
        elif kind in ("card", "rect"):
            x, y, w, h = (float(el[k]) for k in ("x", "y", "w", "h"))
            rad = el.get("radius", "large")
            if isinstance(rad, str) and rad.startswith("radius/"):
                rad = rad.split("/", 1)[1]
            if rad in RADIUS:
                rpx = RADIUS[rad]
            else:
                rpx = float(rad)
                near = min(RADIUS, key=lambda k: abs(RADIUS[k] - rpx))
                if rpx not in RADIUS.values():
                    issues.append(f"{w_}: radius {rpx:g}px is off the CDS 2.0 scale. Use radius/{near} ({RADIUS[near]}px).")
            sh = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE if rpx else MSO_SHAPE.RECTANGLE,
                                        Emu(round(x * PX)), Emu(round(y * PX)), Emu(round(w * PX)), Emu(round(h * PX)))
            sh.name = el.get("name", "New card")
            if rpx:
                sh.adjustments[0] = min(0.5, rpx / max(1.0, min(w, h)))
            fill = colour(el.get("fill", "base/white"), issues, w_, "fill")
            if cs.is_red(fill):
                issues.append(f"{w_}: a red card isn't allowed: red is only for the main call to action. Use blue/10, grey/10 or white.")
            if cs.is_violet(fill) and cs._family(fill, "violet", 60):
                issues.append(f"{w_}: solid violet panels aren't allowed; violet is an accent (and only for AI or partner content).")
            _fill(sh, fill)
            if el.get("stroke"):
                sh.line.color.rgb = RGBColor.from_string(colour(el["stroke"], issues, w_, "stroke")[1:].upper())
                sh.line.width = Pt(float(el.get("stroke_px", 2)) * 0.5)
            else:
                sh.line.fill.background()
            sh.shadow.inherit = False
        elif kind == "button":
            buttons += 1
            x, y, w, h = (float(el.get(k, d)) for k, d in (("x", 120), ("y", 880), ("w", 320), ("h", 72)))
            sh = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Emu(round(x * PX)), Emu(round(y * PX)), Emu(round(w * PX)), Emu(round(h * PX)))
            sh.name = "Main button"
            sh.adjustments[0] = min(0.5, RADIUS["xs"] / h)
            _fill(sh, COLOURS["red/90"]); sh.line.fill.background(); sh.shadow.inherit = False
            _text(slide, {"text": el.get("text", "Get started"), "style": el.get("style", "text-xl/semibold"),
                          "colour": "base/white", "x": x, "y": y, "w": w, "h": h, "align": "center", "valign": "middle", "_button": True},
                  issues, w_, (COLOURS["red/90"],), topic)
        elif kind == "line":
            x, y, w = (float(el[k]) for k in ("x", "y", "w"))
            sh = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Emu(round(x * PX)), Emu(round(y * PX)), Emu(round(w * PX)), Emu(round(2 * PX)))
            sh.name = "Divider"
            _fill(sh, colour(el.get("colour", "grey/40"), issues, w_)); sh.line.fill.background(); sh.shadow.inherit = False
        elif kind == "image":
            x, y, w, h = (float(el[k]) for k in ("x", "y", "w", "h"))
            pic = slide.shapes.add_picture(el["path"], Emu(round(x * PX)), Emu(round(y * PX)), Emu(round(w * PX)), Emu(round(h * PX)))
            pic.name = el.get("name", "Image")
            issues.append(f"{w_}: check the picture is a real screenshot or a licensed photo, and that its colours stay in CDS (`python scripts/check_system.py {el['path']}`).")
        else:
            issues.append(f"{w_}: element type '{kind}' isn't supported. Use text, card, button, line or image (icons: start from a master slide that has the icon tile).")
    if buttons > 1:
        issues.append(f"{where}: {buttons} red buttons. One main call to action per slide.")
    if spec.get("footer", True):
        logo = FOOTER["logo_dark" if dark else "logo_light"]
        if logo.exists():
            slide.shapes.add_picture(str(logo), Emu(120 * PX), Emu(1006 * PX), height=Emu(48 * PX)).name = "Creator logo"
        grey = "#ffffff" if dark else COLOURS["grey/120"]
        for x, w, txt, field in ((1633, 118, "zoho.com/creator", False), (1783, 40, "", True)):
            tb = slide.shapes.add_textbox(Emu(x * PX), Emu(round(1024.9 * PX)), Emu(w * PX), Emu(20 * PX))
            tb.name = "Footer page number" if field else "Footer link"
            bp = tb.text_frame._txBody.bodyPr
            for k in ("lIns", "tIns", "rIns", "bIns"):
                bp.set(k, "0")
            bp.set("wrap", "none")
            p = tb.text_frame.paragraphs[0]
            if field:
                from lxml import etree
                from pptx.oxml.ns import qn
                fld = etree.SubElement(p._p, qn("a:fld"), id="{B6F15528-21DE-4FAA-801E-634DDDAF4B2B}", type="slidenum")
                rPr = etree.SubElement(fld, qn("a:rPr"), lang="en-US", sz="700")
                f = etree.SubElement(rPr, qn("a:solidFill")); etree.SubElement(f, qn("a:srgbClr"), val=grey[1:].upper())
                etree.SubElement(fld, qn("a:t")).text = "‹#›"
            else:
                r = p.add_run(); r.text = txt; r.font.size = Pt(7); r.font.color.rgb = RGBColor.from_string(grey[1:].upper())
    if spec.get("talk"):
        slide.notes_slide.notes_text_frame.text = "Talk track: " + spec["talk"]
    return slide, issues


def validate_new(spec, topic, where):
    """The issues add_new_slide would report, without building anything."""
    from pptx import Presentation
    prs = Presentation()
    prs.slide_width, prs.slide_height = 1920 * PX, 1080 * PX
    return add_new_slide(prs, prs.slide_layouts[6], spec, topic, where)[1]
