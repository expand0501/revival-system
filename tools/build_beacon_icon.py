"""Draws the stash beacon's inventory icon (Revival System 1.1.0).

Run from the mod folder:  python -I tools/build_beacon_icon.py [--dds <variant>]
Without arguments: writes three drafts as PNG into tools/icon_drafts/ (100x100 = one 1x1 cell of GAMMA's HD icons,
plus a 300x120 sheet with all three on the dark inventory grey) for Expand to choose from. Nothing goes into the game.
With --dds <variant> (Expand chose a2, 2026-12-02): also writes the textures (32-bit BGRA, uncompressed, no mipmaps):
src/gamedata/textures/ui/revival_system_beacon_icon.dds (default GAMMA, 50 px cell) and
"src/02 HD Icons Framework/gamedata/textures/ui/revival_system_beacon_icon_hd.dds" (FOMOD option, 100 px).
Drawn at 4x and scaled down (smooth edges). Needs Pillow.
"""
import math
import struct
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

S = 4                 # supersampling
CELL = 100            # final size of one cell
HERE = Path(__file__).resolve().parent
OUT = HERE / "icon_drafts"
DDS = HERE.parent / "src" / "gamedata" / "textures" / "ui" / "revival_system_beacon_icon.dds"
DDS_HD = HERE.parent / "src" / "02 HD Icons Framework" / "gamedata" / "textures" / "ui" / "revival_system_beacon_icon_hd.dds"


def px(v):
    return int(round(v * S))


def box(d, x0, y0, x1, y1, r, fill, outline=None, w=1.0):
    d.rounded_rectangle([px(x0), px(y0), px(x1), px(y1)], radius=px(r), fill=fill,
                        outline=outline, width=px(w) if outline else 0)


