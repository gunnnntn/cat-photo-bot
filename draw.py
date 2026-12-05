#!/usr/bin/env python3
"""Render the contest entry: a close-up cream tabby kitten doing a paw
reach with a tiny blep, flat illustration style, 1024x1024 PNG.

Drawn at 2x and downscaled for smooth edges. Pure PIL, no network.
Output: entry.png next to this script (or argv[1] if given).
"""

import math
import os
import sys

from PIL import Image, ImageDraw, ImageFilter

S = 2  # supersample factor
W = 1024 * S
H = 1024 * S

# palette: warm cream background, cream-orange tabby
BG_EDGE = (246, 226, 190)
BG_CENTER = (255, 244, 214)
FUR = (248, 196, 116)
FUR_DARK = (238, 166, 84)
FUR_LIGHT = (255, 231, 183)
CREAM = (255, 246, 226)
PINK = (250, 156, 168)
PINK_DARK = (238, 120, 140)
BLUSH = (252, 178, 168)
EYE_GREEN = (96, 186, 158)
EYE_DARK = (38, 52, 48)
LINE = (120, 78, 44)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def make_background():
    img = Image.new("RGB", (W, H), BG_EDGE)
    px = img.load()
    cx, cy = W * 0.5, H * 0.44
    maxd = math.hypot(W * 0.62, H * 0.62)
    step = 4
    for y in range(0, H, step):
        for x in range(0, W, step):
            d = math.hypot(x - cx, y - cy) / maxd
            t = max(0.0, 1.0 - d)
            c = lerp(BG_EDGE, BG_CENTER, t * t)
            for dy in range(step):
                for dx in range(step):
                    if x + dx < W and y + dy < H:
                        px[x + dx, y + dy] = c
    return img


