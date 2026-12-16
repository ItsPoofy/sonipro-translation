"""Shared dimensions for the 256 px dialogue and mail buttons."""
WIDTH = 230.0
FONT_X = 14.5
SPACING = 0.5
TEXT = {"w": WIDTH, "font_x": FONT_X, "char_space": SPACING}
LAYOUTS = {
    ("ui_menu/layout_choice.arc", f"mui_choice_{variant}_d.bclyt"): {
        f"choicetext_{index:02}": TEXT for index in indices
    }
    for variant, indices in (("two", (0, 2)), ("three", (0, 2, 3)))
}
