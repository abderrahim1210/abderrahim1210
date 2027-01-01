#!/usr/bin/env python3
"""Build the identity card: profile-card.svg and assets/identity-card.png.

  pip install pillow playwright && playwright install chromium
  python build_card.py                          # placeholder portrait
  python build_card.py --photo me.jpg           # halftone dots
  python build_card.py --photo me.jpg --ascii   # ASCII characters
Add --invert if your photo has a very light background.
"""
import argparse
from pathlib import Path
from xml.sax.saxutils import escape

BLUE, BG, PANEL = "#0078FF", "#090D16", "#0D1320"
INK, MUTED, LINE = "#E6EDF7", "#8290A8", "#1E293F"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"

# 5x7 dot-matrix glyphs, only the letters in the name
FONT = {
    "A": "01110 10001 10001 11111 10001 10001 10001",
    "B": "11110 10001 10001 11110 10001 10001 11110",
    "D": "11110 10001 10001 10001 10001 10001 11110",
    "E": "11111 10000 10000 11110 10000 10000 11111",
    "H": "10001 10001 10001 11111 10001 10001 10001",
    "I": "11111 00100 00100 00100 00100 00100 11111",
    "K": "10001 10010 10100 11000 10100 10010 10001",
    "L": "10000 10000 10000 10000 10000 10000 11111",
    "M": "10001 11011 10101 10101 10001 10001 10001",
    "R": "11110 10001 10001 11110 10100 10010 10001",
}

# portrait window
PX, PY, PW, PH = 872, 100, 352, 392


def text(x, y, s, size=16, fill=MUTED, extra=""):
    return (f'<text x="{x}" y="{y}" font-family="{MONO}" font-size="{size}" '
            f'fill="{fill}" {extra}>{escape(s)}</text>')


def matrix(word, x, y, front, depth, pitch=12):
    """Dot-matrix word with an extruded shadow layer for a 3D feel."""
    pts, cx = [], x
    for ch in word:
        if ch != " ":
            for r, row in enumerate(FONT[ch].split()):
                for c, bit in enumerate(row):
                    if bit == "1":
                        pts.append((cx + c * pitch, y + r * pitch))
        cx += 6 * pitch
    layer = lambda off, col: "".join(
        f'<rect x="{px+off}" y="{py+off}" width="10" height="10" rx="3" fill="{col}"/>'
        for px, py in pts)
    return layer(6, depth) + layer(3, depth) + layer(0, front)


def placeholder():
    return f'''<g fill="url(#portraitDots)">
<ellipse cx="{PX+176}" cy="{PY+150}" rx="80" ry="98"/>
<path d="M{PX+26} {PY+PH}C{PX+34} {PY+290} {PX+100} {PY+270} {PX+146} {PY+258}
L{PX+146} {PY+230}H{PX+206}V{PY+258}C{PX+252} {PY+270} {PX+318} {PY+290} {PX+326} {PY+PH}Z"/>
</g>'''


def load_photo(path, cols, rows, invert):
    from PIL import Image, ImageOps
    img = ImageOps.exif_transpose(Image.open(path)).convert("L")
    img = ImageOps.fit(img, (PW, PH), centering=(0.5, 0.4))
    img = ImageOps.autocontrast(img, cutoff=2)
    if invert:
        img = ImageOps.invert(img)
    return img.resize((cols, rows), Image.LANCZOS)


def halftone(path, invert):
    cols, rows = 44, 49                      # 8px grid
    img = load_photo(path, cols, rows, invert)
    out = []
    for r in range(rows):
        for c in range(cols):
            radius = 4.1 * (img.getpixel((c, r)) / 255) ** 1.2
            if radius > 0.5:
                out.append(f'<circle cx="{PX+4+c*8}" cy="{PY+4+r*8}" r="{radius:.2f}"/>')
    return f'<g fill="#5AA9FF">{"".join(out)}</g>'


