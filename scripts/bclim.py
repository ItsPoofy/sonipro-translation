"""BCLIM (3DS NW4C texture) decode/encode. Pixel formats from the imag block."""
import struct
import numpy as np
from PIL import Image

FORMATS = {0: 'L8', 1: 'A8', 2: 'LA4', 3: 'LA8', 4: 'HILO8', 5: 'RGB565', 6: 'RGB8', 7: 'RGBA5551',
           8: 'RGBA4', 9: 'RGBA8', 10: 'ETC1', 11: 'ETC1A4', 12: 'L4', 13: 'A4'}
BPP = {'L8': 8, 'A8': 8, 'LA4': 8, 'LA8': 16, 'HILO8': 16, 'RGB565': 16, 'RGB8': 24, 'RGBA5551': 16,
       'RGBA4': 16, 'RGBA8': 32, 'L4': 4, 'A4': 4}


def pow2(n):
    p = 8
    while p < n:
        p *= 2
    return p


def header(b):
    base = len(b) - 0x28
    assert b[base:base + 4] == b'CLIM', 'not a BCLIM'
    assert b[base + 0x14:base + 0x18] == b'imag'
    w, h, fmt = struct.unpack_from('<HHB', b, base + 0x1C)
    swz = b[base + 0x1D + 2 + 1] if False else b[base + 0x21]
    return w, h, FORMATS[fmt & 0xF], base, fmt


def morton_xy(n=64):
    """Offsets (x, y) of the 64 pixels in an 8x8 Z-order tile."""
    xs = np.zeros(n, dtype=np.int64)
    ys = np.zeros(n, dtype=np.int64)
    for i in range(n):
        x = (i & 1) | ((i >> 1) & 2) | ((i >> 2) & 4)
        y = ((i >> 1) & 1) | ((i >> 2) & 2) | ((i >> 3) & 4)
        xs[i], ys[i] = x, y
    return xs, ys


MX, MY = morton_xy()


def untile(data, pw, ph, bpp):
    """Return (ph, pw) array of pixel indices into a linear pixel stream laid out in 8x8 Z tiles."""
    tiles_x = pw // 8
    tiles_y = ph // 8
    idx = np.zeros((ph, pw), dtype=np.int64)
    t = 0
    for ty in range(tiles_y):
        for tx in range(tiles_x):
            idx[ty * 8 + MY, tx * 8 + MX] = t * 64 + np.arange(64)
            t += 1
    return idx


