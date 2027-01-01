#!/usr/bin/env python3
"""The wide pictures, over the same coloured smoke as the screenshots:

  python3 compose_banners.py         header (3840 x 1646) and search results (3840 x 2560) for the
                                     App Store, feature graphic (1024 x 500) for Google Play
  python3 compose_banners.py web     the website's card: the icon's SCAN on plain black, into final/web/
"""
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

from compose import EDGE, shade
from smoke import smoke

BLACK = "/Library/Fonts/SF-Pro-Display-Black.otf"
HEAVY = "/Library/Fonts/SF-Pro-Display-Heavy.otf"


def phone(shot_path, width, edge=None):
    """A phone mockup (RGBA) of the screenshot, `width` px wide. `edge` outlines it, for a black background."""
    shot = Image.open(shot_path).convert("RGB")
    bezel = round(width * 0.025)
    radius = round(width * 0.14)
    scr_w = width - 2 * bezel
    scr_h = round(shot.height * scr_w / shot.width)
    h = scr_h + 2 * bezel
    out = Image.new("RGBA", (width, h), (0, 0, 0, 0))
    body = Image.new("L", (width, h), 0)
    ImageDraw.Draw(body).rounded_rectangle([0, 0, width - 1, h - 1], radius=radius, fill=255)
    out.paste((18, 18, 20, 255), (0, 0), body)
    mask = Image.new("L", (scr_w, scr_h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, scr_w - 1, scr_h - 1], radius=radius - bezel, fill=255)
    out.paste(shot.resize((scr_w, scr_h), Image.LANCZOS), (bezel, bezel), mask)
    if edge:
        ImageDraw.Draw(out).rounded_rectangle([0, 0, width - 1, h - 1], radius=radius, outline=edge, width=6)
    return out


def place(canvas, ph, cx, top):
    """Paste a phone centred on cx."""
    x = round(cx - ph.width / 2)
    canvas.paste(ph, (x, top), ph)


def header(out):
    W, H = 3840, 1646
    c = smoke(W, H, seed=3, centre=0.5, spread=0.27, unit=1500)
    shots = ["raw/iphone/06-tools.png", "raw/iphone/07-find.png", "raw/iphone/04-viewer.png",
             "raw/iphone/08-sign.png", "raw/iphone/02-files.png"]
    widths = [560, 640, 740, 640, 560]
    xs = [W / 2 - 1300, W / 2 - 680, W / 2, W / 2 + 680, W / 2 + 1300]
    tops = [330, 230, 130, 230, 330]
    order = [0, 4, 1, 3, 2]  # middle phone last, on top
    for i in order:
        place(c, phone(shots[i], widths[i], EDGE), xs[i], tops[i])
    c.save(out)
    print(out, c.size)


def words(c, lines):
    """White type, each (x, y, text, font file, size, anchor), on a softly shaded patch."""
    m = Image.new("L", c.size, 0)
    d = ImageDraw.Draw(m)
    for x, y, text, face, size, anchor in lines:
        d.text((x, y), text, font=ImageFont.truetype(face, size), fill=255, anchor=anchor)
    c = shade(c, m)
    c.paste((255, 255, 255), (0, 0), m)
    return c


def search(out):
    W, H = 3840, 2560
    c = words(smoke(W, H, seed=7, centre=0.36, spread=0.24, unit=1500), [
        (W / 2, 170, "SCAN. FIND. SIGN.", BLACK, 230, "mt"),
        (W / 2, 450, "ALL ON YOUR PHONE. NO ACCOUNT, NO CLOUD.", HEAVY, 120, "mt")])
    shots = ["raw/iphone/04-viewer.png", "raw/iphone/07-find.png", "raw/iphone/08-sign.png"]
    for s, cx in zip(shots, [W / 2 - 1080, W / 2, W / 2 + 1080]):
        place(c, phone(s, 900, EDGE), cx, 760)
    c.save(out)
    print(out, c.size)


def feature(out):
    """Google Play feature graphic, 1024 x 500, drawn at four times the size."""
    W, H = 4096, 2000
    c = words(smoke(W, H, seed=3, centre=0.5, spread=0.27, unit=1700), [
        (240, 600, "Scan Kit", BLACK, 368, "lt"),
        (248, 1072, "Scan, find and sign PDFs.", HEAVY, 144, "lt"),
        (248, 1256, "All on your phone.", HEAVY, 144, "lt")])
    place(c, phone("raw/iphone/07-find.png", 760, EDGE), 2800, 480)
    place(c, phone("raw/iphone/04-viewer.png", 840, EDGE), 3520, 280)
    c = c.resize((1024, 500), Image.LANCZOS)
    c.save(out)
    print(out, c.size)


def key_art(out):
    """16:9, all black with the icon's own SCAN across half the width."""
    W, H = 3200, 1800
    c = Image.new("RGB", (W, H), (0, 0, 0))
    icon = Image.open("../assets/images/icon.png").convert("L")
    word = icon.crop(icon.point(lambda v: 255 if v > 24 else 0).getbbox())
    w = W // 2
    word = word.resize((w, round(word.height * w / word.width)), Image.LANCZOS)
    c.paste(Image.merge("RGB", [word] * 3), ((W - w) // 2, (H - word.height) // 2))
    c.save(out)
    print(out, c.size)


if __name__ == "__main__":
    if "web" in sys.argv:
        key_art("final/web/key-art-3200x1800.png")
    else:
        header("final/header-3840x1646.png")
        search("final/search-results-3840x2560.png")
        feature("final/play/feature-1024x500.png")
