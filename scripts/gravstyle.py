"""Styled label rendering for the gravure UI atlases: Rodin glyphs with an outline, a glow and a fill.

A label is a list of runs (text, cap-independent pixel size, weight, fill colour) drawn left to right on
one baseline and then rotated about its anchor. Everything is drawn at SS times the final size and box
filtered down, so strokes and outlines get true sub-pixel coverage.
"""
from dataclasses import dataclass, field

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

import labelfont

SS = 4


@dataclass
class Style:
    outline_r: float = 1.3
    outline: tuple = (5, 73, 141)
    glow_r: float = 3.0
    glow: tuple = (8, 74, 156)
    glow_alpha: float = 0.33
    # Fill colour at the top and bottom of the label's ink box (flat when equal).
    fill_top: tuple = (255, 255, 255)
    fill_bottom: tuple = (255, 255, 255)
    ring_r: float = 0.0
    ring: tuple = (255, 255, 255)
    embolden: float = 0.0
    # Optional vertical colour stops [(0..1, rgb)] over the ink box; replaces fill_top/fill_bottom.
    stops: tuple = ()


@dataclass
class Run:
    text: str
    px: float
    weight: str = 'UB'
    fill: tuple = None
    dy: float = 0.0
    tracking: float = 0.0


@dataclass
class Label:
    runs: list
    x: float
    y: float
    rot: float = 0.0
    style: Style = field(default_factory=Style)
    anchor: str = 'left'
    sx: float = 1.0
    shear: float = 0.0
    pivot: tuple = None


def _font(weight, px):
    return ImageFont.truetype(labelfont.FONTS[weight], max(2, int(round(px * SS))))


def run_masks(label, w, h, ww=None):
    """Return (union mask, [(colour or None, mask)]) at SS scale before rotation."""
    ww = ww or w
    union = Image.new('L', (ww * SS, h * SS), 0)
    parts = []
    x = label.x * SS
    base = label.y * SS
    total = sum(_font(r.weight, r.px).getlength(r.text) + r.tracking * SS * max(0, len(r.text) - 1) for r in label.runs)
    if label.anchor == 'center':
        x -= total / 2
    elif label.anchor == 'right':
        x -= total
    for r in label.runs:
        font = _font(r.weight, r.px)
        m = Image.new('L', (ww * SS, h * SS), 0)
        d = ImageDraw.Draw(m)
        cx = x
        for ch in r.text:
            d.text((cx, base + r.dy * SS), ch, font=font, fill=255, anchor='ls',
                   stroke_width=int(round(label.style.embolden * SS)), stroke_fill=255)
            cx += font.getlength(ch) + r.tracking * SS
        x = cx
        parts.append((r.fill, m))
        union = Image.fromarray(np.maximum(np.asarray(union), np.asarray(m)))
    return union, parts


def _rotate(img, rot, cx, cy, w, h, sx=1.0, shear=0.0, base=0.0, pivot=None):
    if sx != 1.0 or shear:
        k = cx * SS
        img = img.transform(img.size, Image.AFFINE,
                            (1 / sx, shear, k - k / sx - shear * base * SS, 0, 1, 0), resample=Image.BICUBIC)
    img = img.crop((0, 0, w * SS, h * SS))
    if not rot:
        return img
    return img.rotate(rot, resample=Image.BICUBIC, center=((pivot or (cx, cy))[0] * SS, (pivot or (cx, cy))[1] * SS))


def render(label, w, h):
    """Draw the label into a w x h RGBA image."""
    st = label.style
    union, parts = run_masks(label, w, h, w * 2)
    union = _rotate(union, label.rot, label.x, label.y, w, h, label.sx, label.shear, label.y, label.pivot)
    parts = [(c, _rotate(m, label.rot, label.x, label.y, w, h, label.sx, label.shear, label.y, label.pivot)) for c, m in parts]
    g = np.asarray(union, dtype=np.float32) / 255.0
    inside = g >= 0.5
    dist = ndimage.distance_transform_edt(~inside) / SS          # px outside the glyph
    ink = np.maximum(g, np.clip(st.outline_r - dist + 0.5 / SS * 0, 0, 1)) if st.outline_r else g
    ink = np.where(inside, 1.0, np.clip(st.outline_r - dist + 0.5, 0, 1))
    ink = np.maximum(ink, g)
    ring = np.where(inside, 0.0, np.clip(st.outline_r + st.ring_r - dist + 0.5, 0, 1)) if st.ring_r else 0 * g
    glow = np.clip(1.0 - dist / max(st.glow_r, 1e-3), 0, 1) ** 1.5 * st.glow_alpha if st.glow_r else 0 * g
    rgb = np.zeros(g.shape + (3,), np.float32)
    alpha = np.zeros(g.shape, np.float32)
    # glow, then outline, then fill
    gl = np.maximum(np.maximum(glow, ring), ink)
    rgb[:] = np.array(st.glow, np.float32)
    if st.ring_r:
        rr = np.asarray(ring)[..., None]
        rgb = rgb * (1 - rr) + np.array(st.ring, np.float32) * rr
    alpha = gl
    ol = ink[..., None]
    rgb = rgb * (1 - ol) + np.array(st.outline, np.float32) * ol
    ys, xs = np.nonzero(inside)
    if len(ys):
        top, bot = ys.min(), ys.max()
        t = np.clip((np.arange(g.shape[0]) - top) / max(1, bot - top), 0, 1)[:, None, None]
        grad = np.array(st.fill_top, np.float32) * (1 - t) + np.array(st.fill_bottom, np.float32) * t
        if st.stops:
            tt = t[:, 0, 0]
            xs_ = [q[0] for q in st.stops]
            cols = np.array([q[1] for q in st.stops], np.float32)
            grad = np.stack([np.interp(tt, xs_, cols[:, c]) for c in range(3)], -1)[:, None, :]
        grad = np.broadcast_to(grad, g.shape + (3,)).copy()
    else:
        grad = np.broadcast_to(np.array(st.fill_top, np.float32), g.shape + (3,)).copy()
    for colour, m in parts:
        if colour is not None:
            mm = (np.asarray(m, dtype=np.float32) / 255.0)[..., None]
            grad = grad * (1 - mm) + np.array(colour, np.float32) * mm
    fl = g[..., None]
    rgb = rgb * (1 - fl) + grad * fl
    alpha = np.maximum(alpha, g)
    # box filter down with premultiplied colour
    pm = rgb * alpha[..., None]
    pm = pm.reshape(h, SS, w, SS, 3).mean((1, 3))
    a = alpha.reshape(h, SS, w, SS).mean((1, 3))
    out = np.zeros((h, w, 4), np.uint8)
    nz = a > 1e-4
    col = np.zeros_like(pm)
    col[nz] = pm[nz] / a[nz][:, None]
    out[..., :3] = np.clip(col, 0, 255).astype(np.uint8)
    out[..., 3] = np.clip(a * 255 + 0.5, 0, 255).astype(np.uint8)
    return Image.fromarray(out, 'RGBA')