def shade(img, x0, y0, x1, y1, top, bottom):
    """vertical gradient overlay inside a rectangle (alpha kept from img)"""
    g = Image.new("RGBA", img.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(g)
    h = px(y1) - px(y0)
    for i in range(h):
        t = i / max(1, h - 1)
        c = tuple(int(top[k] + (bottom[k] - top[k]) * t) for k in range(4))
        gd.line([(px(x0), px(y0) + i), (px(x1), px(y0) + i)], fill=c)
    mask = img.split()[3]
    g.putalpha(Image.composite(g.split()[3], Image.new("L", img.size, 0), mask))
    return Image.alpha_composite(img, g)


def arcs(d, cx, cy, color, n=3, start=6, step=5, w=1.6, a0=-60, a1=60):
    for i in range(n):
        r = start + i * step
        d.arc([px(cx - r), px(cy - r), px(cx + r), px(cy + r)], a0 - 90, a1 - 90, fill=color, width=px(w))


def finish(img):
    shadow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    a = img.split()[3].point(lambda v: int(v * 0.55))
    shadow.putalpha(a)
    shadow = shadow.filter(ImageFilter.GaussianBlur(px(1.6)))
    base = Image.new("RGBA", img.size, (0, 0, 0, 0))
    base.paste(shadow, (px(1.5), px(2.0)), shadow)
    img = Image.alpha_composite(base, img)
    return img.resize((CELL, CELL), Image.LANCZOS)


def variant_a():
    """walkie-like transmitter, olive body, stub antenna, red LED, signal arcs"""
    img = Image.new("RGBA", (CELL * S, CELL * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    box(d, 58, 10, 63, 40, 2, (40, 40, 38, 255))                     # antenna
    box(d, 57, 8, 64, 13, 2, (70, 70, 66, 255))
    box(d, 30, 34, 70, 90, 6, (86, 92, 66, 255), (28, 30, 24, 255), 1.5)  # body
    img = shade(img, 30, 34, 70, 90, (255, 255, 255, 40), (0, 0, 0, 70))
    d = ImageDraw.Draw(img)
    box(d, 36, 42, 64, 58, 2, (34, 38, 30, 255))                     # speaker grill
    for y in range(45, 57, 3):
        d.line([(px(39), px(y)), (px(61), px(y))], fill=(64, 70, 54, 255), width=px(1))
    box(d, 36, 64, 64, 72, 1.5, (150, 120, 40, 255))                 # hazard label
    for x in range(36, 64, 5):
        d.polygon([(px(x), px(72)), (px(x + 2.5), px(64)), (px(x + 5), px(64)), (px(x + 2.5), px(72))], fill=(30, 28, 20, 255))
    d.ellipse([px(38), px(78), px(44), px(84)], fill=(220, 40, 30, 255), outline=(60, 10, 8, 255), width=px(0.8))
    d.ellipse([px(39.3), px(79), px(41.3), px(81)], fill=(255, 190, 180, 255))
    box(d, 50, 78, 64, 84, 1, (40, 42, 36, 255))
    arcs(d, 60.5, 14, (230, 200, 90, 230), n=3, start=7, step=6, w=1.8, a0=20, a1=80)
    return finish(img)


def variant_b():
    """compact case with a whip antenna, small green screen, orange stripe"""
    img = Image.new("RGBA", (CELL * S, CELL * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.line([(px(66), px(46)), (px(80), px(8))], fill=(30, 30, 30, 255), width=px(2.2))   # whip antenna
    d.ellipse([px(78), px(5), px(83), px(10)], fill=(60, 60, 60, 255))
    box(d, 18, 44, 82, 86, 7, (58, 62, 64, 255), (20, 22, 24, 255), 1.5)  # case
    img = shade(img, 18, 44, 82, 86, (255, 255, 255, 45), (0, 0, 0, 80))
    d = ImageDraw.Draw(img)
    box(d, 18, 74, 82, 79, 0, (205, 110, 30, 255))                  # stripe
    box(d, 25, 51, 55, 67, 2, (20, 34, 22, 255), (12, 16, 12, 255), 1)    # screen
    for i, h in enumerate((4, 7, 10)):                              # signal bars
        box(d, 30 + i * 6, 64 - h, 34 + i * 6, 64, 0.5, (90, 220, 110, 255))
    d.ellipse([px(62), px(52), px(70), px(60)], fill=(40, 40, 40, 255), outline=(15, 15, 15, 255), width=px(0.8))  # knob
    d.ellipse([px(71), px(53), px(76), px(58)], fill=(70, 230, 90, 255))     # LED
    for x in (24, 74):                                              # screws
        d.ellipse([px(x), px(81), px(x + 3), px(84)], fill=(30, 30, 30, 255))
    arcs(d, 80.5, 7.5, (120, 230, 140, 220), n=2, start=6, step=6, w=1.8, a0=-20, a1=70)
    return finish(img)


def variant_c():
    """round puck beacon with a hazard band and a stub antenna, emitting rings"""
    img = Image.new("RGBA", (CELL * S, CELL * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    box(d, 47, 18, 53, 44, 2, (35, 35, 35, 255))                    # antenna
    d.ellipse([px(45), px(14), px(55), px(24)], fill=(225, 50, 35, 255), outline=(70, 15, 10, 255), width=px(0.8))
    d.ellipse([px(47.5), px(16), px(50.5), px(19)], fill=(255, 200, 190, 255))
    d.ellipse([px(18), px(52), px(82), px(90)], fill=(36, 36, 34, 255))          # base shadow side
    box(d, 18, 50, 82, 72, 0, (36, 36, 34, 255))
    d.ellipse([px(18), px(38), px(82), px(66)], fill=(96, 98, 88, 255), outline=(30, 30, 28, 255), width=px(1.2))  # top
    for x in range(18, 82, 7):                                      # hazard band
        d.polygon([(px(x), px(80)), (px(x + 3.5), px(66)), (px(x + 7), px(66)), (px(x + 3.5), px(80))], fill=(210, 170, 40, 255))
    d.ellipse([px(38), px(46), px(62), px(58)], fill=(60, 62, 56, 255), outline=(28, 28, 26, 255), width=px(0.8))
    arcs(d, 50, 19, (240, 120, 90, 220), n=3, start=9, step=6, w=1.8, a0=-70, a1=70)
    return finish(img)


def variant_a2():
    """A, lit like a photo: height map per part, normals, diffuse + specular light from the top left, ambient
    occlusion in creases, plastic grain, scuffs, a worn label. Needs numpy."""
    import numpy as np

    n = CELL * S
    rng = np.random.default_rng(7)
    H = np.zeros((n, n))                    # height
    A = np.zeros((n, n, 3))                 # albedo 0..1
    SP = np.zeros((n, n))                   # specular strength
    SH = np.full((n, n), 20.0)              # shininess
    M = np.zeros((n, n))                    # coverage (alpha)
    E = np.zeros((n, n, 3))                 # emission

    def mask(draw_fn):
        im = Image.new("L", (n, n), 0)
        draw_fn(ImageDraw.Draw(im))
        return np.asarray(im, dtype=float) / 255.0

    def blur(a, r):
        im = Image.fromarray(np.clip(a * 255, 0, 255).astype(np.uint8))
        return np.asarray(im.filter(ImageFilter.GaussianBlur(px(r))), dtype=float) / 255.0

    def grain(r, amp):
        g = rng.normal(0, 1, (n, n))
        im = Image.fromarray(np.clip(g * 40 + 128, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))
        return (np.asarray(im, dtype=float) - 128) / 40 * amp

    def part(m, base, bevel, bev_r, color, spec, shin, noise=0.0, noise_r=1.0):
        """put a part on top: height = base + bevel x (smoothed coverage)"""
        h = base + bevel * blur(m, bev_r) * m
        col = np.array(color, dtype=float) / 255.0
        alb = np.ones((n, n, 3)) * col
        if noise:
            alb = alb * (1 + grain(noise_r, noise))[..., None]
        sel = m > 0.5
        H[sel] = h[sel]
        A[sel] = alb[sel]
        SP[sel] = spec
        SH[sel] = shin
        np.maximum(M, m, out=M)
        return sel

    # rubber antenna with rings, metal collar
    ant = mask(lambda d: d.rounded_rectangle([px(57), px(7), px(64), px(40)], radius=px(3.2), fill=255))
    x = (np.arange(n) / S - 60.5) / 3.5
    cyl = np.sqrt(np.clip(1 - x * x, 0, 1))[None, :] * 3.0
    sel = part(ant, 0, 0, 1, (32, 32, 30), 0.25, 12, 0.10, 0.8)
    rings = (np.sin(np.arange(n)[:, None] / S * 2.2) > 0.6) & (np.arange(n)[:, None] / S < 30)
    H[sel] += cyl.repeat(n, 0)[sel] + np.where(rings, 0.35, 0.0).repeat(n, 1)[sel]
    col = mask(lambda d: d.rectangle([px(56), px(34), px(65), px(40)], fill=255))
    sel = part(col, 4.2, 0.6, 0.6, (120, 118, 110), 0.9, 45, 0.05)
    H[sel] += cyl.repeat(n, 0)[sel] * 0.6
    # channel knob, top left
    knob = mask(lambda d: d.rounded_rectangle([px(36), px(28), px(44), px(36)], radius=px(1.5), fill=255))
    sel = part(knob, 3.5, 1.0, 0.8, (40, 40, 38), 0.4, 18, 0.08)
    xk = (np.arange(n) / S - 40) / 4.0
    H[sel] += (np.sqrt(np.clip(1 - xk * xk, 0, 1))[None, :] * 1.5).repeat(n, 0)[sel]
    H[sel] += np.where(np.sin(np.arange(n)[None, :] / S * 9) > 0, 0.25, 0).repeat(n, 0)[sel]   # knurling
    # body: olive plastic with a soft pillow shape
    body = mask(lambda d: d.rounded_rectangle([px(30), px(34), px(70), px(91)], radius=px(6), fill=255))
    sel = part(body, 0, 6.0, 2.2, (92, 98, 70), 0.45, 26, 0.08, 1.2)
    yy, xx = np.mgrid[0:n, 0:n] / S
    H[sel] += (1 - ((xx - 50) / 22) ** 2 - ((yy - 62) / 32) ** 2)[sel] * 1.2
    # side grip ribs
    for gx in (31.2, 68.8):
        rib = mask(lambda d, gx=gx: d.rectangle([px(gx - 0.9), px(44), px(gx + 0.9), px(80)], fill=255))
        s2 = rib > 0.5
        H[s2] += np.where(np.sin(yy[s2] * 3.0) > 0, 0.5, -0.2)
    # recessed speaker grill with slots
    grill = mask(lambda d: d.rounded_rectangle([px(36), px(42), px(64), px(58)], radius=px(2), fill=255))
    s2 = grill > 0.5
    H[s2] -= 1.6 * blur(grill, 0.7)[s2]
    A[s2] *= 0.55
    for y in range(45, 57, 3):
        slot = mask(lambda d, y=y: d.rounded_rectangle([px(38.5), px(y - 0.6), px(61.5), px(y + 0.6)], radius=px(0.6), fill=255))
        s3 = slot > 0.5
        H[s3] -= 1.2
        A[s3] = 0.04
        SP[s3] = 0
    # worn hazard label (sticker, eroded edges)
    lab = mask(lambda d: d.rectangle([px(36), px(63), px(64), px(72)], fill=255))
    wear = blur((rng.random((n, n)) > 0.5).astype(float), 1.2)
    edge = lab - blur(lab, 0.9) * lab
    labm = (lab > 0.5) & ~((wear > 0.62) & (edge > 0.02))
    stripes = mask(lambda d: [d.polygon([(px(x0), px(72)), (px(x0 + 2.5), px(63)), (px(x0 + 5), px(63)), (px(x0 + 2.5), px(72))], fill=255)
                              for x0 in range(36, 64, 5)])
    H[labm] += 0.25
    A[labm] = np.where((stripes[labm] > 0.5)[:, None], [0.11, 0.10, 0.08], [0.72, 0.56, 0.16]) * (1 + grain(0.8, 0.08)[labm])[:, None]
    SP[labm] = 0.15
    scuff = (wear > 0.7) & labm & (rng.random((n, n)) > 0.6)
    A[scuff] = A[scuff] * 0.6 + 0.25
    # LED dome with glow, rubber button
    led = mask(lambda d: d.ellipse([px(38), px(78), px(44), px(84)], fill=255))
    sel = part(led, 6.2, 0, 1, (210, 30, 20), 1.0, 80)
    r = np.sqrt((xx - 41) ** 2 + (yy - 81) ** 2) / 3.0
    H[sel] += np.sqrt(np.clip(1 - r * r, 0, 1))[sel] * 1.6
    glow = np.clip(1 - r / 3.0, 0, 1) ** 2
    E += glow[..., None] * np.array([0.9, 0.12, 0.05]) * 0.55
    btn = mask(lambda d: d.rounded_rectangle([px(50), px(78), px(64), px(84)], radius=px(1.5), fill=255))
    part(btn, 6.0, 0.9, 0.8, (40, 42, 38), 0.2, 10, 0.1)
    # screws
    for sx, sy in ((33.5, 87.5), (66.5, 87.5)):
        sc = mask(lambda d, sx=sx, sy=sy: d.ellipse([px(sx - 1.3), px(sy - 1.3), px(sx + 1.3), px(sy + 1.3)], fill=255))
        s2 = part(sc, 6.6, 0.4, 0.3, (130, 128, 120), 0.9, 50)
        slot = (np.abs((xx - sx) - (yy - sy)) < 0.25) & s2
        H[slot] -= 0.5
        A[slot] *= 0.3
    # scratches on the body
    scr = Image.new("L", (n, n), 0)
    sd = ImageDraw.Draw(scr)
    for _ in range(14):
        x0, y0 = rng.uniform(32, 68), rng.uniform(36, 89)
        a, ln = rng.uniform(0, math.pi), rng.uniform(2, 7)
        sd.line([(px(x0), px(y0)), (px(x0 + math.cos(a) * ln), px(y0 + math.sin(a) * ln))], fill=int(rng.uniform(60, 140)), width=1)
    scr = np.asarray(scr, dtype=float) / 255.0 * (body > 0.5) * ~labm * (grill < 0.5)
    A = A * (1 - scr[..., None] * 0.5) + scr[..., None] * 0.55

    # light
    gy, gx = np.gradient(H * 1.3)
    nx, ny, nz = -gx, -gy, np.ones_like(H)
    ln_ = np.sqrt(nx * nx + ny * ny + nz * nz)
    nx, ny, nz = nx / ln_, ny / ln_, nz / ln_
    L = np.array([-0.55, -0.65, 0.75])
    L = L / np.linalg.norm(L)
    diff = np.clip(nx * L[0] + ny * L[1] + nz * L[2], 0, 1)
    Hh = L + np.array([0, 0, 1.0])
    Hh = Hh / np.linalg.norm(Hh)
    spec = np.clip(nx * Hh[0] + ny * Hh[1] + nz * Hh[2], 0, 1) ** SH * SP
    ao = np.clip(1 - np.clip(blur(H / 10, 2.5) * 10 - H, 0, 3) * 0.18, 0.45, 1)
    rim = np.clip(1 - nz, 0, 1) ** 2 * 0.25                  # soft back light on the edges
    fall = np.clip(1.15 - (yy - 8) / 90 * 0.45 - (xx - 30) / 60 * 0.15, 0.6, 1.15)   # light falls off to the bottom right
    rgb = A * (0.16 + 1.0 * diff)[..., None] * (ao * fall)[..., None] + spec[..., None] * 1.3 + rim[..., None] * A + E
    rgb = np.clip(rgb, 0, 1)
    alpha = np.clip(M + glow * 0.0, 0, 1)
    img = Image.fromarray(np.dstack([rgb * 255, alpha[..., None] * 255]).astype(np.uint8), "RGBA")
    return finish(img)


VARIANTS = {"a": variant_a, "b": variant_b, "c": variant_c, "a2": variant_a2}


def write_dds(img, path):
    img = img.convert("RGBA")
    w, h = img.size
    flags = 0x1 | 0x2 | 0x4 | 0x8 | 0x1000            # caps, height, width, pitch, pixelformat
    header = struct.pack("<4sIIIIIII", b"DDS ", 124, flags, h, w, w * 4, 0, 0) + b"\0" * 44
    pf = struct.pack("<II4sIIIII", 32, 0x41, b"\0\0\0\0", 32, 0x00FF0000, 0x0000FF00, 0x000000FF, 0xFF000000)
    caps = struct.pack("<IIIII", 0x1000, 0, 0, 0, 0)
    r, g, b, a = img.split()
    data = Image.merge("RGBA", (b, g, r, a)).tobytes()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(header + pf + caps + struct.pack("<I", 0) + data)


def write_textures(icon):
    """default GAMMA: one 50 px cell (inv_grid 1x1) on a 64x64 texture; HD Icons Framework option: 100 px
    (inv_grid 2x2, inv_grid_scale 2 = shown in one slot) on a 128x128 texture. The engine and GAMMA's icon scripts
    take inv_grid_* x 50 as texture pixels (UIStaticItem: uv / real texture size)."""
    small = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    small.alpha_composite(icon.resize((50, 50), Image.LANCZOS), (0, 0))
    write_dds(small, DDS)
    hd = Image.new("RGBA", (128, 128), (0, 0, 0, 0))
    hd.alpha_composite(icon.resize((100, 100), Image.LANCZOS), (0, 0))
    write_dds(hd, DDS_HD)
    small.save(OUT / "texture_default_64.png")
    hd.save(OUT / "texture_hd_128.png")
    print("dds:", DDS)
    print("dds:", DDS_HD)


def main():
    OUT.mkdir(exist_ok=True)
    sheet = Image.new("RGBA", (CELL * len(VARIANTS) + 10 * (len(VARIANTS) + 1), CELL + 20), (38, 38, 36, 255))
    for i, (k, f) in enumerate(VARIANTS.items()):
        icon = f()
        icon.save(OUT / f"beacon_{k}.png")
        sheet.alpha_composite(icon, (10 + i * (CELL + 10), 10))
    sheet.save(OUT / "beacon_sheet.png")
    print("drafts:", OUT)
    if len(sys.argv) == 3 and sys.argv[1] == "--dds" and sys.argv[2] in VARIANTS:
        write_textures(VARIANTS[sys.argv[2]]())


if __name__ == "__main__":
    main()
