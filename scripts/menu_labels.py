"""Rodin labels for the status, wardrobe, location and song selection atlases."""
from PIL import Image

import gravstyle as G
from grav_labels import MENU, fit, text_w


STATUS = G.Style(
    outline_r=2.1, outline=(255, 255, 255), glow_r=2.6, glow=(17, 158, 188),
    stops=((0, (159, 215, 232)), (0.35, (124, 208, 231)), (0.39, (43, 179, 216)),
           (0.65, (42, 181, 211)), (1, (98, 200, 222))),
)
SONG = G.Style(outline_r=1.6, outline=(255, 255, 255), glow_r=2.4,
               fill_top=(88, 171, 255), fill_bottom=(22, 118, 241))
WARDROBE = G.Style(outline_r=0.85, outline=(65, 158, 174), glow_r=2.4,
                   glow=(0, 74, 90), glow_alpha=0.65)


def label(img, box, text, style, size, baseline, margin=2, suffix=''):
    left, top, right, bottom = box
    width, height = right - left, bottom - top
    runs = [G.Run(text, size)]
    if suffix:
        runs.append(G.Run(suffix, size * 0.72))
    runs, scale, advance = fit(runs, width - 2 * margin, 0.58)
    line = G.Label(runs, (width - advance) / 2, baseline, style=style, sx=scale)
    img.paste(G.render(line, width, height), (left, top))


def title_strip(text, width, height=32):
    # Both halves use the same Rodin size, horizontal scale and baseline.
    size = 26
    scale = 0.69
    advance = text_w(text, size, "UB") * scale
    line = G.Label([G.Run(text, size)], (width - advance) / 2, height / 2 + 10,
                   style=STATUS, sx=scale)
    return G.render(line, width, height)


def status(img):
    img.paste(title_strip("SUPER SONICO", 176), (0, 0))
    img.paste(title_strip("STATUS", 128), (0, 72))


def profile(img):
    # The second rotated sprite samples only 28 columns.
    for text, width, height, x in (("SUPER SONICO", 176, 32, 408), ("PROFILE", 136, 28, 444)):
        strip = title_strip(text, width, height)
        img.paste(strip.transpose(Image.Transpose.ROTATE_270), (x, 0))


def wardrobe(img):
    # The compact list and its transition overlay share these cells.
    for index, word in enumerate(('Head', 'Body', 'Hand', 'Feet', 'Legs')):
        x = 32 + index * 24
        label(img, (x, 72, x + 24, 96), word, WARDROBE, 12, 16, 1)
    label(img, (32, 96, 64, 120), 'Outfit', WARDROBE, 12, 16, 1)

    # Retain the original icons on the left of each heading.
    headings = [
        ((68, 184, 96, 216), 'Head'), ((115, 184, 160, 216), 'Outfit'),
        ((187, 184, 216, 216), 'Body'), ((173, 88, 200, 120), 'Hand'),
        ((201, 32, 232, 64), 'Legs'), ((225, 64, 256, 96), 'Feet'),
    ]
    for box, word in headings:
        label(img, box, word, WARDROBE, 15, 22, 1)


LOCATIONS = [
    (0, 0, 232, 'Photo Studio Chameleon'),
    (0, 24, 128, "Girl's Room"), (128, 24, 256, 'South Beach'),
    (0, 48, 64, 'Ruins'), (64, 48, 128, 'Garden'), (128, 48, 256, 'Desert Island'),
    (0, 72, 128, 'Classroom'), (128, 72, 256, 'City Lights'),
    (0, 96, 128, 'Mushroom Forest'), (128, 96, 256, 'Graveyard'),
    (0, 120, 128, 'Battlefield'), (128, 120, 184, 'Space'),
    (0, 144, 128, 'Hell'), (128, 144, 256, 'Park'),
    (0, 168, 160, 'Concert Hall'), (160, 168, 256, '4649'),
    (0, 192, 139, 'Beach Wave'), (139, 192, 256, 'Summer Fest'),
    (0, 216, 152, 'Outdoor Venue'),
]
EXTRA_LOCATIONS = [
    (0, 0, 168, 'Studio Shout'), (0, 24, 176, 'South Beach (Dusk)'),
    (0, 48, 184, 'Chaotic Rush'), (0, 72, 184, 'Tokyo Bay Festival'),
]


def locations(img):
    cells = LOCATIONS if img.height == 256 else EXTRA_LOCATIONS
    for x, y, right, word in cells:
        margin = 14 if word == 'Photo Studio Chameleon' else 3
        label(img, (x, y, right, y + 24), word, MENU, 18, 18.5, margin)


SONGS = (
    ('Happy☆LUCKY STAR!', 'Happy☆LUCKY STAR!', 'Passion Rocket', 'Passion Rocket',
     'Love & Peace+', 'Kichijoji Supersonic', 'Kichijoji Supersonic', 'First Love Flashlight',
     'Tears', 'Run High'),
    ('Run High', 'Thrill', 'Thrill', 'SPACE SHIP', 'SPACE SHIP', 'Onward, BLUE STAR!', 'GAME',
     'GAME', 'Music Fighter', 'Music Fighter'),
    ('Dream☆Again', 'Paradise☆Summer', "Wanderin' Night", 'Random', 'Tears'),
)
ARRANGED = ({1, 3, 6, 8}, {0, 2, 4, 7, 9}, set())


def songs(img, page):
    for row, title in enumerate(SONGS[page]):
        suffix = '  (Arr.)' if row in ARRANGED[page] else ''
        label(img, (0, row * 24, 320, row * 24 + 24), title, SONG, 19, 18, 5, suffix)
