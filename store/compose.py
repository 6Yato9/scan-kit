#!/usr/bin/env python3
"""Scan Kit store screenshots: a headline over coloured smoke on black (smoke.py), and the
app screen in a device frame that runs off the bottom edge.

  python3 compose.py all      every App Store and Google Play screenshot, into final/
  python3 compose.py iphone|ipad|play|tablet VERB "DESCRIPTOR" raw.png out.png      one, on the accent

One plume runs through each set, so the smoke carries on from one screenshot to the next.
Needs Pillow, NumPy and OpenCV (~/.venvs/main). iPhone: 1320 x 2868 (6.9" slot) and
1206 x 2622 (6.3"). iPad: 2048 x 2732 (13" slot).
"""
import sys
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

BG = (10, 138, 156)          # #0A8A9C, the app's accent
BLACK = "/Library/Fonts/SF-Pro-Display-Black.otf"
HEAVY = "/Library/Fonts/SF-Pro-Display-Heavy.otf"

SPECS = {
    # canvas, verb size, desc size, text top, device width, bezel, corner radius
    "iphone": dict(W=1320, H=2868, verb=250, desc=96, top=170, dev_w=1060, bezel=26, radius=150),
    "play":   dict(W=1440, H=2560, verb=230, desc=88, top=150, dev_w=1080, bezel=26, radius=150),
    "tablet": dict(W=1620, H=2880, verb=240, desc=96, top=170, dev_w=1500, bezel=30, radius=64),
    "ipad":   dict(W=2048, H=2732, verb=250, desc=104, top=150, dev_w=1640, bezel=34, radius=70),
}


def wrap(draw, text, font, max_w):
    words = text.split()
    if draw.textlength(text, font=font) <= max_w:
        return [text]
    # Two balanced lines when they fit: the split with the narrowest widest line.
    best = None
    for i in range(1, len(words)):
        a, b = " ".join(words[:i]), " ".join(words[i:])
        w = max(draw.textlength(a, font=font), draw.textlength(b, font=font))
        if w <= max_w and (best is None or w < best[0]):
            best = (w, [a, b])
    if best:
        return best[1]
    lines, cur = [], ""
    for w in words:
        t = f"{cur} {w}".strip()
        if draw.textlength(t, font=font) <= max_w:
            cur = t
        else:
            lines.append(cur)
            cur = w
    lines.append(cur)
    return lines


# (file, verb, descriptor, raw screen): the iPhone listing, in order
IPHONE = [
    ("01-scan", "SCAN", "SHARP PAGES IN SECONDS", "04-viewer"),
    ("02-find", "FIND", "ANY WORD ON ANY PAGE", "07-find"),
    ("03-search", "SEARCH", "TEXT INSIDE EVERY SCAN", "03-search"),
    ("04-sign", "SIGN", "AND FILL IN PDF FORMS", "08-sign"),
    ("05-copy", "COPY", "TEXT FROM ANY PAGE", "05-text"),
    ("06-erase", "ERASE", "PENCIL AND HIGHLIGHTER", "09-erase"),
    ("07-tools", "EDIT", "21 PDF TOOLS, ALL FREE", "06-tools"),
    ("08-private", "KEEP", "EVERY FILE ON YOUR PHONE", "02-files"),
]

# The same for iPad and Android tablets; %s is the device's name
TABLET = [
    ("01-scan", "SCAN", "SHARP PAGES IN SECONDS", "03-viewer"),
    ("02-private", "KEEP", "EVERY FILE ON YOUR %s", "02-files"),
    ("03-tools", "EDIT", "21 PDF TOOLS, ALL FREE", "04-tools"),
    ("04-import", "IMPORT", "PHOTOS AND PDFS IN ONE TAP", "01-home"),
]
EDGE = (92, 92, 98)          # the device's outline on black


