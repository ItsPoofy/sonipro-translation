"""English for text baked into UI textures (BCLIM). Built by build_textures.py.

ATLAS: label atlases laid out as a grid of equal cells, one label per cell, listed column by
column (top to bottom). A None entry leaves the cell as it is (already English, or a number).
"""

CELL = (136, 24)

ATLAS = {
    ('ui_menu/layout_paneltitle.arc', 'panel_title00.bclim'): [
        # column 1
        'Main Menu', 'New Game', 'Load', 'Schedule', 'Produce', 'Daily Life', 'System', 'Present',
        'Go Out', 'Status',
        # column 2
        'Profile', 'Shop', 'Options', 'Save', 'Home', 'Mail Box', 'Reply Mail', 'Poster', 'Event',
        'Talking',
        # column 3
        'Gravure', 'Live', 'Trust', 'Challenge', 'Event', 'Key Help', 'Outfit Genre', 'Outfit Select',
        'Background', 'Gravure Shoot',
    ],
    ('ui_menu/layout_paneltitle.arc', 'panel_title01.bclim'): [
        'Advice', 'Song Select', 'Difficulty', 'Stage', 'Free Mode', 'Free Live', 'Live Viewing',
        'Happening', 'Free Gravure', 'Library',
        'Event CG', 'Photo Album', "Sonico's Room", 'Music', 'Set Select', 'Extra Content', 'AR Mode',
        'Frame Select', 'StreetPass', 'Front',
        'Back', 'Register', 'Card List', 'Orders', 'Tasks', 'Formal Select', 'Save', 'Manage Menu',
        'Prologue', 'Gravure Pose',
    ],
    ('ui_menu/layout_paneltitle.arc', 'panel_title02.bclim'): [
        'Colorful Points', 'Event Trigger', 'Title Menu', 'Gallery', 'True End', 'Check Mail',
        'Trust Talk', 'Produce Talk', 'Advice Talk', 'Sub-Event Talk',
        'Visit', 'Pose Select', 'Card Settings', None, None, None, None, None, None, None,
        None, None, None, None, 'Save Image Data', 'Request Details', 'Gravure Practice',
        'Live Practice', 'Ticket', None,
    ],
}


# Panel buttons (cui_storychoice_wNN, 128x64): icon above, one label line below. The text is
# dark teal on the flat button fill, in capitals like the game's own English variants.
BUTTON = {
    0: 'TALK', 1: 'PRESENT', 2: 'OPTIONS', 3: 'SYSTEM', 5: 'SHOP', 6: 'STATUS', 8: 'SAVE',
    9: 'GRAVURE LESSON', 10: 'OFF', 11: 'CHALLENGE', 12: 'LIVE LESSON', 13: 'NYAN-Q',
    14: 'GO OUT', 15: 'CHECK MAIL', 16: 'POSTER', 17: 'TITLE', 19: 'PROFILE', 20: 'SLEEP',
    21: 'CHAOTIC RUSH', 23: 'STORY', 24: 'FREE MODE', 25: 'STREETPASS', 26: 'FREE LIVE',
    27: 'FREE GRAVURE', 28: 'LIBRARY', 29: 'CARD SETUP', 30: 'CARD LIST', 31: 'SET SELECT',
    32: 'OUTFITS', 33: 'MUSIC PLAYER', 34: 'SONICO ROOM', 36: 'AUDIENCE', 37: 'LIVE',
    35: 'PHOTO ALBUM', 38: 'GRAVURE', 41: 'RANDOM', 44: 'RE-SETUP', 45: 'CONTINUE', 46: 'MENU', 47: 'FRONT',
    48: 'BACK', 49: 'NEW GAME', 50: 'CONTINUE', 51: 'AR MODE', 52: 'EXTRA CONTENT',
    53: 'EVENT CG', 54: 'PRODUCE', 55: 'DAILY LIFE', 56: 'NATURAL', 57: 'BLACK', 58: 'PINK',
    59: 'WHITE', 60: 'NO FRAME', 61: 'NORMAL CAMERA', 62: 'SEPIA CAMERA', 63: 'FRAME SETUP',
    64: 'CAMERA SETUP', 65: 'CHANGE POSE', 66: 'RESET', 67: 'FOCUS', 68: 'CHANGE FACE',
    69: 'GALLERY', 70: 'BUY CONTENT', 71: 'FIRST BONUS', 72: 'MANAGE CONTENT', 74: 'OFF',
}
# Variants whose label differs from the slot's usual one (key: slot number, then variant id).
BUTTON_VARIANT = {'w14_7ab0': 'VISIT'}
# Slots drawn big and white over a faint watermark.
BUTTON_BIG = {39: 'NORMAL', 40: 'HARD'}
# Variants the game already has in English (first 4 hex digits of the decoded image's PNG md5).
BUTTON_ENGLISH = {'w06_dcc0', 'w09_4dfe', 'w10_4edf', 'w11_0b80', 'w12_bce3', 'w14_47d7',
                  'w17_47f7', 'w18_4294', 'w22_d21f', 'w33_ffe8', 'w34_7d51', 'w35_d714',
                  'w36_3265', 'w37_2a6a', 'w38_e78b'}


# Free-form white label regions: (arc, texture) -> [(box x0, y0, x1, y1, text)]. The box is
# cleared and the English drawn left-aligned in it, baseline 18 px below the box top.
REGION = {
    ('ui_menu/layout_paneltitle.arc', 'panel_calender.bclim'): [
        (45, 96, 181, 120, 'Title Menu'),
    ],
    ('ui/lyt_eventcg.arc', 'cui_gravure_theme_d.bclim'): [
        (0, 0, 94, 24, 'Wild'), (0, 24, 94, 48, 'Pop'), (0, 48, 94, 72, 'Sexy'), (0, 72, 94, 96, '&'),
        (96, 0, 196, 24, 'Gorgeous'), (96, 24, 196, 48, 'Powerful'), (96, 48, 196, 72, 'Pretty'),
        (96, 72, 196, 96, 'Theme'),
    ],
}


# Baked English the game spells wrong, redrawn in a pixel font: (arc, texture) ->
# [(erase box x0, y0, x1, y1, fill rgb, ink box x0, y0, x1, y1, ink rgb, text, font file)].
# The ink box is where the letters go (stretched to fill it); the erase box is repainted flat first.
RESPELL = {
    ('ui_menu/layout_calender_week.arc', 'mui_calendar_week02.bclim'): [
        (86, 212, 192, 225, (253, 187, 0), 88, 213, 186, 225, (21, 0, 0), 'CALENDAR', 'KARNIVOR.ttf'),
    ],
}