def decode(b):
    """Return (PIL RGBA image of the real w x h, format name, w, h)."""
    w, h, fmt, base, rawfmt = header(b)
    pw, ph = pow2(w), pow2(h)
    data = b[:base]
    if fmt in ('ETC1', 'ETC1A4'):
        img = decode_etc(data, pw, ph, fmt)
    else:
        idx = untile(data, pw, ph, BPP[fmt])
        npx = pw * ph
        if fmt == 'RGBA8':
            a = np.frombuffer(data[:npx * 4], dtype=np.uint8).reshape(npx, 4)
            px = a[idx.ravel()]
            rgba = np.stack([px[:, 3], px[:, 2], px[:, 1], px[:, 0]], axis=1)
        elif fmt == 'RGB8':
            a = np.frombuffer(data[:npx * 3], dtype=np.uint8).reshape(npx, 3)
            px = a[idx.ravel()]
            rgba = np.stack([px[:, 2], px[:, 1], px[:, 0], np.full(npx, 255, np.uint8)], axis=1)
        elif fmt in ('RGB565', 'RGBA5551', 'RGBA4'):
            v = np.frombuffer(data[:npx * 2], dtype='<u2')[idx.ravel()].astype(np.int64)
            if fmt == 'RGB565':
                r, g, bl, al = (v >> 11) & 31, (v >> 5) & 63, v & 31, np.full(npx, 255)
                r, g, bl = r * 255 // 31, g * 255 // 63, bl * 255 // 31
            elif fmt == 'RGBA5551':
                r, g, bl, al = (v >> 11) & 31, (v >> 6) & 31, (v >> 1) & 31, (v & 1) * 255
                r, g, bl = r * 255 // 31, g * 255 // 31, bl * 255 // 31
            else:
                r, g, bl, al = (v >> 12) & 15, (v >> 8) & 15, (v >> 4) & 15, v & 15
                r, g, bl, al = r * 17, g * 17, bl * 17, al * 17
            rgba = np.stack([r, g, bl, al], axis=1).astype(np.uint8)
        elif fmt == 'LA8':
            a = np.frombuffer(data[:npx * 2], dtype=np.uint8).reshape(npx, 2)[idx.ravel()]
            rgba = np.stack([a[:, 1], a[:, 1], a[:, 1], a[:, 0]], axis=1)
        elif fmt == 'HILO8':
            a = np.frombuffer(data[:npx * 2], dtype=np.uint8).reshape(npx, 2)[idx.ravel()]
            rgba = np.stack([a[:, 1], a[:, 0], np.zeros(npx, np.uint8), np.full(npx, 255, np.uint8)], axis=1)
        elif fmt == 'L8':
            a = np.frombuffer(data[:npx], dtype=np.uint8)[idx.ravel()]
            rgba = np.stack([a, a, a, np.full(npx, 255, np.uint8)], axis=1)
        elif fmt == 'A8':
            a = np.frombuffer(data[:npx], dtype=np.uint8)[idx.ravel()]
            z = np.zeros(npx, np.uint8)
            rgba = np.stack([z + 255, z + 255, z + 255, a], axis=1)
        elif fmt == 'LA4':
            a = np.frombuffer(data[:npx], dtype=np.uint8)[idx.ravel()]
            l, al = (a >> 4) * 17, (a & 15) * 17
            rgba = np.stack([l, l, l, al], axis=1).astype(np.uint8)
        elif fmt in ('L4', 'A4'):
            raw = np.frombuffer(data[:npx // 2], dtype=np.uint8)
            nib = np.empty(npx, np.uint8)
            nib[0::2] = raw & 15
            nib[1::2] = raw >> 4
            v = nib[idx.ravel()].astype(np.int64) * 17
            z = np.full(npx, 255, np.int64)
            rgba = np.stack([v, v, v, z], axis=1) if fmt == 'L4' else np.stack([z, z, z, v], axis=1)
            rgba = rgba.astype(np.uint8)
        else:
            raise ValueError(fmt)
        img = Image.fromarray(rgba.reshape(ph, pw, 4), 'RGBA')
    return img.crop((0, 0, w, h)), fmt, w, h


def decode_etc(data, pw, ph, fmt):
    import texture2ddecoder
    nblocks = (pw // 4) * (ph // 4)
    blk = 16 if fmt == 'ETC1A4' else 8
    out = np.zeros((ph, pw, 4), dtype=np.uint8)
    # blocks are grouped in 8x8 tiles of 2x2 ETC blocks, Z-ordered inside the tile
    tiles_x = pw // 8
    pos = 0
    for ty in range(ph // 8):
        for tx in range(tiles_x):
            for sub in range(4):
                bx, by = sub & 1, sub >> 1
                chunk = data[pos:pos + blk]
                pos += blk
                if fmt == 'ETC1A4':
                    alpha = chunk[:8]
                    color = chunk[8:]
                else:
                    alpha = None
                    color = chunk
                # 3DS ETC1 stores the block big-endian-swapped compared with the reference decoder
                color = color[::-1]
                px = texture2ddecoder.decode_etc1(color, 4, 4)
                arr = np.frombuffer(px, dtype=np.uint8).reshape(4, 4, 4)[:, :, [2, 1, 0, 3]].copy()
                if alpha is not None:
                    av = int.from_bytes(alpha, 'little')
                    for i in range(16):
                        x, y = i >> 2, i & 3
                        arr[y, x, 3] = ((av >> (i * 4)) & 15) * 17
                x0, y0 = tx * 8 + bx * 4, ty * 8 + by * 4
                out[y0:y0 + 4, x0:x0 + 4] = arr
    return Image.fromarray(out, 'RGBA')


def encode(orig, img):
    """Re-encode img (RGBA, same size as the original) into the original file's format; returns bytes."""
    w, h, fmt, base, rawfmt = header(orig)
    assert img.size == (w, h), (img.size, (w, h))
    pw, ph = pow2(w), pow2(h)
    full = Image.new('RGBA', (pw, ph), (0, 0, 0, 0))
    full.paste(img, (0, 0))
    a = np.asarray(full, dtype=np.uint8)
    if fmt in ('ETC1', 'ETC1A4'):
        body = encode_etc(a, pw, ph, fmt)
    elif fmt == 'RGBA8':
        idx = untile(None, pw, ph, 32).ravel()
        flat = a.reshape(-1, 4)
        stream = np.zeros((pw * ph, 4), np.uint8)
        stream[idx] = np.stack([flat[:, 3], flat[:, 2], flat[:, 1], flat[:, 0]], axis=1)
        body = stream.tobytes()
    else:
        raise NotImplementedError(fmt)
    assert len(body) == base, (len(body), base)
    return body + orig[base:]


def encode_etc(a, pw, ph, fmt):
    import etcpak
    rgb = a.copy()
    if fmt == 'ETC1A4':
        # transparent texels take the colour of nearby opaque ones so edges do not darken
        rgb = bleed(rgb)
    raw = etcpak.compress_etc1_rgb(rgb.tobytes(), pw, ph)
    nbx = pw // 4
    out = bytearray()
    for ty in range(ph // 8):
        for tx in range(pw // 8):
            for sub in range(4):
                bx, by = sub & 1, sub >> 1
                gx, gy = tx * 2 + bx, ty * 2 + by
                color = raw[(gy * nbx + gx) * 8:(gy * nbx + gx) * 8 + 8][::-1]
                if fmt == 'ETC1A4':
                    blk = a[gy * 4:gy * 4 + 4, gx * 4:gx * 4 + 4, 3]
                    av = 0
                    for i in range(16):
                        x, y = i >> 2, i & 3
                        av |= (int(blk[y, x]) * 15 + 127) // 255 << (i * 4)
                    out += av.to_bytes(8, 'little')
                out += color
    return bytes(out)


def bleed(a):
    """Fill RGB of fully transparent texels from the nearest opaque texel (cheap dilation)."""
    rgb = a[:, :, :3].astype(np.float32)
    al = a[:, :, 3] > 0
    if al.all() or not al.any():
        return a
    out = a.copy()
    known = al.copy()
    cur = rgb.copy()
    for _ in range(8):
        pad = np.pad(known, 1)
        padc = np.pad(cur, ((1, 1), (1, 1), (0, 0)))
        s = np.zeros_like(cur)
        n = np.zeros(known.shape, np.float32)
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if dx == 0 and dy == 0:
                    continue
                k = pad[1 + dy:1 + dy + known.shape[0], 1 + dx:1 + dx + known.shape[1]]
                c = padc[1 + dy:1 + dy + known.shape[0], 1 + dx:1 + dx + known.shape[1]]
                s += c * k[:, :, None]
                n += k
        fill = (~known) & (n > 0)
        cur[fill] = s[fill] / n[fill][:, None]
        known = known | fill
    out[:, :, :3] = np.where(al[:, :, None], rgb, cur).astype(np.uint8)
    return out
