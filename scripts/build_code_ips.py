"""Build exefs/code.ips with the English UI strings for code.bin.

Each translated string is written in place when it fits its slot (the bytes up
to the next non-zero byte). Strings that do not fit go into free space left in
other slots, and every pointer to them is rewritten.

The linker merged some short strings into the tails of longer ones (a table
pointing at 胸 inside 揺れる胸, or at the terminator of a string as an empty
string). Tail pointers get their own translated copy; terminator pointers keep
their NUL byte.

Usage: python -I scripts/build_code_ips.py <out.ips> <report.txt>
"""
import hashlib
import json
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from project_paths import CACHE_ROOT, LOCAL_ROOT  # noqa: E402
ROOT = str(LOCAL_ROOT)
from sonitext import glyph_px  # noqa: E402
from ui_tl_code1 import T as T1  # noqa: E402
from ui_tl_code2 import T as T2  # noqa: E402
from ui_tl_inline import INLINE, INLINE_UTF16  # noqa: E402

CODE_SHA1 = "46e9a3cf6b9418d3fdf48b4ad369b07a6f0477e0"  # retail v0 code.bin, decompressed
# msg_window text_00 (layout_msgwindow.arc): 278 px wide, 420-byte UTF-16 buffer.
# build_layouts.py draws it at MSG_SCALE, so a line holds 278 / MSG_SCALE px of
# full-size glyphs. Under a tutorial picture there is room for 6 full-size
# lines (7 at MSG_SCALE); a page without a picture holds 10.
MSG_SCALE = 0.85
BOX_PX = 278
PAGE_PX = int(BOX_PX / MSG_SCALE)  # tutorial pages: Japanese of 5+ lines
PICTURE_LINES = 7
BOX_LINES = 10
BOX_CHARS = 209

# Words that equal an address inside a string but are not pointers: Thumb
# instructions, ASCII key names, and packed layout data.
NOT_POINTERS = {0x2FB4, 0x228C68, 0x2392E4, 0x239F24, 0x24825C, 0x26C114, 0x2727F4}

# English for the merged tails that tables point at.
TAILS = {
    'プリティ': "Pretty",
    '各種設定をリセットします': "Reset all settings",
    '削除': "Delete",
    '終了': "Quit",
    'ステージ': "Stage",
    'カメレオン': "Chameleon",
    '日': "Sun",
    '？？？？？': "???",
    'ポーズを選んでください': "Choose a pose",
    '衣装を選んでください': "Choose an outfit",
    '設定を変更します': "Change settings",
    '決定': "Confirm",
    '鼻': "Nose",
    'お尻': "Butt",
    'ウエスト': "Waist",
    '鎖骨': "Collarbone",
    '髪': "Hair",
    'うなじ': "Nape",
    '胸': "Chest",
    '歌声': "Voice",
    '声': "Voice",
    '谷間': "Cleavage",
    '目': "Eyes",
    '爪': "Nails",
    '太もも': "Thighs",
    '笑顔': "Smile",
    'くびれ': "Curves",
    '口': "Mouth",
    '元気にいきましょう！': "Stay energetic!",
    '頑張りましょう！': "Let's do our best!",
    'ショートケーキ': "Shortcake",
    'クレープ': "Crepe",
    'ソフトクリーム': "Soft Serve",
    '味噌ラーメン': "Miso Ramen",
    'とんこつラーメン': "Tonkotsu Ramen",
    'メン': "Men",
    'マカロン': "Macaron",
}


def px(text):
    return sum(glyph_px(c) for c in text)


def wrap_to(text, width):
    """Greedy word wrap of each forced-break segment to width px."""
    out = []
    for seg in text.split("\n"):
        line = ""
        for word in seg.split(" "):
            cand = word if not line else (line + word if line.endswith("，") else line + " " + word)
            if line and px(cand) > width:
                out.append(line)
                line = word
            else:
                line = cand
        out.append(line)
    return "\n".join(out)


def to_game(text):
    # The full-width comma already ends in a gap, so the space after it is dropped.
    return text.replace(", ", "，").replace(",", "，")


def char_starts(raw):
    starts, i = set(), 0
    while i < len(raw):
        starts.add(i)
        i += 2 if (0x81 <= raw[i] < 0xA0 or raw[i] >= 0xE0) else 1
    return starts


