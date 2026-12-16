"""English labels for the gravure UI atlases, drawn in the same outlined Rodin style as the Japanese originals."""
import dataclasses

import numpy as np
from PIL import Image

import gravstyle as G

YELLOW = (250, 220, 0)

MENU = G.Style(embolden=0.15, outline_r=1.2, outline=(5, 73, 141), glow_r=3.0, glow=(8, 74, 156), glow_alpha=0.33)
POINT = G.Style(outline_r=1.2, outline=(255, 255, 255), glow_r=2.5, glow=(40, 120, 230), glow_alpha=0.35,
                fill_top=(0, 130, 255), fill_bottom=(10, 95, 215))
THEME = G.Style(outline_r=1.2, outline=(0, 64, 144), glow_r=2.5, glow=(0, 64, 144), glow_alpha=0.3)
SIJI = G.Style(embolden=0.45, outline_r=1.2, outline=(16, 64, 128), glow_r=2.5, glow=(30, 90, 170), glow_alpha=0.3)
PILL = G.Style(outline_r=0.8, outline=(0, 62, 78), glow_r=0, fill_top=(255, 255, 255), fill_bottom=(225, 245, 250))
PILL_OFF = dataclasses.replace(PILL, fill_top=(140, 150, 155), fill_bottom=(120, 132, 138), outline=(10, 70, 85))
BEST = G.Style(outline_r=0.6, outline=(215, 190, 0), glow_r=0, fill_top=(255, 255, 235), fill_bottom=(255, 250, 200))
BANNER = G.Style(embolden=0.7, outline_r=1.7, outline=(58, 58, 68), ring_r=2.4, ring=(255, 255, 255), glow_r=3.5,
                 glow=(10, 10, 25), glow_alpha=0.55,
                 stops=((0.0, (255, 255, 255)), (0.38, (214, 214, 226)), (0.5, (128, 128, 146)),
                        (0.58, (176, 176, 194)), (0.8, (232, 232, 244)), (1.0, (205, 205, 220))))

ROT = 14.0


def text_w(text, px, weight='UB'):
    return G._font(weight, px).getlength(text) / G.SS


def clear(img, box):
    img.paste(Image.new('RGBA', (box[2] - box[0], box[3] - box[1]), (0, 0, 0, 0)), box[:2])


def inpaint(img, box, from_right=False):
    """Replace a label with the background: interpolated between the columns just outside the box, or
    copied from the right-hand column when the left side is crowded by an icon's glow."""
    x0, y0, x1, y1 = box
    a = np.asarray(img).astype(np.float32)
    left, right = a[y0:y1, x0 - 1], a[y0:y1, x1]
    t = ((np.arange(x0, x1) - (x0 - 1)) / (x1 - (x0 - 1)))[None, :, None]
    if from_right:
        t = np.ones_like(t)
    a[y0:y1, x0:x1] = left[:, None, :] * (1 - t) + right[:, None, :] * t
    img.paste(Image.fromarray(a.astype(np.uint8), 'RGBA'))


def draw(img, label):
    img.alpha_composite(G.render(label, *img.size))


def fit(runs, max_w, min_sx=0.72):
    """Return (runs scaled to fit, sx, drawn width)."""
    width = sum(text_w(r.text, r.px, r.weight) for r in runs)
    sx = 1.0
    if width > max_w:
        sx = max(min_sx, max_w / width)
        if width * sx > max_w + 0.01:
            k = max_w / (width * sx)
            runs = [dataclasses.replace(r, px=r.px * k) for r in runs]
            width *= k
    return runs, sx, width * sx


def plain(img, box, text, style, px, base, align='left', margin=2.0, weight='UB', sx_min=0.72, fill=None):
    x0, y0, x1, y1 = box
    runs, sx, width = fit([G.Run(text, px, weight, fill)], (x1 - x0) - 2 * margin, sx_min)
    x = x0 + margin if align == 'left' else x0 + ((x1 - x0) - width) / 2
    draw(img, G.Label(runs, x, y0 + base, 0, style, sx=sx))


