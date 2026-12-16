"""darc archive and CLYT txt1 helpers."""
import struct


def darc_read(b):
    """Return (header bytes, table bytes, [(name, is_dir, a, c)], files {index: bytes})."""
    hdr_size = struct.unpack_from("<H", b, 6)[0]
    to, tl, do = struct.unpack_from("<III", b, 0x10)
    n = struct.unpack_from("<I", b, to + 8)[0]
    names = to + n * 12
    entries, files = [], {}
    for i in range(n):
        no, a, c = struct.unpack_from("<III", b, to + i * 12)
        is_dir = no >> 24
        s = b[names + (no & 0xFFFFFF):]
        j = 0
        while s[j:j + 2] != b"\0\0":
            j += 2
        name = s[:j].decode("utf-16-le")
        entries.append((name, is_dir, a, c))
        if not is_dir:
            files[i] = b[a:a + c]
    return b[:hdr_size], b[to:to + tl], entries, files, to, do


def darc_write(b, replace):
    """Rebuild darc b with files[i] replaced from replace {name: bytes}."""
    hdr, table, entries, files, to, do = darc_read(b)
    table = bytearray(table)
    out = bytearray(b[:do])
    for i, (name, is_dir, a, c) in enumerate(entries):
        if is_dir:
            continue
        data = replace.get(name, files[i])
        align = 0x80
        while len(out) % align:
            out.append(0)
        struct.pack_into("<II", table, i * 12 + 4, len(out), len(data))
        out += data
    out[to:to + len(table)] = table
    struct.pack_into("<I", out, 0x0C, len(out))
    return bytes(out)


def clyt_txt1(b):
    """Yield (section offset, pane name, buf bytes, string) for each txt1."""
    hs = struct.unpack_from("<H", b, 6)[0]
    n = struct.unpack_from("<I", b, 0x10)[0]
    p = hs
    for _ in range(n):
        magic, size = b[p:p + 4], struct.unpack_from("<I", b, p + 4)[0]
        if magic == b"txt1":
            buf, sl = struct.unpack_from("<HH", b, p + 0x4C)
            to = struct.unpack_from("<I", b, p + 0x58)[0]
            text = b[p + to:p + to + sl].decode("utf-16-le").rstrip("\0")
            yield p, b[p + 0xC:p + 0x1C].split(b"\0")[0].decode("ascii"), buf, text
        p += size


def clyt_rewrite(b, fn):
    """fn(pane, buf, text) -> (new_buf, new_text). Returns rebuilt CLYT."""
    hs = struct.unpack_from("<H", b, 6)[0]
    n = struct.unpack_from("<I", b, 0x10)[0]
    out = bytearray(b[:hs])
    p = hs
    for _ in range(n):
        magic, size = b[p:p + 4], struct.unpack_from("<I", b, p + 4)[0]
        sec = bytearray(b[p:p + size])
        if magic == b"txt1":
            buf, sl = struct.unpack_from("<HH", sec, 0x4C)
            to = struct.unpack_from("<I", sec, 0x58)[0]
            if to + ((sl + 3) & ~3) != size:
                raise ValueError("txt1 has data after its string")
            text = sec[to:to + sl].decode("utf-16-le").rstrip("\0")
            pane = sec[0xC:0x1C].split(b"\0")[0].decode("ascii")
            new_buf, new_text = fn(pane, buf, text)
            s = (new_text + "\0").encode("utf-16-le") if new_text or sl else b""
            if len(s) > new_buf:
                raise ValueError(f"{pane}: {new_text!r} longer than buffer {new_buf}")
            sec = sec[:to] + s + b"\0" * (-len(s) % 4)
            struct.pack_into("<HH", sec, 0x4C, new_buf, len(s))
            struct.pack_into("<I", sec, 4, len(sec))
        out += sec
        p += size
    struct.pack_into("<I", out, 0x0C, len(out))
    return bytes(out)


# Float fields in a pane section, by offset from the section start. font_* and char_space are txt1 only.
PANE_FIELDS = {"x": 0x24, "y": 0x28, "w": 0x44, "h": 0x48, "font_x": 0x64, "font_y": 0x68, "char_space": 0x6C}
TXT1_BYTES = {"text_origin": 0x54, "line_align": 0x55}
TXT1_FIELDS = {"font_x", "font_y", "char_space"} | TXT1_BYTES.keys()


def clyt_set_panes(b, changes):
    """changes {pane name: {field: float}}. Returns the CLYT with those pane fields replaced."""
    out = bytearray(b)
    hs = struct.unpack_from("<H", b, 6)[0]
    n = struct.unpack_from("<I", b, 0x10)[0]
    p, seen = hs, set()
    for _ in range(n):
        magic, size = b[p:p + 4], struct.unpack_from("<I", b, p + 4)[0]
        if magic in (b"pan1", b"pic1", b"txt1", b"wnd1", b"bnd1"):
            pane = b[p + 0xC:p + 0x1C].split(b"\0")[0].decode("ascii")
            for field, value in changes.get(pane, {}).items():
                if field in TXT1_FIELDS and magic != b"txt1":
                    raise ValueError(f"{pane}: {field} on a {magic!r} pane")
                if field in TXT1_BYTES:
                    out[p + TXT1_BYTES[field]] = value
                else:
                    struct.pack_into("<f", out, p + PANE_FIELDS[field], value)
            if pane in changes:
                seen.add(pane)
        p += size
    missing = set(changes) - seen
    if missing:
        raise ValueError(f"panes not found: {sorted(missing)}")
    return bytes(out)