def main(out_ips, report_path, expand_dlc=False):
    code = bytearray(open(os.path.join(ROOT, "game", "exefs", "code.bin"), "rb").read())
    orig = bytes(code)
    digest = hashlib.sha1(orig).hexdigest()
    if digest != CODE_SHA1:
        raise SystemExit(f"code.bin sha1 {digest} is not the retail build this patch targets")
    exh = open(os.path.join(ROOT, "game", "exheader.bin"), "rb").read()
    text_addr, text_pages, text_size = struct.unpack_from("<III", exh, 0x10)
    ro_addr, ro_pages, ro_size = struct.unpack_from("<III", exh, 0x20)
    ro_off = text_pages * 0x1000

    entries = json.load(open(CACHE_ROOT / "code_strings.json", encoding="utf-8"))
    table = {**T1, **T2}
    report = []

    ptrs = {}
    for o in range(0, len(code) - 3, 4):
        if o not in NOT_POINTERS:
            ptrs.setdefault(struct.unpack_from("<I", code, o)[0], []).append(o)

    def va(off):
        return (text_addr + off) if off < ro_off else (ro_addr + off - ro_off)

    todo = [e for e in entries if e["ja"] in table]
    missing = sorted(set(table) - {e["ja"] for e in todo})
    if missing:
        raise SystemExit(f"keys with no string in code.bin: {missing[:5]}")

    def encode(ja, en):
        en = to_game(en)
        if "\n" in ja or "\n" in en:
            jl = ja.count("\n") + 1
            ja_px = max(px(l) for l in ja.split("\n"))
            # Japanese pages of 5-6 lines sit under a picture; longer ones have none.
            limit = jl if jl <= 4 else PICTURE_LINES if jl <= 6 else BOX_LINES
            # Short strings also go to dialogs drawn at full size, so only the
            # ones that overflow at full width get the tutorial page width.
            wrapped = wrap_to(en, max(BOX_PX, ja_px))
            if jl > 4 or wrapped.count("\n") + 1 > limit:
                wrapped = wrap_to(en, max(PAGE_PX, ja_px))
                limit = max(limit, PICTURE_LINES)
            en = wrapped
            el = en.count("\n") + 1
            if el > max(jl, limit):
                report.append(f"LINES {jl}->{el}: {en!r}")
            if len(en) > BOX_CHARS:
                report.append(f"CHARS {len(en)}: {en[:40]!r}")
        else:
            jw, ew = px(ja), px(en)
            if ew > jw * 1.25 and ew - jw > 24:
                report.append(f"WIDE {jw}->{ew}px: {en!r}")
        return en.encode("cp932") + b"\x00"

    # items: (label, bytes, pointer offsets, slot offset or None, slot size, max in-place length)
    items = []
    for e in todo:
        raw = e["ja"].encode("cp932")
        starts = char_starts(raw)
        limit = None
        for k in range(1, e["cap"] + 1):
            refs = ptrs.get(e["va"] + k)
            if not refs:
                continue
            if k >= len(raw):
                limit = k + 1 if limit is None else min(limit, k + 1)
                report.append(f"EMPTY-STRING pointer at +{k} of {e['ja']!r} ({len(refs)} refs) kept")
            elif k in starts:
                tail = raw[k:].decode("cp932")
                if TAILS.get(tail) is None:
                    raise SystemExit(f"no English for merged tail {tail!r}")
                items.append((tail, encode(tail, TAILS[tail]), refs, None, 0, None))
                report.append(f"TAIL {tail!r} of {e['ja']!r} ({len(refs)} refs) -> new copy")
            else:
                raise SystemExit(f"pointer inside a character of {e['ja']!r} at +{k}: {refs}")
        items.append((e["ja"], encode(e["ja"], table[e["ja"]]), ptrs[e["va"]], e["off"], e["cap"] + 1, limit))

    # Zero padding between each segment's size and its last mapped page.
    # Text-segment padding contains executable hooks for DLC and gravure.
    free = [[ro_off + ro_size + 1, ro_pages * 0x1000 - ro_size - 1]]
    for start, n in free:
        if any(code[start - 1:start + n]):
            raise SystemExit(f"segment padding at {start:#x} is not empty")
    alloc = []
    n_inplace = 0
    for label, b, refs, off, size, limit in items:
        if off is None:
            alloc.append((label, b, refs))
            continue
        if limit is not None:
            if len(b) > limit:
                raise SystemExit(f"{label!r} must stay in place but needs {len(b)} > {limit} bytes")
            code[off:off + size] = b.ljust(size, b"\x00")
            n_inplace += 1
        elif len(b) <= size:
            code[off:off + size] = b.ljust(size, b"\x00")
            n_inplace += 1
            if size - len(b) > 1:
                free.append([off + len(b), size - len(b)])
        else:
            code[off:off + size] = b"\x00" * size
            free.append([off, size])
            alloc.append((label, b, refs))

    alloc.sort(key=lambda a: -len(a[1]))
    for label, b, refs in alloc:
        free.sort(key=lambda f: f[1])
        for f in free:
            # leave one NUL after whatever string ends just before this region
            start = f[0] + (1 if code[f[0] - 1] != 0 else 0)
            if f[0] + f[1] - start >= len(b):
                break
        else:
            raise SystemExit(f"no free space for {len(b)} bytes: {label!r}")
        code[start:start + len(b)] = b
        f[1] -= start + len(b) - f[0]
        f[0] = start + len(b)
        for p in refs:
            struct.pack_into("<I", code, p, va(start))

    # Inline text-segment strings: in place, within the string plus its
    # padding to the next word (the code after it is word-aligned).
    for off, (ja, en) in sorted(INLINE.items()):
        raw = ja.encode("cp932") + b"\x00"
        size = (len(raw) + 3) & ~3 if off % 4 == 0 else len(raw)
        if bytes(code[off:off + len(raw)]) != raw or any(code[off + len(raw):off + size]):
            raise SystemExit(f"inline string at {off:#x} is not {ja!r}")
        b = to_game(en).encode("cp932") + b"\x00"
        if len(b) > size:
            raise SystemExit(f"inline {off:#x}: {en!r} needs {len(b)} > {size} bytes")
        code[off:off + size] = b.ljust(size, b"\x00")
    for off, (ja, en) in INLINE_UTF16.items():
        raw = (ja + "\0").encode("utf-16-le")
        if bytes(code[off:off + len(raw)]) != raw:
            raise SystemExit(f"UTF-16 string at {off:#x} is not {ja!r}")
        b = (en + "\0").encode("utf-16-le")
        if len(b) > len(raw):
            raise SystemExit(f"UTF-16 {off:#x}: {en!r} too long")
        code[off:off + len(raw)] = b.ljust(len(raw), b"\x00")

    report.insert(0, f"{len(items)} strings + {len(INLINE) + len(INLINE_UTF16)} inline: {n_inplace} in place, {len(alloc)} relocated, "
                     f"{sum(f[1] for f in free)} bytes free")

    apply_heap_and_oom_fixes(code, report)
    from player_name import apply_name_keyboard
    apply_name_keyboard(code, report)
    apply_dialogue_timing(code, report)
    apply_date_order(code, report)
    apply_mail_line_width(code, report)
    apply_gravure_gyro_off(code, report)
    apply_gravure_yaw_arrows(code, report)
    if expand_dlc:
        from dlc_capacity import apply as apply_dlc_capacity
        apply_dlc_capacity(code, report)

    recs = []
    i = 0
    while i < len(code):
        if code[i] == orig[i]:
            i += 1
            continue
        j = i
        while j < len(code) and code[j] != orig[j] and j - i < 0xFFFF:
            j += 1
        recs.append((i, bytes(code[i:j])))
        i = j
    with open(out_ips, "wb") as f:
        f.write(b"PATCH")
        for off, data in recs:
            f.write(struct.pack(">I", off)[1:] + struct.pack(">H", len(data)) + data)
        f.write(b"EOF")
    open(report_path, "w", encoding="utf-8").write("\n".join(report) + "\n")
    print(report[0] + f"; {len(recs)} IPS records")


