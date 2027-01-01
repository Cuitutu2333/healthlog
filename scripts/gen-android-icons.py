import math
import os
import struct
import zlib

RES_DIR = os.path.join(os.getcwd(), "android", "app", "src", "main", "res")


def write_png_rgba(path, width, height, rgba_bytes):
    os.makedirs(os.path.dirname(path), exist_ok=True)

    def chunk(tag, data):
        return (
            struct.pack(">I", len(data))
            + tag
            + data
            + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        )

    raw = bytearray()
    stride = width * 4
    for y in range(height):
        raw.append(0)
        raw.extend(rgba_bytes[y * stride : (y + 1) * stride])
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    png = (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", ihdr)
        + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
        + chunk(b"IEND", b"")
    )
    with open(path, "wb") as f:
        f.write(png)


def dot2(x, y):
    return x * x + y * y


def sd_heart(px, py):
    px = abs(px)
    if py + px > 1.0:
        return math.sqrt(dot2(px - 0.25, py - 0.75)) - math.sqrt(2.0) / 4.0
    a = dot2(px, py - 1.0)
    m = 0.5 * max(px + py, 0.0)
    b = dot2(px - m, py - m)
    return math.sqrt(min(a, b)) * (1.0 if (px - py) >= 0.0 else -1.0)


def render_heart_icon(size, scale, bg_rgba, round_mask=False):
    fg = (255, 255, 255)
    buf = bytearray(size * size * 4)
    aa = 1.6 / (size * scale)
    idx = 0
    for y in range(size):
        ny = (0.5 - (y + 0.5) / size) * 2.0
        hy = ny / scale + 0.56
        for x in range(size):
            nx = ((x + 0.5) / size - 0.5) * 2.0
            hx = nx / scale
            d = sd_heart(hx, hy)
            t = max(0.0, min(1.0, (aa - d) / (2.0 * aa)))
            t = t * t * (3.0 - 2.0 * t)

            if round_mask:
                rad = math.sqrt(nx * nx + ny * ny)
                m_aa = 2.0 / size
                mt = max(0.0, min(1.0, (0.96 + m_aa - rad) / (2.0 * m_aa)))
                mt = mt * mt * (3.0 - 2.0 * mt)
            else:
                mt = 1.0

            if bg_rgba[3] == 0:
                # Transparent foreground layer for Adaptive Icon
                buf[idx] = 255
                buf[idx + 1] = 255
                buf[idx + 2] = 255
                buf[idx + 3] = int(round(255 * t))
            else:
                r = int(round(bg_rgba[0] * (1.0 - t) + fg[0] * t))
                g = int(round(bg_rgba[1] * (1.0 - t) + fg[1] * t))
                b = int(round(bg_rgba[2] * (1.0 - t) + fg[2] * t))
                buf[idx] = r
                buf[idx + 1] = g
                buf[idx + 2] = b
                buf[idx + 3] = int(round(bg_rgba[3] * mt))
            idx += 4
    return buf


DENSITIES = {
    "mdpi": (48, 108),
    "hdpi": (72, 162),
    "xhdpi": (96, 216),
    "xxhdpi": (144, 324),
    "xxxhdpi": (192, 432),
}

BLUE = (0, 122, 255, 255)
TRANSPARENT = (0, 0, 0, 0)

for name, (legacy_px, fg_px) in DENSITIES.items():
    d = os.path.join(RES_DIR, f"mipmap-{name}")
    write_png_rgba(os.path.join(d, "ic_launcher.png"), legacy_px, legacy_px, render_heart_icon(legacy_px, 0.60, BLUE, False))
    write_png_rgba(os.path.join(d, "ic_launcher_round.png"), legacy_px, legacy_px, render_heart_icon(legacy_px, 0.56, BLUE, True))
    # Adaptive icon safe zone is central 66/108 -> use ~0.40 scale so heart stays cleanly inside any launcher mask
    write_png_rgba(os.path.join(d, "ic_launcher_foreground.png"), fg_px, fg_px, render_heart_icon(fg_px, 0.40, TRANSPARENT, False))

print("Generated crisp Apple-blue adaptive Android launcher icons.")
