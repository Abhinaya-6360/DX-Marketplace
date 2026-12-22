# Certification badges

Zoho Creator certification badges, from the **Brand · Badges** page of the CDS 2.0 Figma library (component set "Certification badge", with a Certification variant and an ID text property). Each badge shows
the certification and the holder's **certificate ID**. The artwork never changes; only the ID does.

| Badge | Slug | IDs start with | Figma |
| --- | --- | --- | --- |
| Certified Developer Associate (gold star under the ID) | `developer-associate` | ZCCA | Certification badge › Certification=Developer Associate (node 2023-1693) |
| Certified Business User (no star) | `business-user` | CCBU | Certification badge › Certification=Business User (node 2023-1862) |

## Make one

```bash
python scripts/badge.py list
python scripts/badge.py developer-associate ZCCA4817 badge.svg        # vector, ID as outlines, no font needed
python scripts/badge.py business-user CCBU09625 badge.png 1200        # transparent PNG (Playwright)
```

The script draws the ID in Zoho Puvi Medium 14 px (of the 300 px badge), letter spacing −1 %, centred under
the title, exactly where Figma has it. It refuses IDs that aren't 4–14 letters and numbers or are too wide,
and warns when the prefix doesn't match the badge.

- **Always ask for the real ID** if the brief doesn't give one. Never invent an ID, and never publish the
  sample IDs (ZCCA3221, CCBU09625). Repeat the ID back in the handover so the marketer can check it.
- Never redraw the badge, edit the title, recolour it, add or remove the star, or retype the ID over an
  exported image. Use `scripts/badge.py` every time.
- There are only these two certifications. For any other one, say it isn't in CDS 2.0 and ask the marketer
  to check with the brand team; don't make a lookalike.

## Using it in other work

- **Congratulations post:** make the badge PNG first, then the post (`references/social.md`). Put the badge
  on a white or light background, at least 25 % of the post width, with the person's name and certification
  in the copy. Ask for the person's permission and photo; don't add a photo you weren't given.
- **Profiles, signatures, partner pages:** hand over the PNG at 600 px (signature: 120–160 px shown, so
  export at 2× and say so) and the SVG.
- **Print and event screens:** use the SVG, or the PNG at 2400 px.

## Rules

- Do: use a badge only for someone who holds that certification; copy the ID exactly from their
  certificate; keep empty space around it of at least a tenth of its width; show it at least 200 px wide on
  screen and 35 mm in print so the ID stays readable.
- Don't: change the title, colours, laurels, logo or star; stretch, rotate, crop or recolour it; place it
  over a busy photo; make a badge for a certification that isn't listed here.