def shade(img, text, amount=0.62):
    """Darkens `img` softly around the white parts of the mask `text`, so type reads over smoke."""
    small = text.resize((text.width // 12, text.height // 12), Image.BOX).point(lambda v: 255 if v > 8 else 0)
    small = small.filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(5))
    keep = small.resize(text.size, Image.BICUBIC).point(lambda v: round(255 - v * amount))
    return ImageChops.multiply(img, Image.merge("RGB", [keep] * 3))


def compose(kind, verb, desc, shot_path, out_path, bg=BG, edge=None, back=None):
    """`edge` outlines the device, so a black phone still shows on a black background;
    `back` is a picture to use instead of the plain `bg`."""
    s = SPECS[kind]
    W, H = s["W"], s["H"]
    img = back.copy() if back else Image.new("RGB", (W, H), bg)
    type_ = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(type_)

    # Headline
    y = s["top"]
    vf = ImageFont.truetype(BLACK, s["verb"])
    while d.textlength(verb, font=vf) > W * 0.86:
        vf = ImageFont.truetype(BLACK, vf.size - 8)
    b = d.textbbox((0, 0), verb, font=vf)
    d.text((W / 2, y - b[1]), verb, font=vf, fill=255, anchor="mt")
    y += b[3] - b[1] + 44
    df = ImageFont.truetype(HEAVY, s["desc"])
    for line in wrap(d, desc, df, W * 0.80):
        b = d.textbbox((0, 0), line, font=df)
        d.text((W / 2, y - b[1]), line, font=df, fill=255, anchor="mt")
        y += b[3] - b[1] + 26
    text_bottom = y
    if back:
        img = shade(img, type_)
    img.paste((255, 255, 255), (0, 0), type_)
    d = ImageDraw.Draw(img)

    # Device: black body with rounded corners, screen inset by the bezel.
    dev_w = s["dev_w"]
    bezel = s["bezel"]
    dev_x = (W - dev_w) // 2
    dev_y = text_bottom + 80
    scr_w = dev_w - 2 * bezel
    shot = Image.open(shot_path).convert("RGB")
    scr_h = round(shot.height * scr_w / shot.width)
    shot = shot.resize((scr_w, scr_h), Image.LANCZOS)

    # soft shadow
    shadow = Image.new("L", (W, H), 0)
    ImageDraw.Draw(shadow).rounded_rectangle(
        [dev_x, dev_y + 30, dev_x + dev_w, (H + 400) if dev_y + bezel + scr_h >= H else dev_y + 2 * bezel + scr_h + 30], radius=s["radius"], fill=90)
    shadow = shadow.filter(ImageFilter.GaussianBlur(40))
    if edge is None:
        img.paste((0, 40, 50), (0, 0), shadow)

    # The device runs off the bottom edge, or ends with rounded corners when
    # its screen is shorter than the space left (a 3:4 iPad on a 9:16 canvas).
    dev_bottom = H + 400 if dev_y + bezel + scr_h >= H else dev_y + 2 * bezel + scr_h
    body = Image.new("L", (W, H), 0)
    ImageDraw.Draw(body).rounded_rectangle(
        [dev_x, dev_y, dev_x + dev_w, dev_bottom], radius=s["radius"], fill=255)
    img.paste((18, 18, 20), (0, 0), body)
    if edge:
        d.rounded_rectangle([dev_x - 5, dev_y - 5, dev_x + dev_w + 5, dev_bottom + 5],
                            radius=s["radius"] + 5, outline=edge, width=6)

    scr_x, scr_y = dev_x + bezel, dev_y + bezel
    mask = Image.new("L", (scr_w, scr_h), 0)
    ImageDraw.Draw(mask).rounded_rectangle(
        [0, 0, scr_w - 1, (scr_h + 400) if dev_y + bezel + scr_h >= H else scr_h - 1], radius=s["radius"] - bezel, fill=255)
    img.paste(shot, (scr_x, scr_y), mask)

    img.save(out_path, "PNG")
    print(f"{out_path} {W}x{H}")


def compose_set(kind, folder, rows, raw, seed, name=""):
    """A whole set over one continuous plume."""
    import os
    from smoke import smoke
    os.makedirs(folder, exist_ok=True)
    W, H = SPECS[kind]["W"], SPECS[kind]["H"]
    plume = smoke(W * len(rows), H, seed=seed, centre=0.33, spread=0.2)
    for i, (file, verb, desc, shot) in enumerate(rows):
        compose(kind, verb, desc.replace("%s", name), f"raw/{raw}/{shot}.png", f"{folder}/{file}.png",
                edge=EDGE, back=plume.crop((i * W, 0, (i + 1) * W, H)))


def small_iphone(file):
    Image.open(f"final/iphone/{file}.png").resize((1206, 2622), Image.LANCZOS).save(f"final/iphone-6.3/{file}.png")


if __name__ == "__main__":
    if sys.argv[1:] == ["all"]:
        from concurrent.futures import ProcessPoolExecutor
        with ProcessPoolExecutor(3) as pool:
            jobs = [pool.submit(compose_set, *a) for a in (
                ("iphone", "final/iphone", IPHONE, "iphone", 7),
                ("play", "final/play/phone", IPHONE, "iphone", 7),
                ("ipad", "final/ipad", TABLET, "ipad", 7, "IPAD"),
                ("tablet", "final/play/tablet", TABLET, "ipad", 7, "TABLET"))]
            for j in jobs:
                j.result()
            list(pool.map(small_iphone, [r[0] for r in IPHONE]))
    else:
        compose(*sys.argv[1:6])