def enc_arm_imm(val):
    for r in range(16):
        rot = r * 2
        v = ((val << rot) | (val >> (32 - rot))) & 0xFFFFFFFF
        if v <= 0xFF:
            return (r << 8) | v
    raise ValueError(f"Unencodable ARM immediate: {val:#x}")


def enc_arm_branch(src_va, dst_va, cond=0xE, link=False):
    off = (dst_va - (src_va + 8)) >> 2
    assert -0x800000 <= off < 0x800000, f"Branch out of range: {src_va:#x} -> {dst_va:#x}"
    op = 0x0B000000 if link else 0x0A000000
    return (cond << 28) | op | (off & 0xFFFFFF)


def apply_heap_and_oom_fixes(code, report):
    BASE = 0x100000
    # Expand Scene Heap #1 by +2.00 MB (0x3ce000 -> 0x5ce000) using the 2 MB
    # unused APPMEM gap at *0x361420 + 0x7e0000..0x9e0000.
    heap_shifts = [
        (0x104CE8, 0x9E0000, 0x7E0000),
        (0x104D08, 0x800000, 0x600000),
        (0x10771C, 0xA00000, 0x800000),
        (0x104D90, 0xB00000, 0x900000),
        (0x19CAB4, 0x800000, 0x600000),
        (0x19CB38, 0xB00000, 0x900000),
    ] + [
        (va, 0xB00000, 0x900000)
        for va in (
            0x108224, 0x10C8AC, 0x10E28C, 0x115530, 0x117918, 0x119EE0, 0x11A71C,
            0x11E1A8, 0x11EC40, 0x1227C8, 0x130780, 0x13A83C, 0x1427E4, 0x1575F8,
            0x159A28, 0x15A344, 0x15AB80, 0x15BBFC, 0x15C344, 0x15D2C4, 0x15DD64,
            0x19BB98, 0x19BF44, 0x19BF74, 0x19BFBC, 0x19C6D8, 0x19CA54, 0x19CAB8,
        )
    ]
    for va, old_imm, new_imm in heap_shifts:
        off = va - BASE
        w = struct.unpack_from("<I", code, off)[0]
        assert (w & 0x0FE00000) == 0x02800000 and (w & 0xFFF) == enc_arm_imm(old_imm), f"Unexpected ADD at {va:#x}: {w:#x}"
        struct.pack_into("<I", code, off, (w & ~0xFFF) | enc_arm_imm(new_imm))

    # 0x130770 computes size via add r2, r8, #0x3cc000 (r8=0x2000 -> 0x3ce000); use #0x5c0000 (0x5c2000)
    w = struct.unpack_from("<I", code, 0x130770 - BASE)[0]
    assert (w & 0xFFF) == enc_arm_imm(0x3CC000)
    struct.pack_into("<I", code, 0x130770 - BASE, (w & ~0xFFF) | enc_arm_imm(0x5C0000))

    # All 21 0x3ce000 literal pool entries -> 0x5ce000
    lit_addrs = (
        0x108420, 0x10CA44, 0x10F1C0, 0x1156F8, 0x1181DC, 0x11A078, 0x11A9C0,
        0x11E470, 0x11ED00, 0x122DE0, 0x13AE04, 0x142A24, 0x1576C4, 0x159C78,
        0x15A4A8, 0x15AED4, 0x15BD60, 0x15C6A0, 0x15D500, 0x15E044, 0x19C4E0,
    )
    for va in lit_addrs:
        off = va - BASE
        assert struct.unpack_from("<I", code, off)[0] == 0x3CE000
        struct.pack_into("<I", code, off, 0x5CE000)

    # OOM NULL guards in .text tail padding (0x30AFC0..0x30B000)
    tramp_va = 0x30AFC0
    tramp_off = tramp_va - BASE
    assert code[tramp_off:tramp_off + 0x40] == b"\x00" * 0x40, "Trampoline region not empty"

    # Guard 1: 0x183D60 (`mov r6, r0` after Heap alloc `blx r3` at 0x183D54)
    assert struct.unpack_from("<I", code, 0x183D60 - BASE)[0] == 0xE1A06000  # mov r6, r0
    tramp1 = [
        0xE2506000,                          # subs r6, r0, #0
        0x058D5038,                          # streq r5, [sp, #0x38] (r5 == 0)
        enc_arm_branch(tramp_va + 8, 0x183F1C, cond=0x0),   # beq 0x183f1c
        enc_arm_branch(tramp_va + 12, 0x183D64, cond=0xE),  # b 0x183d64
    ]
    struct.pack_into("<I", code, 0x183D60 - BASE, enc_arm_branch(0x183D60, tramp_va))

    # Guard 2: 0x1A5810 (`ldr r0, [sp, #0x54]` inside 0x1A57D8 text formatter)
    tramp2_va = tramp_va + 16
    assert struct.unpack_from("<I", code, 0x1A5810 - BASE)[0] == 0xE59D0054  # ldr r0, [sp, #0x54]
    tramp2 = [
        0xE5950014,                          # ldr r0, [r5, #0x14]
        0xE3500000,                          # cmp r0, #0
        0x1595000C,                          # ldrne r0, [r5, #0xc]
        0x13500000,                          # cmpne r0, #0
        0x159D0054,                          # ldrne r0, [sp, #0x54]
        enc_arm_branch(tramp2_va + 20, 0x1A5814, cond=0x1),  # bne 0x1a5814
        0xE3E00001,                          # mvn r0, #1
        0xE5850010,                          # str r0, [r5, #0x10]
        0xE3A00000,                          # mov r0, #0
        enc_arm_branch(tramp2_va + 36, 0x1A5898, cond=0xE),  # b 0x1a5898
    ]
    struct.pack_into("<I", code, 0x1A5810 - BASE, enc_arm_branch(0x1A5810, tramp2_va))

    for i, insn in enumerate(tramp1 + tramp2):
        struct.pack_into("<I", code, tramp_off + i * 4, insn)

    report.insert(1, f"Heap #1 expanded +2MB (0x3ce000 -> 0x5ce000 at {len(lit_addrs)+1} sites, {len(heap_shifts)} shifts) + 2 OOM NULL guards")


