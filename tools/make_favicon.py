#!/usr/bin/env python3
"""Design the JS monogram and write the favicon set.

Outputs (repository root): favicon.svg, favicon.ico (16/32/48/64),
favicon-48x48.png, favicon-192x192.png, apple-touch-icon.png (180).
Run from the repository root:  python3 tools/make_favicon.py
"""
from pathlib import Path

from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.misc.transform import Transform
from PIL import Image, ImageDraw, ImageFont

FONT = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
INK = (0, 130, 200)         # clear site blue (top of the gradient)
IVORY = (255, 255, 255)     # white monogram
GOLD = (255, 255, 255)      # white hairline

CAP_TOP = 21.0              # in the 64-unit view box
CAP_HEIGHT = 21.5
UNDERLINE_Y = 51.0


def letter_paths():
    font = TTFont(FONT)
    glyphs = font.getGlyphSet()
    cmap = font.getBestCmap()
    upm = font["head"].unitsPerEm

    cap_bp = BoundsPen(glyphs)
    glyphs[cmap[ord("H")]].draw(cap_bp)
    cap_h = cap_bp.bounds[3]
    scale = CAP_HEIGHT / cap_h

    out = []
    for ch in "JS":
        name = cmap[ord(ch)]
        bp = BoundsPen(glyphs)
        glyphs[name].draw(bp)
        x0, y0, x1, y1 = bp.bounds
        pen = SVGPathPen(glyphs)
        # flip y (font units go up, SVG goes down) and scale
        t = Transform(scale, 0, 0, -scale, 0, 0)
        glyphs[name].draw(TransformPen(pen, t))
        out.append((ch, pen.getCommands(), (x0 * scale, -y1 * scale, x1 * scale, -y0 * scale)))

    total_ink = sum(b[2] - b[0] for _, _, b in out)
    gap = 0.6
    width = total_ink + gap * (len(out) - 1)
    x = (64 - width) / 2
    placed = []
    for ch, d, (bx0, by0, bx1, by1) in out:
        placed.append((ch, d, x - bx0, CAP_TOP - by0))
        x += (bx1 - bx0) + gap
    return placed


def svg():
    placed = letter_paths()
    body = "\n".join(
        '  <path transform="translate(%.3f %.3f)" d="%s" fill="#FFFFFF"/>' % (tx, ty, d)
        for _, d, tx, ty in placed
    )
    return """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" role="img" aria-label="Jace Shim">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="0.35" y2="1">
      <stop offset="0" stop-color="#1E9BD8"/>
      <stop offset="1" stop-color="#0072B2"/>
    </linearGradient>
  </defs>
  <rect width="64" height="64" rx="14" fill="url(#bg)"/>
%s
  <rect x="21" y="%.1f" width="22" height="1" rx="0.55" fill="#FFFFFF" fill-opacity="0.85"/>
</svg>
""" % (body, UNDERLINE_Y)


def render(size, bleed=False):
    big = 2048
    # transparent outside the rounded square; the fill colour of empty pixels
    # matches the top of the gradient so downscaling leaves no dark fringe
    img = Image.new("RGBA", (big, big), (30, 155, 216, 0))
    grad = Image.new("RGBA", (big, big))
    gd = ImageDraw.Draw(grad)
    top = (30, 155, 216)
    bottom = (0, 114, 178)
    for y in range(big):
        t = y / (big - 1)
        gd.line([(0, y), (big, y)], fill=tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3)) + (255,))
    mask = Image.new("L", (big, big), 0)
    if bleed:
        ImageDraw.Draw(mask).rectangle([0, 0, big - 1, big - 1], fill=255)
    else:
        ImageDraw.Draw(mask).rounded_rectangle([0, 0, big - 1, big - 1], radius=int(big * 14 / 64), fill=255)
    img.paste(grad, (0, 0), mask)

    d = ImageDraw.Draw(img)

    font_size = int(big * CAP_HEIGHT / 0.655 / 64 * 1.0)
    font = ImageFont.truetype(FONT, font_size)
    text = "JS"
    bbox = d.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    scale = CAP_HEIGHT / 64 * big
    # cap height of the drawn text
    cap_box = d.textbbox((0, 0), "H", font=font)
    cap_px = cap_box[3] - cap_box[1]
    target_cap = scale
    f2 = ImageFont.truetype(FONT, int(font_size * target_cap / cap_px))
    bbox = d.textbbox((0, 0), text, font=f2)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    x = (big - tw) / 2 - bbox[0]
    y = CAP_TOP / 64 * big - bbox[1]
    d.text((x, y), text, font=f2, fill=IVORY + (255,))

    bar_w = int(22 / 64 * big)
    bar_h = max(2, int(1.0 / 64 * big))
    bar_x = (big - bar_w) / 2
    bar_y = int(UNDERLINE_Y / 64 * big)
    d.rounded_rectangle([bar_x, bar_y, bar_x + bar_w, bar_y + bar_h], radius=bar_h // 2, fill=GOLD + (215,))

    return img.resize((size, size), Image.LANCZOS)


def main():
    root = Path(".")
    (root / "favicon.svg").write_text(svg(), encoding="utf-8")

    render(192).save(root / "favicon-192x192.png", optimize=True)
    render(48).save(root / "favicon-48x48.png", optimize=True)
    render(180, bleed=True).convert("RGB").save(root / "apple-touch-icon.png", optimize=True)

    ico_sizes = [(16, 16), (32, 32), (48, 48), (64, 64)]
    frames = [render(s) for s, _ in ico_sizes]
    frames[-1].save(root / "favicon.ico", format="ICO", sizes=ico_sizes, append_images=frames[:-1])
    print("wrote favicon.svg, favicon.ico, favicon-48x48.png, favicon-192x192.png, apple-touch-icon.png")


if __name__ == "__main__":
    main()
