"""English text for Rodin sprites shared across the story and free modes."""
from dataclasses import replace

import numpy as np
from PIL import Image

from grav_labels import BANNER, MENU, PILL, POINT, plain
from menu_labels import label, profile


def solid(color):
    return replace(PILL, outline_r=0, fill_top=color, fill_bottom=color)


def glow(color, radius=3):
    return replace(MENU, outline=color, outline_r=1, glow=color, glow_r=radius, glow_alpha=0.85)


DARK = solid((0, 42, 49))
WHITE = solid((255, 255, 255))
BLUE = replace(POINT, fill_top=(33, 122, 249), fill_bottom=(100, 175, 255), glow_r=0)
MAIL = glow((8, 142, 159))
BLACK = glow((18, 18, 18))
GOLD = glow((225, 153, 0), 6)


def rows(img, box, height, words, style, size, base):
    left, top, right = box
    for word in words:
        label(img, (left, top, right, top + height), word, style, size, base)
        top += height


def chapters(img):
    rows(img, (0, 184, 256), 24, (
        "A Girl Like a Spring Breeze!", "Super Idol Freshman!", "From Kichijoji to the World!",
    ), BLUE, 19, 18)
    # The final title spans two adjacent sprites in a single line.
    label(img, (136, 120, 256, 144), "I'm Glad You're", BLUE, 18, 18)
    label(img, (208, 144, 256, 168), "Here!", BLUE, 18, 18)


def chapter_titles(img):
    rows(img, (0, 0, 256), 24, (
        "Straight from the Heart!", "Turn Around, Bellsta!", "A Challenger on Fire!",
        "Leaving One Tear Behind!", "A New National Idol!", "Halation Eighteen!",
        "Meet Sonico, It's Summer!", "Pearl of the Southern Isles!", "Ring Out to the Top!",
        "The Girl Who Changed My Youth!",
    ), BLUE, 19, 18)


def colorful(img):
    rows(img, (0, 128, 256), 42, ("COLORFUL EVENT END!", "COLORFUL EVENT START!"), BANNER, 31, 32)


def color_names(img):
    for row, color in enumerate(((73, 157, 246), (28, 28, 28), (253, 95, 140))):
        y = row * 39
        label(img, (0, y, 174, y + 39), "Colorful Event", glow(color), 25, 28)
    label(img, (0, 117, 135, 156), "White Event", glow((73, 157, 246)), 22, 27)
    label(img, (135, 117, 256, 156), "Pink Event", glow((253, 95, 140)), 22, 27)
    label(img, (0, 156, 135, 195), "Black Event", BLACK, 22, 27)


def challenge(img):
    rows(img, (0, 117, 232), 44, ("CHALLENGE START!", "CHALLENGE END!"), BANNER, 32, 33)


def performance(img):
    words = ("Camera Change", "Lights ON", "Lights OFF", "Effects ON", "Effects OFF")
    for x, color in ((0, (221, 183, 0)), (128, (136, 136, 136))):
        rows(img, (x, 0, x + 128), 32, ["☆" + word + "☆" for word in words], glow(color, 6), 17, 22)


def points(img):
    for y, color in [(104, (18, 18, 18)), (136, (250, 102, 145)), (168, (24, 192, 219))]:
        label(img, (0, y, 256, y + 32), "Colorful Points UP!!!", glow(color, 5), 24, 24)
    label(img, (0, 200, 256, 232), "Sonico Points UP!!!", glow((254, 98, 91), 5), 24, 24)


def scores(img):
    label(img, (0, 0, 256, 32), "Live Points UP!!!", glow((58, 89, 241), 5), 24, 24)
    label(img, (0, 32, 256, 64), "Gravure Points UP!!!", GOLD, 24, 24)
    down = replace(glow((0, 34, 164), 6), fill_bottom=(144, 144, 144))
    label(img, (0, 208, 256, 240), "Sonico Points DOWN!!!", down, 23, 24)


def questions(img):
    rows(img, (40, 71, 256), 19, (
        "Favorite place with Sonico?", "Favorite Sonico song?", "Choose a short message.",
    ), PILL, 15, 15)


def mail(img):
    label(img, (64, 139, 224, 163), "Mail received.", MAIL, 17, 18)
    label(img, (0, 208, 120, 232), "Sending mail...", MAIL, 17, 18)
    label(img, (0, 232, 160, 256), "Mail sent.", MAIL, 17, 18)


def tags(img):
    for index, word in enumerate(("Pink", "Natural", "White", "Black")):
        y = 32 + index * 24
        box = (5, y + 1, 80, y + 21)
        img.paste(img.getpixel((5, y + 9)), box)
        plain(img, box, word, WHITE if index in (0, 3) else DARK, 15, 15, "center")


def shop(img):
    for x, y, word in [(2, 44, "Tickets"), (2, 86, "Gear"), (53, 26, "Food")]:
        box = (x + 2, y + 23, x + 44, y + 34)
        # Extend the clean side of the blue gradient through the original text.
        strip = img.crop((x + 2, y + 23, x + 3, y + 34))
        img.paste(strip.resize((42, 11)), box)
        plain(img, box, word, DARK, 11, 10, "center", 0, sx_min=0.55)