def apply_date_order(code, report):
    """Save-slot date (formatter at 0x1F5D84) prints month/day/year instead of year/month/day.

    snprintf(buf, 0x100, fmt, year, month, day) becomes snprintf(buf, 0x100, fmt, month, day, year):
    month goes in r3, day and year on the stack. The format string is in ui_tl_inline.py.
    """
    base = 0x100000
    old = [0xE1C500D4, 0xE1CD00F0, 0xE5953000]  # ldrd r0,r1,[r5,#4]; strd r0,r1,[sp]; ldr r3,[r5]
    new = [
        0xE9951008,  # ldmib r5, {r3, ip}   r3 = month, ip = day
        0xE595E000,  # ldr lr, [r5]         lr = year
        0xE88D5000,  # stm sp, {ip, lr}     stack args: day, year
    ]
    for i, (o, n) in enumerate(zip(old, new)):
        off = 0x1F5DE0 + i * 4 - base
        assert struct.unpack_from("<I", code, off)[0] == o, f"Unexpected word at {off + base:#x}"
        struct.pack_into("<I", code, off, n)
    report.append("Save-slot date order: month/day/year")


MAIL_LINE_CHARS = 48


def apply_mail_line_width(code, report):
    """Mail bodies break every MAIL_LINE_CHARS characters instead of 12.

    The page builder (0x2054E4) cuts each body line into 12-character display lines, and the parser (0x18996C) counts
    display lines per body line as (n + 11) / 12. English lines are already broken by pixel width in mailtm.py, so the
    character limit only has to stay above the longest of them. 48 keeps the division a shift: (n + 47) / 6 >> 3.
    """
    base = 0x100000
    n = MAIL_LINE_CHARS
    assert n % 12 == 0 and n // 12 in (1, 2, 4, 8)
    shift = 1 + (n // 12).bit_length() - 1
    patches = [
        (0x205798, 0x1261500C, 0x12615000 | n),           # rsbne r5, r1, #n   room left on the line
        (0x205890, 0xE3A0500C, 0xE3A05000 | n),           # mov r5, #n         room on a new line
        (0x2058A8, 0xE350000C, 0xE3500000 | n),           # cmp r0, #n         line full
        (0x189B94, 0xE280000B, 0xE2800000 | (n - 1)),     # add r0, r0, #n-1
        (0x189BB4, 0xE1A010C0, 0xE1A01040 | shift << 7),  # mov r1, r0, asr #shift
    ]
    for va, old, new in patches:
        off = va - base
        assert struct.unpack_from("<I", code, off)[0] == old, f"Unexpected word at {va:#x}"
        struct.pack_into("<I", code, off, new)
    report.append(f"Mail bodies: {n} characters per display line")


def apply_dialogue_timing(code, report):
    """Count visible characters in both total length and each reveal step."""
    from dlc_capacity import assemble

    # 0x217838 expands highlights to BEL + c + RRGGBBAA and BEL + r.
    # Reuse the bounded byte-copy loop, cancelling its two counter increments
    # for control sequences only. Other text keeps the retail CP932 handling.
    address = 0x30AF00
    data = assemble("""
        cmp r0, #7
        bne ordinary
        ldrb r2, [r6, #1]
        cmp r2, #0x72
        moveq r1, #2
        beq control
        cmp r2, #0x63
        bne ordinary
        mov r1, #10
    control:
        add r2, r4, r1
        cmp r2, r5
        bhi 0x2014b4
        sub sl, sl, #1
        sub r8, r8, #1
        b 0x201484
    ordinary:
        cmp r0, #0x80
        b 0x20147c
    """, address)
    offset = address - 0x100000
    if address + len(data) > 0x30AF80 or any(code[offset:offset + len(data)]):
        raise ValueError("Dialogue timing patch space is unavailable")
    code[offset:offset + len(data)] = data
    code[0x101478:0x10147C] = assemble(f"b {address:#x}", 0x201478)
    report.append("Dialogue: exclude color and reset codes from reveal timing")


def apply_gravure_gyro_off(code, report):
    """Gravure shoot: with the gyro toggle off, the tilt requirement of Best Angle is waived.

    The UI updater (0x1550E4) keeps the current tilt state in nibble 0 of the word at obj+0x5EC8 and the shot's
    required tilt state in nibbles 1 and 2. With the gyro off it stored 1, so shots that required 0 (the tilted-down
    case) could never be best-angle. Now it stores the required value itself.
    """
    base = 0x100000
    cave_va = 0x30AF80
    entry_va = 0x155650
    resume_va = 0x15565C
    entry_off, cave_off = entry_va - base, cave_va - base
    assert struct.unpack_from("<I", code, entry_off)[0] == 0xE5901000  # ldr r1, [r0]
    assert code[cave_off:cave_off + 0x20] == b"\x00" * 0x20, "Gravure cave not empty"
    cave = [
        0xE5901000,  # ldr r1, [r0]
        0xE20120F0,  # and r2, r1, #0xf0       r2 = required tilt state << 4
        0xE3C1100F,  # bic r1, r1, #0xf
        0xE1811222,  # orr r1, r1, r2, lsr #4  current state = required state
        enc_arm_branch(cave_va + 16, resume_va),
    ]
    for i, word in enumerate(cave):
        struct.pack_into("<I", code, cave_off + i * 4, word)
    struct.pack_into("<I", code, entry_off, enc_arm_branch(entry_va, cave_va))
    report.append("Gravure: gyro off waives the tilt requirement")


def apply_gravure_yaw_arrows(code, report):
    """Gravure shoot: show a left or right arrow toward the nearest good yaw sector.

    The call to 0x154A0C that ends every frame of the shoot state machine goes through
    gravure_yaw_arrows.s, which shows the yaw_arrow_l / yaw_arrow_r panes added by build_layouts.
    """
    import keystone

    base = 0x100000
    cave_va = 0x30AC00
    call_va = 0x12FB54
    original_target = 0x154A0C
    call_off, cave_off = call_va - base, cave_va - base
    assert struct.unpack_from("<I", code, call_off)[0] == enc_arm_branch(call_va, original_target, link=True)
    source = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "gravure_yaw_arrows.s"), encoding="utf-8").read()
    cave, _ = keystone.Ks(keystone.KS_ARCH_ARM, keystone.KS_MODE_ARM).asm(source, cave_va)
    assert code[cave_off:cave_off + len(cave)] == b"\x00" * len(cave), "Yaw arrow cave not empty"
    assert cave_va + len(cave) <= 0x30AF00, "Yaw arrow cave overlaps dialogue timing"
    code[cave_off:cave_off + len(cave)] = bytes(cave)
    struct.pack_into("<I", code, call_off, enc_arm_branch(call_va, cave_va, link=True))
    report.append(f"Gravure: yaw arrows ({len(cave)} bytes at {cave_va:#x})")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], expand_dlc="--expand-dlc" in sys.argv[3:])
