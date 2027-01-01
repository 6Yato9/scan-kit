"""Coloured smoke on black, for the store pictures: veils of ink carried through a swirling flow.

Each veil is a soft sheet with one bright edge. Every pixel is traced back through a slowly
changing curl-noise field (no sources or sinks, so it folds like a real fluid) to find where in
the sheets it came from, and the veils add up like light. The same seed gives the same picture.
"""
import cv2
import numpy as np
from PIL import Image

# blue, violet, magenta, orange, and the app's teal
COLOURS = np.array([(20, 92, 255), (122, 44, 255), (255, 38, 140), (255, 120, 30), (16, 190, 208)], np.float32) / 255


def _noise(rng, w, h, cell):
    """Smooth noise in about -1..1 whose features are `cell` pixels across."""
    g = rng.standard_normal((int(h / cell) + 4, int(w / cell) + 4)).astype(np.float32)
    big = cv2.resize(g, (int(g.shape[1] * cell), int(g.shape[0] * cell)), interpolation=cv2.INTER_CUBIC)
    return big[int(cell):int(cell) + h, int(cell):int(cell) + w]


def smoke(W, H, seed=7, centre=0.5, spread=0.2, strength=1.0, stir=1.0, unit=None, veils=7):
    """A W x H picture. `centre` and `spread` place the plume (fractions of the height);
    `unit` is the size of the biggest swirls in pixels (default: 0.55 of the height)."""
    k = 2                                   # worked out at half size: smoke has no hard edges
    w, h = W // k, H // k
    u = (unit or H * 0.55) / k
    p = int(u * 0.8)                        # a margin all round, so nothing is traced back off the edge
    W0, H0, h0 = W // k, H // k, h
    w, h = w + 2 * p, h + 2 * p
    rng = np.random.default_rng(seed)
    wrap = dict(interpolation=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

    def flow():
        psi = _noise(rng, w, h, u) * u + _noise(rng, w, h, u / 2.1) * u * 0.26 + _noise(rng, w, h, u / 4.5) * u * 0.05
        return cv2.Sobel(psi, cv2.CV_32F, 0, 1, ksize=5) / 128, -cv2.Sobel(psi, cv2.CV_32F, 1, 0, ksize=5) / 128

    a, b = flow(), flow()
    gx, gy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    x, y = gx.copy(), gy.copy()
    steps = 48
    dt = u * 0.34 * stir / steps
    for i in range(steps):
        t = i / steps
        vx = cv2.remap(a[0] * (1 - t) + b[0] * t, x, y, **wrap)
        vy = cv2.remap(a[1] * (1 - t) + b[1] * t, x, y, **wrap)
        x -= vx * dt
        y -= vy * dt

    def carried(cell):
        return cv2.remap(_noise(rng, w, h, cell), x, y, **wrap)

    grain = carried(u / 7)                                         # fine strands along the flow
    out = np.zeros((h, w, 3), np.float32)
    for v in range(veils):
        # where this sheet lay before it was stirred
        c = centre + spread * (1.5 * (v + 0.5) / veils - 0.75) + carried(u * 1.6) * spread * 0.55
        d = ((y - p) / h0 - c) / spread
        side = 1 if v % 2 else -1
        d = d * side
        soft = np.where(d > 0, np.exp(-d * 2.6), np.exp(-(d / 0.085) ** 2))    # one crisp edge, one long fade
        body = soft * np.clip(0.66 + 0.42 * carried(u * 0.8), 0.10, 1.25) * (1 + 0.16 * grain)
        edge = np.exp(-(d / 0.05) ** 2) * np.clip(carried(u * 0.7) * 0.8 + 0.25, 0, 1)
        hue = (x / u * 0.32 + v * 0.62 + carried(u * 1.4) * 0.5 + seed * 1.7) % len(COLOURS)
        i0 = np.floor(hue).astype(int) % len(COLOURS)
        f = (hue - np.floor(hue))[..., None]
        f = f * f * (3 - 2 * f)
        col = COLOURS[i0] * (1 - f) + COLOURS[(i0 + 1) % len(COLOURS)] * f
        out += col * body[..., None] * 0.50 + (col * 0.6 + 0.4) * edge[..., None] * 0.30

    # gone by the edges of the plume's zone, so the rest is true black
    fall = np.clip(1 - np.abs((gy - p) / h0 - centre) / (spread * 2.6), 0, 1)
    out *= (fall * fall * (3 - 2 * fall))[..., None]
    glow = cv2.GaussianBlur(cv2.resize(out, (w // 4, h // 4), interpolation=cv2.INTER_AREA), (0, 0), u / 22)
    out = (out + cv2.resize(glow, (w, h), interpolation=cv2.INTER_CUBIC) * 0.35) * strength
    out = out[p:p + H0, p:p + W0]
    out = 1 - np.exp(-np.maximum(out, 0) ** 1.2 * 2.3)            # deep shadows, soft shoulder
    out = cv2.resize(out.astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
    out += rng.normal(0, 0.006, (H, W, 1)).astype(np.float32) * (out.max(axis=2, keepdims=True) > 0.01)   # hides banding
    return Image.fromarray((np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8))
