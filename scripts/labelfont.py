"""Supersampled English label rendering for baked UI textures (FOT-NewRodin Pro)."""
import numpy as np
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont
from project_paths import FONT_ROOT

FONTS = {weight: str(FONT_ROOT / f"FOT-NewRodin_Pro_{weight}.otf")
         for weight in ('L', 'M', 'DB', 'EB', 'UB')}
SS = 8
_cap = {}


def cap_ratio(weight):
    if weight not in _cap:
        f = TTFont(FONTS[weight])
        os2 = f['OS/2']
        _cap[weight] = (getattr(os2, 'sCapHeight', 0) or int(0.72 * f['head'].unitsPerEm)) / f['head'].unitsPerEm
    return _cap[weight]


def render(text, w, h, cap=16.0, base=18.0, x0=2.0, weight='UB', align='left', max_w=None,
           min_scale=0.8, min_squeeze=0.78, tracking=0.0, fill=(255, 255, 255)):
    """Render text into a w x h RGBA image: white glyphs, anti-aliased by supersampling.

    The font is first shrunk (down to min_scale of cap height) and then condensed horizontally
    (down to min_squeeze) when the text is wider than the available space. A shrunk label keeps
    the vertical centre of a full-size cap line.
    """
    max_w = max_w if max_w is not None else w - x0 - 2
    scale = 1.0
    while True:
        px = cap / cap_ratio(weight) * scale * SS
        font = ImageFont.truetype(FONTS[weight], max(2, int(round(px))))
        wid = measure(font, text, tracking * SS * scale)
        if wid / SS <= max_w or scale <= min_scale:
            break
        scale -= 0.02
    big = Image.new('L', (int(wid + 16 * SS), h * SS), 0)
    d = ImageDraw.Draw(big)
    draw_text(d, font, text, 4 * SS, (base - cap * (1 - scale) / 2) * SS, tracking * SS * scale)
    bb = big.getbbox()
    if bb is None:
        return Image.new('RGBA', (w, h), fill + (0,))
    left = (bb[0] // SS) * SS
    right = -(-bb[2] // SS) * SS
    glyph = big.crop((left, 0, right, h * SS))
    gw = glyph.width / SS
    if gw > max_w:
        k = max(min_squeeze, max_w / gw)
        nw = max(SS, int(round(glyph.width * k / SS)) * SS)
        glyph = glyph.resize((nw, glyph.height), Image.LANCZOS)
    if align == 'center':
        # Place the ink's bounding box at 1/SS px precision so it sits exactly on the cell centre.
        xs = np.nonzero(np.asarray(glyph).sum(0))[0]
        shift = int(round(w * SS / 2 - (xs[0] + xs[-1] + 1) / 2))
        wide = Image.new('L', (w * SS, h * SS), 0)
        wide.paste(glyph, (shift, 0))
        canvas = wide.reduce(SS)
    else:
        small = glyph.reduce(SS)
        canvas = Image.new('L', (w, h), 0)
        if align == 'left':
            px0 = int(round(x0)) + left // SS - 4
        else:
            px0 = int(round(w - x0 - small.width))
        canvas.paste(small, (px0, 0))
    out = Image.new('RGBA', (w, h), fill + (0,))
    out.putalpha(canvas)
    return out


def measure(font, text, tracking):
    if not tracking:
        return font.getlength(text)
    return font.getlength(text) + tracking * (len(text) - 1)


def draw_text(d, font, text, x, y, tracking):
    if not tracking:
        d.text((x, y), text, font=font, fill=255, anchor='ls')
        return
    for ch in text:
        d.text((x, y), ch, font=font, fill=255, anchor='ls')
        x += font.getlength(ch) + tracking


def overflowed(img):
    """True when the render reaches the right edge (it was clipped, or has no margin)."""
    a = img.getchannel('A')
    w, h = img.size
    return a.crop((w - 1, 0, w, h)).getbbox() is not None