def clyt_chunks(b):
    """Return [(tag, bytes)] for every section of a CLYT."""
    hs = struct.unpack_from("<H", b, 6)[0]
    n = struct.unpack_from("<I", b, 0x10)[0]
    out, p = [], hs
    for _ in range(n):
        size = struct.unpack_from("<I", b, p + 4)[0]
        out.append((b[p:p + 4], b[p:p + size]))
        p += size
    return out


def clyt_join(b, chunks):
    hs = struct.unpack_from("<H", b, 6)[0]
    out = bytearray(b[:hs]) + b"".join(c for _, c in chunks)
    struct.pack_into("<I", out, 0x0C, len(out))
    struct.pack_into("<I", out, 0x10, len(chunks))
    return bytes(out)


def _pane_name(chunk):
    return chunk[0xC:0x1C].split(b"\0")[0].decode("ascii")


def clyt_sync_picture_uvs(layout, names):
    """Keep each transition picture on the same atlas cell as its static counterpart."""
    chunks = clyt_chunks(layout)
    sources = {_pane_name(data): data[96:128] for tag, data in chunks if tag == b"pic1"}
    overlays = {name + "_00": sources[name] for name in names}
    for index, (tag, data) in enumerate(chunks):
        if tag == b"pic1" and _pane_name(data) in overlays:
            uv = overlays.pop(_pane_name(data))
            chunks[index] = (tag, data[:96] + uv + data[128:])
    if overlays:
        raise ValueError(f"Missing overlay pictures: {sorted(overlays)}")
    return clyt_join(layout, chunks)


def clyt_add_arrow_pics(b, template, arrows):
    """Add one hidden picture pane and a one-pane group per arrow, as children of the root pane.

    template: name of an existing pic1 pane to copy (its material is copied too, so animations that
    target the original material do not touch the new panes). arrows: [(name, x, y, w, h, uv)], uv being (u0, v0, u1, v1) or the four corners as 8 floats (TL, TR, BL, BR).
    Each group has the pane's name, so the game can find the pane by name and show or hide it like the
    panes of its own groups.
    """
    chunks = clyt_chunks(b)
    tpl = next(c for t, c in chunks if t == b"pic1" and _pane_name(c) == template)
    tpl_mat = struct.unpack_from("<H", tpl, 0x5C)[0]

    mi = next(i for i, (t, _) in enumerate(chunks) if t == b"mat1")
    mat = chunks[mi][1]
    count = struct.unpack_from("<I", mat, 8)[0]
    offs = list(struct.unpack_from(f"<{count}I", mat, 12))
    body_start = offs[0]
    ends = offs[1:] + [len(mat)]
    mats = [mat[o:e] for o, e in zip(offs, ends)]
    assert tpl_mat < count and len(mats[tpl_mat]) == 0x50, "template material must be a one-texture 0x50-byte material"
    srt = struct.unpack_from("<5f", mats[tpl_mat], 0x38)
    assert srt[3:] == (1.0, 1.0), "template material must not scale its texture"
    new_mats, new_pics, new_groups = [], [], []
    for k, (name, x, y, w, h, uv) in enumerate(arrows):
        m = bytearray(mats[tpl_mat])
        m[0:20] = name.encode("ascii").ljust(20, b"\0")
        new_mats.append(bytes(m))
        p = bytearray(tpl)
        p[0xC:0x1C] = name.encode("ascii").ljust(16, b"\0")
        p[8] = 0                                    # hidden until the game shows its group
        struct.pack_into("<3f", p, 0x24, x, y, 0.0)
        struct.pack_into("<2f", p, 0x44, w, h)
        struct.pack_into("<H", p, 0x5C, count + k)
        if len(uv) == 4:
            u0, v0, u1, v1 = uv
            uv = (u0, v0, u1, v0, u0, v1, u1, v1)   # corners in TL, TR, BL, BR order
        struct.pack_into("<8f", p, 0x60, *uv)
        new_pics.append(bytes(p))
        g = bytearray(8 + 16 + 4 + 16)
        g[0:4] = b"grp1"
        struct.pack_into("<I", g, 4, len(g))
        g[8:24] = name.encode("ascii").ljust(16, b"\0")
        struct.pack_into("<I", g, 24, 1)
        g[28:44] = name.encode("ascii").ljust(16, b"\0")
        new_groups.append(bytes(g))

    new_count = count + len(new_mats)
    grow = 4 * len(new_mats)
    all_mats = mats + new_mats
    new_offs, pos = [], body_start + grow
    for m in all_mats:
        new_offs.append(pos)
        pos += len(m)
    head = mat[:8] + struct.pack("<I", new_count) + struct.pack(f"<{new_count}I", *new_offs)
    new_mat = bytearray(head + b"".join(all_mats))
    struct.pack_into("<I", new_mat, 4, len(new_mat))
    chunks[mi] = (b"mat1", bytes(new_mat))

    first_grp = next(i for i, (t, _) in enumerate(chunks) if t == b"grp1")
    assert chunks[first_grp - 1][0] == b"pae1", "root pane must close right before the groups"
    chunks[first_grp - 1:first_grp - 1] = [(b"pic1", p) for p in new_pics]
    gre = next(i for i, (t, _) in enumerate(chunks) if t == b"gre1")
    chunks[gre:gre] = [(b"grp1", g) for g in new_groups]
    return clyt_join(b, chunks)