def rounded_poly(draw, pts, radius, fill):
    """Polygon with softened corners via a thick curved-join outline."""
    draw.polygon(pts, fill=fill)
    draw.line(pts + [pts[0]], fill=fill, width=radius, joint="curve")
    r = radius // 2
    for (x, y) in pts:
        draw.ellipse([x - r, y - r, x + r, y + r], fill=fill)


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "entry.png")

    img = make_background()
    d = ImageDraw.Draw(img, "RGBA")

    cx = W // 2

    # ---- ears (behind head) ----
    ear_y = int(H * 0.30)
    for side in (-1, 1):
        ex = cx + side * int(W * 0.27)
        tip = (ex + side * int(W * 0.05), int(H * 0.055))
        inner_a = (ex - side * int(W * 0.13), ear_y)
        inner_b = (ex + side * int(W * 0.15), ear_y + int(H * 0.02))
        rounded_poly(d, [tip, inner_a, inner_b], int(26 * S), FUR)
        # inner ear pink, smaller triangle
        itip = (ex + side * int(W * 0.045), int(H * 0.11))
        ia = (ex - side * int(W * 0.07), ear_y - int(H * 0.01))
        ib = (ex + side * int(W * 0.09), ear_y)
        rounded_poly(d, [itip, ia, ib], int(18 * S), PINK)

    # ---- head: big rounded shape filling the frame ----
    head_box = [int(W * 0.10), int(H * 0.16), int(W * 0.90), int(H * 0.86)]
    d.ellipse(head_box, fill=FUR)

    # cheek fluff: small scallops along lower sides
    for side in (-1, 1):
        for i in range(3):
            fx = cx + side * int(W * (0.335 - i * 0.02))
            fy = int(H * (0.62 + i * 0.07))
            r = int(W * 0.055)
            d.ellipse([fx - r, fy - r, fx + r, fy + r], fill=FUR)

    # ---- forehead tabby stripes (soft, low alpha) ----
    stripe = FUR_DARK + (110,)
    for i, dx in enumerate((-0.09, -0.03, 0.03, 0.09)):
        sx = cx + int(W * dx)
        top = int(H * (0.20 + abs(dx) * 0.35))
        bot = int(H * (0.31 + abs(dx) * 0.2))
        wdt = int(W * 0.016)
        d.rounded_rectangle([sx - wdt, top, sx + wdt, bot],
                            radius=wdt, fill=stripe)

    # ---- muzzle: light cream patch ----
    mz = [int(W * 0.33), int(H * 0.52), int(W * 0.67), int(H * 0.76)]
    d.ellipse(mz, fill=CREAM)
    # chin fluff
    d.ellipse([int(W * 0.42), int(H * 0.72), int(W * 0.58), int(H * 0.84)],
              fill=CREAM)

    # ---- blush: soft pink on both cheeks ----
    for side in (-1, 1):
        bx = cx + side * int(W * 0.265)
        by = int(H * 0.585)
        brx, bry = int(W * 0.075), int(H * 0.038)
        d.ellipse([bx - brx, by - bry, bx + brx, by + bry],
                  fill=BLUSH + (120,))

    # ---- eyes: big, green, glossy highlights ----
    eye_y = int(H * 0.46)
    for side in (-1, 1):
        ex = cx + side * int(W * 0.185)
        er = int(W * 0.085)
        # eye white rim (subtle)
        d.ellipse([ex - er, eye_y - er, ex + er, eye_y + er], fill=(255, 255, 255))
        # iris
        ir = int(er * 0.88)
        d.ellipse([ex - ir, eye_y - ir, ex + ir, eye_y + ir], fill=EYE_GREEN)
        # pupil
        pr = int(er * 0.52)
        d.ellipse([ex - pr, eye_y - pr, ex + pr, eye_y + pr], fill=EYE_DARK)
        # highlights: one big upper-left, one small lower-right
        hr = int(er * 0.30)
        hx, hy = ex - int(er * 0.32), eye_y - int(er * 0.38)
        d.ellipse([hx - hr, hy - hr, hx + hr, hy + hr], fill=(255, 255, 255))
        sr = int(er * 0.14)
        sx2, sy2 = ex + int(er * 0.34), eye_y + int(er * 0.30)
        d.ellipse([sx2 - sr, sy2 - sr, sx2 + sr, sy2 + sr],
                  fill=(255, 255, 255))
        # upper eyelid line
        d.arc([ex - er, eye_y - er - int(6 * S), ex + er, eye_y + er],
              start=200, end=340, fill=LINE + (200,), width=int(7 * S))

    # ---- nose: small pink rounded triangle ----
    nose_y = int(H * 0.615)
    nw = int(W * 0.045)
    rounded_poly(d, [(cx - nw, nose_y), (cx + nw, nose_y),
                     (cx, nose_y + int(H * 0.045))], int(10 * S), PINK_DARK)

    # ---- mouth: tiny "w" + blep tongue ----
    mouth_y = nose_y + int(H * 0.055)
    mw = int(W * 0.055)
    d.arc([cx - mw, mouth_y - int(H * 0.02), cx, mouth_y + int(H * 0.03)],
          start=20, end=160, fill=LINE + (220,), width=int(6 * S))
    d.arc([cx, mouth_y - int(H * 0.02), cx + mw, mouth_y + int(H * 0.03)],
          start=20, end=160, fill=LINE + (220,), width=int(6 * S))
    # blep: tongue tip poking out below the mouth, slightly right of center
    tx = cx + int(W * 0.012)
    ty = mouth_y + int(H * 0.018)
    tw, th = int(W * 0.052), int(H * 0.075)
    d.rounded_rectangle([tx - tw // 2, ty, tx + tw // 2, ty + th],
                        radius=tw // 2, fill=PINK)
    # tongue center crease
    d.line([(tx, ty + int(th * 0.25)), (tx, ty + int(th * 0.8))],
           fill=PINK_DARK + (160,), width=int(4 * S))

    # ---- whiskers ----
    wy = int(H * 0.60)
    for side in (-1, 1):
        for i, dy in enumerate((-0.018, 0.0, 0.018)):
            x0 = cx + side * int(W * 0.13)
            y0 = wy + int(H * dy)
            x1 = cx + side * int(W * 0.40)
            y1 = y0 + int(H * (dy * 2.2)) + (i - 1) * int(H * 0.012)
            d.line([(x0, y0), (x1, y1)], fill=(255, 255, 255, 200),
                   width=int(4 * S))

    # ---- chest hint at the bottom (behind the paw) ----
    d.ellipse([int(W * 0.22), int(H * 0.80), int(W * 0.78), int(H * 1.08)],
              fill=FUR_LIGHT)

    # ---- raised paw reaching toward the camera (bottom right, big) ----
    # soft drop shadow first
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    paw_cx, paw_cy = int(W * 0.74), int(H * 0.83)
    paw_rx, paw_ry = int(W * 0.20), int(H * 0.17)
    sd.ellipse([paw_cx - paw_rx, paw_cy - paw_ry + int(18 * S),
                paw_cx + paw_rx, paw_cy + paw_ry + int(18 * S)],
               fill=(140, 90, 40, 70))
    sh = sh.filter(ImageFilter.GaussianBlur(int(10 * S)))
    img.paste(Image.alpha_composite(img.convert("RGBA"), sh).convert("RGB"),
              (0, 0))
    d = ImageDraw.Draw(img, "RGBA")

    # forearm: soft shape from lower right edge into the paw, same tone
    d.ellipse([int(W * 0.78), int(H * 0.84), int(W * 1.06), int(H * 1.10)],
              fill=FUR_LIGHT)
    # paw pad body (foreshortened, facing viewer)
    d.ellipse([paw_cx - paw_rx, paw_cy - paw_ry,
               paw_cx + paw_rx, paw_cy + paw_ry], fill=FUR_LIGHT)
    # toe bumps along the top of the paw
    toes = [(-0.135, -0.135), (-0.045, -0.165), (0.05, -0.165), (0.135, -0.13)]
    for (dx, dy) in toes:
        tx2 = paw_cx + int(W * dx)
        ty2 = paw_cy + int(H * dy)
        tr = int(W * 0.052)
        d.ellipse([tx2 - tr, ty2 - tr, tx2 + tr, ty2 + tr], fill=FUR_LIGHT)
    # pink toe beans
    for (dx, dy) in toes:
        tx2 = paw_cx + int(W * dx)
        ty2 = paw_cy + int(H * dy) + int(H * 0.012)
        tr = int(W * 0.026)
        d.ellipse([tx2 - tr, ty2 - int(tr * 1.25),
                   tx2 + tr, ty2 + int(tr * 1.25)], fill=PINK)
    # main pad: soft heart-ish blob
    pad_cx, pad_cy = paw_cx, paw_cy + int(H * 0.045)
    prx, pry = int(W * 0.075), int(H * 0.055)
    d.ellipse([pad_cx - prx, pad_cy - pry, pad_cx + prx, pad_cy + pry],
              fill=PINK)
    d.ellipse([pad_cx - int(prx * 0.55), pad_cy - pry - int(H * 0.018),
               pad_cx + int(prx * 0.55), pad_cy + int(pry * 0.4)], fill=PINK)

    img = img.resize((1024, 1024), Image.LANCZOS)
    img.save(out, "PNG", optimize=True)
    print(f"wrote {out} {os.path.getsize(out)} bytes")


if __name__ == "__main__":
    main()