def siji(img, box, line1, line2=None, rot=ROT, big=30.0, mid=24.0, small=19.0, max_w=64.0, yellow=True):
    """Two-line tilted menu label: the first letter yellow and larger, then white lines like the originals."""
    x0, y0, x1, y1 = box
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    first, rest = (line1[0], line1[1:]) if yellow else ('', line1)
    runs1 = ([G.Run(first, big, 'UB', YELLOW)] if first else []) + [G.Run(rest, mid, 'UB')]
    w1 = sum(text_w(r.text, r.px) for r in runs1)
    w2 = text_w(line2, small) if line2 else 0
    sx1 = max(0.72, min(1.0, max_w / w1))
    sx2 = max(0.72, min(1.0, max_w / w2)) if line2 else 1.0
    k = min(1.0, max_w / (w1 * sx1), (max_w / (w2 * sx2)) if line2 else 1.0)
    runs1 = [dataclasses.replace(r, px=r.px * k) for r in runs1]
    w1 *= k * sx1
    # Center the actual rotated ink, including the larger yellow initial.
    cell = Image.new('RGBA', (x1 - x0, y1 - y0))
    cx, cy = cell.width / 2, cell.height / 2
    base1 = 27.5 if line2 else 38.0
    draw(cell, G.Label(runs1, cx - w1 / 2, base1, rot, SIJI, sx=sx1, pivot=(cx, cy)))
    if line2:
        draw(cell, G.Label([G.Run(line2, small * k, 'UB')], cx - w2 * k * sx2 / 2, 48.5, rot, SIJI, sx=sx2,
                          pivot=(cx, cy)))
    left, top, right, bottom = cell.getchannel('A').point(lambda a: 255 if a >= 96 else 0).getbbox()
    dx = round(cx - (left + right) / 2)
    dy = round(cy - (top + bottom) / 2)
    img.alpha_composite(cell, (x0 + dx, y0 + dy))


def theme_word(img, box, word, rot=9.0, big=27.0, mid=22.0):
    x0, y0, x1, y1 = box
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    runs = [G.Run(word[0], big, 'UB', YELLOW), G.Run(word[1:], mid, 'UB')]
    runs, sx, width = fit(runs, (x1 - x0) - 4, 0.68)
    draw(img, G.Label(runs, cx - width / 2, cy + 8, rot, SIJI, sx=sx, pivot=(cx, cy)))


def menu01(img):
    for box in ((0, 0, 256, 48), (0, 48, 144, 72)):
        clear(img, box)
    cells = [((0, 0, 88, 24), 'Theme:'), ((88, 0, 176, 24), 'Location:'), ((176, 0, 256, 24), 'Sexy'),
             ((0, 24, 72, 48), 'Wild'), ((72, 24, 168, 48), 'Gorgeous'), ((168, 24, 232, 48), 'Pop'),
             ((232, 24, 256, 48), '&'), ((0, 48, 72, 72), 'Powerful'), ((72, 48, 144, 72), 'Pretty')]
    for box, text in cells:
        align = 'left' if text in ('Theme:', 'Location:') else 'center'
        plain(img, box, text, MENU, 18.3, 18.5, align, 4.0)