def poster(img, word):
    box = (3, 59, 80, 82)
    img.paste(img.getpixel((3, 70)), box)
    plain(img, box, word, DARK, 14, 16, "center", 1)


def purchased(img):
    img.paste(img.getpixel((3, 63)), (3, 58, 61, 72))
    plain(img, (2, 57, 62, 73), "Owned", solid((252, 237, 0)), 13, 13, "center")


def theme(img):
    box = (19, 150, 78, 164)
    img.paste(img.getpixel((16, 156)), box)
    plain(img, box, "Theme", BLACK, 11, 10, "center")


def office(img):
    label(img, (0, 48, 72, 72), "Early Week", BLACK, 17, 18)
    label(img, (72, 48, 144, 72), "Late Week", BLACK, 17, 18)


def card(img):
    # The four headings sit on horizontal teal gradients with different lengths.
    for left, top, right, text in [
        (157, 48, 267, "★ Producer"),
        (81, 104, 203, "★ Favorite Place"),
        (81, 143, 164, "★ Favorite Song"),
        (81, 183, 186, "★ Message"),
    ]:
        colors = np.linspace(img.getpixel((left - 2, top + 7)), img.getpixel((right, top + 7)),
                             right - left, dtype=np.uint8)
        strip = Image.fromarray(np.repeat(colors[None, :, :], 15, axis=0))
        img.paste(strip, (left, top))
        plain(img, (left, top, right, top + 15), text, WHITE, 13, 12, "left", 1)


def sender(img):
    img.paste((125, 131, 117, 255), (15, 38, 49, 50))
    plain(img, (15, 37, 49, 51), "Other", BLACK, 11, 11, "center", 1)


BUILDERS = {
    ("ui/lyt_mail.arc", "mail_sender02.bclim"): sender,
    ("ui/lyt_gravure_set.arc", "connectbg_u00.bclim"): card,
    ("ui/lyt_status.arc", "calendar_month01.bclim"):
        lambda img: label(img, (0, 104, 54, 168), "Mo.", BLUE, 29, 43),
    ("ui_menu/layout_menu_profile.arc", "p_soniko01.bclim"): profile,
    ("ui/lyt_status.arc", "calendar_month02.bclim"): chapters,
    ("ui/lyt_status.arc", "calendar_month03.bclim"): chapter_titles,
    ("ui/lyt_status.arc", "calendar_month04.bclim"):
        lambda img: label(img, (0, 176, 256, 216), "★ Producer Rating ★", BLUE, 29, 30),
    ("ui/colorfull_event.arc", "colorfull_event_00.bclim"): colorful,
    ("ui/colorfull_event.arc", "colorfull_event_01.bclim"): color_names,
    ("ui/lyt_challenge.arc", "calendar_no.bclim"):
        lambda img: label(img, (0, 0, 144, 32), "Challenge", BLUE, 27, 25),
    ("ui/lyt_challenge.arc", "challenge_icon.bclim"): challenge,
    ("ui/lyt_livegame.arc", "free_live02.bclim"): performance,
    ("ui/lyt_parameter.arc", "parameter01.bclim"): points,
    ("ui/lyt_parameter.arc", "parameter02.bclim"): scores,
    ("ui/lyt_gravure_set.arc", "connect00.bclim"): questions,
    ("ui/lyt_gravure_set.arc", "sonico_change00.bclim"): tags,
    ("ui/lyt_mail.arc", "mail_phone00_u.bclim"):
        lambda img: label(img, (312, 216, 424, 240), "Incoming call...", MAIL, 16, 18),
    ("ui/lyt_mail.arc", "mail_phone01.bclim"): mail,
    ("ui/lyt_dlc_shop.arc", "dlc_00.bclim"): purchased,
    ("ui/lyt_dlc_shop.arc", "shop00.bclim"): shop,
    ("ui/lyt_dlc_shop.arc", "shop01.bclim"):
        lambda img: label(img, (0, 64, 128, 96), "DIRECT", replace(BLUE, fill_top=(30, 30, 30),
                                                                fill_bottom=(30, 30, 30)), 26, 26),
    ("ui_menu/layout_choice.arc", "cui_gravure_menu02.bclim"): theme,
    ("ui_menu/layout_jimusyo_menu.arc", "cui_story_menu00.bclim"): office,
    ("ui_menu/layout_jimusyo_menu.arc", "cui_story_menu01.bclim"):
        lambda img: label(img, (0, 96, 144, 112), "Choose an activity.", BLACK, 13, 13),
    ("ui_menu/layout_poster_menu.arc", "icon_poster00.bclim"): lambda img: poster(img, "Poster"),
    ("ui_menu/layout_poster_menu.arc", "icon_poster01.bclim"): lambda img: poster(img, "Default Poster"),
}
