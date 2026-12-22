"""Zoho Creator certification badge with a certificate ID filled in.

  python badge.py list
  python badge.py developer-associate ZCCA3221 out.svg      # vector, ID drawn as outlines (no font needed)
  python badge.py business-user CCBU09625 out.png [1200]    # PNG, transparent, default 1200 px

The artwork comes from the Badges page of the CDS 2.0 Figma library. Only the ID changes; never the title, colours or star.
"""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
def _find(*cands):
    for c in cands:
        p = os.path.normpath(os.path.join(HERE, c))
        if os.path.exists(p): return p
    sys.exit("missing: " + cands[0])
BADGE_DIR = _find("../assets/badges")
FONT = _find("../assets/fonts/Zoho-Puvi-Medium.ttf")
BADGES = {   # slug: (name, ID prefix)
    "developer-associate": ("Certified Developer Associate", "ZCCA"),
    "business-user": ("Certified Business User", "CCBU"),
}
CX, BASE, SIZE, TRACK = 150.4, 191.14, 14.0, -0.01   # measured from Figma: centre x, baseline y, px, letter spacing (em)
MAX_W = 150.0                                         # the ID must stay inside the inner ring

def id_path(text):
    """The ID as one SVG path in Zoho Puvi Medium, centred on CX with its baseline on BASE."""
    from fontTools.ttLib import TTFont
    from fontTools.pens.svgPathPen import SVGPathPen
    from fontTools.pens.transformPen import TransformPen
    f = TTFont(FONT); gs = f.getGlyphSet(); cmap = f.getBestCmap(); upm = f["head"].unitsPerEm
    k = SIZE / upm
    names = [cmap.get(ord(ch)) for ch in text]
    if None in names: sys.exit("The ID can only use letters and numbers.")
    advs = [gs[n].width * k + TRACK * SIZE for n in names]
    width = sum(advs) - TRACK * SIZE
    if width > MAX_W: sys.exit(f"ID too long for the badge ({width:.0f}px of {MAX_W:.0f}px).")
    x = CX - width / 2; pen = SVGPathPen(gs)
    for n, a in zip(names, advs):
        gs[n].draw(TransformPen(pen, (k, 0, 0, -k, x, BASE))); x += a
    return pen.getCommands()

def svg(slug, cert_id):
    if slug not in BADGES: sys.exit(f"Unknown badge {slug}. Use: " + ", ".join(BADGES))
    cert_id = cert_id.strip().upper()
    if not re.fullmatch(r"[A-Z0-9]{4,14}", cert_id): sys.exit("The ID should be 4–14 letters and numbers, like ZCCA3221.")
    pre = BADGES[slug][1]
    if not cert_id.startswith(pre): print(f"Note: {BADGES[slug][0]} IDs usually start with {pre}. Check the ID on the certificate.", file=sys.stderr)
    base = open(os.path.join(BADGE_DIR, slug + ".svg")).read()
    tag = f'<path fill="black" aria-label="{cert_id}" d="{id_path(cert_id)}"/>'
    base = base.replace("<svg ", f'<svg data-cds-badge="{slug}" ', 1)
    return base.replace("</svg>", tag + "\n</svg>", 1)

def png(svg_text, out, px):
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        sys.exit("PNG needs Playwright (pip install playwright && playwright install chromium). The .svg works without it.")
    html = f'<html><body style="margin:0;background:transparent">{svg_text.replace("<svg ", f"<svg style=width:{px}px;height:{px}px;display:block ", 1)}</body></html>'
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={"width": px, "height": px})
        pg.set_content(html); pg.screenshot(path=out, omit_background=True); b.close()

if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0] == "list":
        for s, (n, pre) in BADGES.items(): print(f"{s:22} {n} · IDs start with {pre}")
        sys.exit(0)
    if len(a) < 3: sys.exit(__doc__)
    s = svg(a[0], a[1])
    if a[2].endswith(".svg"): open(a[2], "w").write(s)
    elif not a[2].endswith(".png"): sys.exit("The output file must end in .svg or .png.")
    else: png(s, a[2], int(a[3]) if len(a) > 3 else 1200)
    print("wrote", a[2])