def result02(img):
    # The digits, MG, PT, RANK, the ordinals and the X/O marks stay; only the Japanese words are cleared.
    for box in ((0, 17, 112, 34), (0, 34, 256, 49), (0, 49, 112, 66), (0, 62, 150, 82), (0, 78, 150, 98),
                (0, 94, 180, 114), (0, 110, 150, 128), (150, 66, 256, 96)):
        clear(img, box)
    cells = [((0, 16, 112, 32), 'Muse Gold', POINT), ((0, 32, 119, 48), 'Gravure Points', POINT),
             ((125, 32, 254, 48), 'Challenge Points', POINT), ((0, 48, 112, 64), 'Sonico Points', POINT),
             ((72, 96, 176, 112), 'Live Points', POINT), ((0, 64, 80, 80), 'Gorgeous', THEME),
             ((0, 80, 48, 96), 'Pop', THEME), ((48, 80, 112, 96), 'Wild', THEME),
             ((0, 96, 72, 112), 'Pretty', THEME), ((0, 112, 72, 128), 'Powerful', THEME),
             ((72, 112, 144, 128), 'Sexy', THEME)]
    for box, text, st in cells:
        plain(img, box, text, st, 13.2, 13.3, 'center' if st is THEME else 'left', 2.0)
    plain(img, (152, 66, 246, 96), 'Results', POINT, 30.0, 23.0, 'center', 0.0, sx_min=0.6)



def menu04(img):
    for box in ((96, 0, 256, 128),):
        clear(img, box)
    siji(img, (96, 0, 176, 64), 'Pose', 'Change')
    siji(img, (176, 0, 256, 64), 'Face', 'Change')
    siji(img, (96, 64, 176, 128), 'Focus', 'Adjust')
    siji(img, (176, 64, 256, 128), 'Back', None, big=30.0, mid=24.0)


def menu06(img):
    clear(img, (0, 0, 240, 128))
    siji(img, (0, 0, 80, 64), 'Camera', 'Settings')
    siji(img, (80, 0, 160, 64), 'Shooting', 'Mode')
    siji(img, (160, 0, 240, 64), 'Manual', None, big=28.0, mid=22.0)
    siji(img, (0, 64, 80, 128), 'End', 'Shooting')
    siji(img, (80, 64, 160, 128), 'Reset', None, big=28.0, mid=22.0)
    siji(img, (160, 64, 240, 128), 'Auto', None, big=28.0, mid=22.0)


def menu07(img):
    clear(img, (0, 0, 216, 24 + 40))
    clear(img, (0, 64, 128, 128))
    siji(img, (0, 0, 80, 64), 'Soft', 'Focus')
    siji(img, (80, 0, 160, 64), 'Sepia', None, big=28.0, mid=22.0)
    plain(img, (160, 0, 216, 24), 'None', MENU, 17.5, 18.5, 'center')
    siji(img, (0, 64, 80, 128), 'Normal', 'Camera')


def menu05(img):
    clear(img, (96, 0, 246, 128))
    for box, word in (((96, 0, 168, 40), 'Wild'), ((168, 0, 240, 40), 'Pop'), ((96, 40, 171, 87), 'Gorgeous'),
                      ((171, 40, 245, 87), 'Powerful'), ((96, 87, 171, 128), 'Sexy'), ((171, 87, 246, 128), 'Pretty')):
        theme_word(img, box, word)


def menu03(img):
    # The gallery/AR version uses two 96 px cells, the shoot uses 121 px.
    # Detect the transparent gap between the pills in the original alpha.
    compact = img.getpixel((96, 68))[3] == 0
    stride = 96 if compact else 121
    start, end = (25, 90) if compact else (23, 113)
    for x, text, style in ((0, 'Gyro ON', PILL), (stride, 'Gyro OFF', PILL_OFF)):
        left, right = x + start, x + end
        # Preserve the rounded ends and original icon while clearing all the old ink.
        background = Image.new('RGBA', (end - start, 14), (5, 161, 178, 187))
        alpha = np.asarray(img.crop((left, 61, right, 75)).getchannel('A'))
        background.putalpha(Image.fromarray(np.minimum(alpha, 187)))
        img.paste(background, (left, 61))
        plain(img, (left, 56, right, 80), text, style, 13.0, 16.5, 'center', 1.0)
    inpaint(img, (36, 107, 100, 118))
    plain(img, (35, 104, 101, 120), 'Best Position', PILL, 9.0, 11.5, 'left', 1.0, weight='DB')
    best_angle(img)


