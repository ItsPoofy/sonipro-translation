"""Show one centered headline throughout each point notification."""
import struct

ARCHIVE = "ui/lyt_parameter.arc"
LAYOUTS = {}
for variant in ("sonico", "sonico_down", "pink", "white", "black", "live", "gravure"):
    prefix = variant.split("_")[0]
    # The split heart has a seam at -21, with 76 px above and 36 below.
    center = 9.0 if variant == "sonico_down" else 0.0
    LAYOUTS[ARCHIVE, f"para_{variant}_u.bclyt"] = {
        "bar_00": {"w": 0, "h": 0},
        prefix + "0": {"w": 0, "h": 0},
        prefix + "1": {"x": 0, "y": center},
    }


def center_animation(name, blob):
    # Keep the fades and icon animation. Zero the two translation keys
    # and tangents which otherwise slide the headline in from the left.
    pane = name.split("_")[1] + "1"
    start = blob.index(pane.encode() + b"\0")
    track = start + struct.unpack_from("<I", blob, start + 24)[0]
    channel = track + struct.unpack_from("<I", blob, track + 8)[0]
    if blob[track:track + 4] != b"CLPA" or struct.unpack_from("<BBBxH", blob, channel) != (0, 0, 2, 2):
        raise ValueError(f"Unexpected point animation in {name}")
    keys = channel + struct.unpack_from("<I", blob, channel + 8)[0]
    result = bytearray(blob)
    for key in (keys, keys + 12):
        struct.pack_into("<ff", result, key + 4, 0, 0)
    return bytes(result)