def ascii_art(path, invert):
    ramp, cols, rows = " .:-=+*#%@", 58, 39
    img = load_photo(path, cols, rows, invert)
    out = []
    for r in range(rows):
        line = "".join(ramp[img.getpixel((c, r)) * (len(ramp) - 1) // 255]
                       for c in range(cols))
        out.append(text(PX, PY + 9 + r * 10, line, 10, "#5AA9FF",
                        f'xml:space="preserve" textLength="{PW}" lengthAdjust="spacingAndGlyphs"'))
    return "".join(out)


def card(portrait, caption):
    s = [f'''<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="640" viewBox="0 0 1280 640" role="img" aria-label="Abderrahim Khali Ali, full-stack web developer in Morocco">
<defs>
<pattern id="grid" width="24" height="24" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1" fill="#1C2740"/></pattern>
<pattern id="portraitDots" width="9" height="9" patternUnits="userSpaceOnUse"><circle cx="4.5" cy="4.5" r="2.8" fill="{BLUE}"/></pattern>
</defs>
<rect width="1280" height="640" fill="{BG}"/>
<rect x="16" y="16" width="1248" height="608" rx="18" fill="{PANEL}" stroke="{LINE}"/>
<rect x="17" y="69" width="1246" height="520" fill="url(#grid)"/>
<path d="M16 68H1264M16 590H1264" stroke="{LINE}"/>''']
    for i, col in enumerate(("#FF5F57", "#FEBC2E", "#28C840")):
        s.append(f'<circle cx="{46+i*24}" cy="42" r="7" fill="{col}"/>')
    s.append(text(640, 47, "abderrahim1210 / identity.card", 15, MUTED, 'text-anchor="middle"'))
    s.append(text(56, 118, "Full-Stack Web Developer", 18, BLUE))
    s.append(matrix("ABDERRAHIM", 56, 146, INK, "#27344F"))
    s.append(matrix("KHALI ALI", 56, 254, BLUE, "#0A3570"))
    s.append(text(56, 390, "Laravel · React · TypeScript · PostgreSQL", 24, INK))
    s.append(text(56, 428, "Location: Morocco", 17))
    s.append(text(56, 462, "Real-time platforms, zero-dep npm packages & Debian lab.", 18, INK))
    # portrait
    s.append(f'<rect x="{PX-9}" y="{PY-9}" width="{PW+18}" height="{PH+18}" rx="10" fill="{BG}" stroke="{LINE}"/>')
    s.append(portrait)
    for x, y, dx, dy in ((PX-9, PY-9, 22, 22), (PX+PW+9, PY-9, -22, 22),
                         (PX-9, PY+PH+9, 22, -22), (PX+PW+9, PY+PH+9, -22, -22)):
        s.append(f'<path d="M{x} {y+dy}V{y}H{x+dx}" fill="none" stroke="{BLUE}" stroke-width="3"/>')
    s.append(text(PX + PW, PY + PH + 30, caption, 13, MUTED, 'text-anchor="end"'))
    # compact stats
    stats = (("3", "featured apps"), ("2", "npm packages"), ("0", "package dependencies"), ("2026", "graduated, OFPPT ISTA"))
    for i, (value, label) in enumerate(stats):
        x = 56 + i * 294
        s.append(f'<path d="M{x} 522V570" stroke="{BLUE}" stroke-width="2"/>')
        s.append(text(x + 16, 544, value, 26, INK, 'font-weight="700"'))
        s.append(text(x + 16, 566, label, 14))
    s.append(text(56, 612, "GitHub · npm · WallGo · Pixora", 15, INK))
    s.append(text(1224, 612, "github.com/abderrahim1210", 15, BLUE, 'text-anchor="end"'))
    s.append("</svg>")
    return "\n".join(s)


def render_png(svg, out):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1280, "height": 640}, device_scale_factor=2)
        page.set_content(f'<body style="margin:0">{svg}</body>')
        page.screenshot(path=str(out))
        browser.close()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--photo")
    ap.add_argument("--ascii", action="store_true")
    ap.add_argument("--invert", action="store_true")
    a = ap.parse_args()
    if a.photo:
        portrait = (ascii_art if a.ascii else halftone)(a.photo, a.invert)
        caption = "portrait.ascii" if a.ascii else "portrait.halftone"
    else:
        portrait, caption = placeholder(), "portrait.placeholder"
    svg = card(portrait, caption)
    Path("profile-card.svg").write_text(svg, encoding="utf-8")
    Path("assets").mkdir(exist_ok=True)
    try:
        render_png(svg, Path("assets/identity-card.png"))
        print("Wrote profile-card.svg and assets/identity-card.png")
    except Exception as e:
        print(f"Wrote profile-card.svg. PNG skipped: {e}")


if __name__ == "__main__":
    main()