def best_angle(img):
    """Replace the text only; the icon and bar stay as drawn. The caps are centred on the icon's centre row."""
    inpaint(img, (169, 103, 244, 119))
    plain(img, (174, 0, 240, 128), 'Best Angle', BEST, 13.6, 116.5, 'center', 0.0)


def satuei(img):
    clear(img, (0, 118, 170, 161))
    clear(img, (0, 161, 170, 205))
    plain(img, (0, 118, 166, 160), 'SHOOT START!!', BANNER, 33.0, 33.0, 'center', 5.0, sx_min=0.6)
    plain(img, (0, 162, 166, 204), 'SHOOT END!!', BANNER, 33.0, 33.0, 'center', 5.0, sx_min=0.6)


GREEN = G.Style(outline_r=0.4, outline=(205, 245, 170), glow_r=0, fill_top=(10, 18, 6), fill_bottom=(10, 18, 6))
PINK = G.Style(embolden=0.2, outline_r=0.6, outline=(236, 120, 190), glow_r=0, fill_top=(255, 255, 255), fill_bottom=(255, 238, 248))
# Calendar week tags: text box (x0, y0, x1, y1) of each green bubble in the 256x256 atlas, and the English for it.
WEEK_BUBBLES = [
    ((9, 5, 80, 19), 'Event Gig'), ((96, 5, 167, 19), 'Live'),
    ((9, 41, 80, 55), 'Guerrilla Live'), ((96, 41, 167, 55), 'Bay Fest Bid'),
    ((9, 77, 80, 91), 'Live Show'), ((96, 77, 167, 91), 'Joint Live'),
    ((9, 113, 80, 127), 'First Live'),
]


def tile_x(img, box, src_x):
    """Fill a box with the pink dot pattern by repeating the four clean columns at src_x."""
    x0, y0, x1, y1 = box
    a = np.asarray(img).copy()
    for x in range(x0, x1):
        a[y0:y1, x] = a[y0:y1, src_x + (x - x0) % 4]
    img.paste(Image.fromarray(a, 'RGBA'))


def tile_y(img, box, src_y):
    x0, y0, x1, y1 = box
    a = np.asarray(img).copy()
    for y in range(y0, y1):
        a[y, x0:x1] = a[src_y + (y - y0) % 4, x0:x1]
    img.paste(Image.fromarray(a, 'RGBA'))


def week01(img):
    for box, text in WEEK_BUBBLES:
        inpaint(img, box)
        plain(img, box, text, GREEN, 12.5, 12.0, 'center', 1.0, sx_min=0.6)
    tile_x(img, (94, 110, 170, 135), 92)
    plain(img, (94, 110, 170, 135), 'Late Week', PINK, 17.0, 17.0, 'center', 2.0, sx_min=0.6)
    tile_x(img, (8, 148, 82, 171), 6)
    plain(img, (8, 148, 82, 171), 'Early Week', PINK, 17.0, 17.0, 'center', 2.0, sx_min=0.6)
    tile_y(img, (180, 78, 202, 155), 77)
    strip = Image.new('RGBA', (77, 22), (0, 0, 0, 0))
    plain(strip, (0, 0, 77, 22), 'WEEKEND', PINK, 17.0, 17.0, 'center', 1.0, sx_min=0.6)
    img.alpha_composite(strip.rotate(90, expand=True), (180, 78))


BUILDERS = {
    'mui_calendar_week01.bclim': week01,
    'cui_gravure_menu01.bclim': menu01,
    'cui_gravure_menu03.bclim': menu03,
    'cui_gravure_menu04.bclim': menu04,
    'cui_gravure_menu05.bclim': menu05,
    'cui_gravure_menu06.bclim': menu06,
    'cui_gravure_menu07.bclim': menu07,
    'result02.bclim': result02,
    'cui_gravure_satuei.bclim': satuei,
}
