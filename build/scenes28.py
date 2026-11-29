"""Scene drawing for the 28 Nov 2026 frontpage. Each scene: flat shapes, bold
silhouettes, a literal moment of the story, and must read at 300px across.
Scenes are drawn into small sub-images and pasted into the cards, so every
function takes a fresh ImageDraw on its own box starting at (0, 0).
"""
from PIL import ImageDraw
import math


def _panel(draw, box, sky, ground=None, horizon=0.62):
    """Paint a sky band and an optional ground band; return the horizon y."""
    x0, y0, x1, y1 = box
    hy = y0 + (y1 - y0) * horizon
    draw.rectangle([x0, y0, x1, hy], fill=sky)
    if ground:
        draw.rectangle([x0, hy, x1, y1], fill=ground)
    return hy


def _jet(draw, cx, cy, s, col, angle=0):
    pts = [(s, 0), (-s * 0.4, -s * 0.16), (-s * 0.85, -s * 0.55), (-s * 0.66, 0),
           (-s * 0.85, s * 0.55), (-s * 0.4, s * 0.16)]
    rad = math.radians(angle)
    rot = [(cx + px * math.cos(rad) - py * math.sin(rad),
            cy + px * math.sin(rad) + py * math.cos(rad)) for px, py in pts]
    draw.polygon(rot, fill=col)


def _explosion(draw, cx, cy, r, col=(245, 160, 40), core=(250, 220, 120)):
    pts = []
    for i in range(16):
        ang = math.pi * 2 * i / 16
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((cx + math.cos(ang) * rr, cy + math.sin(ang) * rr))
    draw.polygon(pts, fill=col)
    draw.ellipse([cx - r * 0.3, cy - r * 0.3, cx + r * 0.3, cy + r * 0.3], fill=core)


def _cityline(draw, x0, ybase, x1, col, hmin=8, hmax=30, w=7):
    """Night-city silhouette row with a few lit windows."""
    x = x0
    alt = 0
    while x < x1:
        h = hmin + ((x * 37 + alt * 11) % max(1, (hmax - hmin)))
        draw.rectangle([x, ybase - h, x + w, ybase], fill=col)
        for wy in range(int(ybase - h + 3), int(ybase - 2), 5):
            if (x + wy) % 3 == 0:
                draw.point((x + 2, wy), fill=(240, 220, 120))
        x += w + 3
        alt += 1


def scene_election(draw, box, params):
    """Ballot box seen at an angle — wide side face and bright narrow front —
    so it reads as a box, not a slab. Taipei-101-style tower, big green check."""
    x0, y0, x1, y1 = box
    gy = _panel(draw, box, (206, 222, 236), (228, 230, 224), 0.72)
    w = x1 - x0
    s = w / 10
    # city backdrop, pale
    _cityline(draw, x0 + 2, gy, x1 - 2, (176, 188, 198), 6, 15, 8)
    # tapering tower, stacked segments, darker
    bx = x0 + w * 0.72
    th = (gy - y0) * 0.85
    seg = th / 6
    for i in range(6):
        ww = s * (0.72 - i * 0.05)
        cxm = bx + s * 0.35
        draw.rectangle([cxm - ww / 2, gy - (i + 1) * seg, cxm + ww / 2, gy - i * seg],
                       fill=(110, 130, 140))
    draw.polygon([(bx + s * 0.35 - 2, gy - th), (bx + s * 0.35, gy - th - seg * 0.9),
                  (bx + s * 0.35 + 2, gy - th)], fill=(110, 130, 140))
    # ballot box: dark red body seen slightly from the side, one flat slab
    bw, bh = s * 2.3, s * 1.5
    bxx, byy = x0 + w * 0.07, gy
    # side face hint (darker strip on the left)
    draw.polygon([(bxx, byy - bh * 0.85), (bxx + bw * 0.18, byy - bh),
                  (bxx + bw * 0.18, byy), (bxx, byy)], fill=(150, 44, 38))
    draw.rectangle([bxx + bw * 0.18, byy - bh, bxx + bw, byy], fill=(196, 60, 50),
                   outline=(120, 34, 30), width=1)
    # top plane
    draw.polygon([(bxx, byy - bh * 0.85), (bxx + 5, byy - bh - 9),
                  (bxx + bw + 5, byy - bh - 9), (bxx + bw, byy - bh)],
                 fill=(146, 42, 36))
    slot_x = bxx + bw * 0.6
    draw.rectangle([slot_x - 13, byy - bh - 11, slot_x + 13, byy - bh - 5],
                   fill=(26, 24, 24))
    # ballot paper sliding into the slot, with ruled lines
    draw.polygon([(slot_x - 10, byy - bh - 11), (slot_x + 10, byy - bh - 11),
                  (slot_x + 8, byy - bh - 33), (slot_x - 8, byy - bh - 33)],
                 fill=(253, 251, 244), outline=(150, 146, 138))
    draw.line([(slot_x - 5, byy - bh - 19), (slot_x + 5, byy - bh - 19)],
              fill=(120, 120, 115), width=1)
    draw.line([(slot_x - 5, byy - bh - 24), (slot_x + 4, byy - bh - 24)],
              fill=(120, 120, 115), width=1)
    # bold white VOTE letters down the front face
    from PIL import ImageFont as _IF
    vfp = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
    vf = _IF.truetype(vfp, int(max(10, bh * 0.4)))
    vt = "VOTE"
    vx = bxx + bw * 0.18 + (bw * 0.82 - draw.textlength(vt, font=vf)) / 2
    draw.text((vx, byy - bh * 0.72), vt, font=vf, fill=(252, 248, 238))
    # bold green check floating right of the box, big enough to read at 300px
    cxp, cyp = x0 + w * 0.5, y0 + (gy - y0) * 0.32
    draw.line([(cxp - s * 0.5, cyp), (cxp - s * 0.08, cyp + s * 0.48)],
              fill=(26, 132, 74), width=8)
    draw.line([(cxp - s * 0.08, cyp + s * 0.48), (cxp + s * 0.82, cyp - s * 0.58)],
              fill=(26, 132, 74), width=8)


def scene_war(draw, box, params):
    """Night airstrike: jet incoming, fireball over a village silhouette."""
    x0, y0, x1, y1 = box
    hy = _panel(draw, box, (18, 22, 38), (30, 28, 26), 0.72)
    w = x1 - x0
    s = w / 10
    for i in range(12):
        sx = x0 + (i * 53) % int(w)
        sy = y0 + (i * 29) % max(1, int(hy - y0 - 6))
        draw.point((sx, sy), fill=(200, 205, 220))
    _cityline(draw, x0 + 2, hy, x1 - 2, (44, 40, 38), 6, 16, 9)
    _jet(draw, x0 + w * 0.72, y0 + (hy - y0) * 0.32, s * 0.9, (170, 176, 186), angle=160)
    _explosion(draw, x0 + w * 0.3, hy - 4, s * 0.72)
    draw.ellipse([x0 + w * 0.22, hy - s * 1.6, x0 + w * 0.38, hy - s * 0.7], fill=(60, 56, 52))


def scene_missiles(draw, box, params):
    """Interceptor trails crossing a night sky above a city."""
    x0, y0, x1, y1 = box
    hy = _panel(draw, box, (16, 20, 36), (28, 26, 30), 0.78)
    w = x1 - x0
    s = w / 10
    _cityline(draw, x0 + 2, hy, x1 - 2, (40, 38, 44), 8, 22, 8)
    for i, xstart in enumerate([0.15, 0.4, 0.65]):
        sx = x0 + w * xstart
        ex = sx + w * 0.22
        ey = y0 + 6 + i * 4
        draw.line([(sx, hy - 4), (ex, ey)], fill=(240, 230, 200), width=2)
        draw.line([(sx, hy - 4), (ex - w * 0.06, ey + (hy - ey) * 0.35)],
                  fill=(230, 140, 60), width=3)
    _explosion(draw, x0 + w * 0.62, y0 + 12, s * 0.32, col=(250, 210, 90))
    _explosion(draw, x0 + w * 0.84, y0 + 8, s * 0.26, col=(250, 210, 90))


def scene_chart_down(draw, box, params):
    """A falling bitcoin token dragging a red chart down — the slide under $60K."""
    x0, y0, x1, y1 = box
    _panel(draw, box, (248, 246, 238), (240, 236, 226), 0.99)
    w = x1 - x0
    h = y1 - y0
    for i in range(1, 4):
        gy = y0 + h * i / 4
        draw.line([(x0 + 4, gy), (x1 - 4, gy)], fill=(220, 216, 205), width=1)
    # descending red candlesticks, mostly red with rare small green
    n = 9
    cw = (w - 16) / n
    price = 0.2
    for i in range(n):
        cx = x0 + 8 + i * cw + cw / 2
        top = y0 + h * price
        drop = h * (0.05 + (i % 3) * 0.03)
        col = (192, 52, 46) if i % 4 != 2 else (70, 132, 84)
        enddrop = drop if col[0] > 100 else -drop * 0.7
        draw.line([(cx, top - 4), (cx, top + abs(enddrop) + 4)], fill=col, width=1)
        yy0, yy1 = sorted([top, top + enddrop])
        draw.rectangle([cx - cw * 0.28, yy0, cx + cw * 0.28, max(yy1, yy0 + 1)], fill=col)
        price += 0.052 + (i % 2) * 0.014
    # big orange bitcoin token tumbling at the front-left, tilted
    bx, by = x0 + w * 0.2, y0 + h * 0.42
    br = min(w, h) * 0.3
    draw.ellipse([bx - br, by - br, bx + br, by + br], fill=(240, 158, 32),
                 outline=(190, 118, 20), width=3)
    draw.ellipse([bx - br * 0.8, by - br * 0.8, bx + br * 0.8, by + br * 0.8],
                 fill=(247, 176, 62))
    from PIL import ImageFont as _IF
    bfp = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
    bf = _IF.truetype(bfp, int(br * 1.1))
    bt = "₿"
    twd = draw.textlength(bt, font=bf)
    draw.text((bx - twd / 2, by - br * 0.62), bt, font=bf, fill=(252, 244, 228))
    # crack across the token
    draw.line([(bx - br * 0.1, by - br), (bx + br * 0.08, by - br * 0.2),
               (bx - br * 0.06, by + br * 0.5), (bx + br * 0.1, by + br)],
              fill=(150, 92, 16), width=3)
    # bold red arrow driving down past the token
    ax0, ay0 = x0 + w * 0.42, y0 + h * 0.2
    ax1, ay1 = x0 + w * 0.9, y0 + h * 0.7
    draw.line([(ax0, ay0), (ax1, ay1)], fill=(190, 50, 44), width=5)
    draw.polygon([(ax1, ay1), (ax1 - 13, ay1 - 2), (ax1 - 3, ay1 - 13)], fill=(190, 50, 44))


def scene_chart_up(draw, box, params):
    """Green ascending candlesticks with a bold arrow — a rating upgrade rally."""
    x0, y0, x1, y1 = box
    _panel(draw, box, (246, 248, 240), (238, 240, 228), 0.99)
    w = x1 - x0
    h = y1 - y0
    for i in range(1, 4):
        gy = y0 + h * i / 4
        draw.line([(x0 + 4, gy), (x1 - 4, gy)], fill=(218, 220, 205), width=1)
    n = 9
    cw = (w - 16) / n
    price = 0.78
    for i in range(n):
        cx = x0 + 8 + i * cw + cw / 2
        top = y0 + h * price
        rise = h * (0.05 + (i % 3) * 0.025)
        col = (46, 125, 70) if i % 4 != 2 else (180, 70, 55)
        endrise = -rise if col[1] > 100 else rise * 0.6
        draw.line([(cx, top - abs(endrise) - 3), (cx, top + 3)], fill=col, width=1)
        yy0, yy1 = sorted([top + endrise, top])
        draw.rectangle([cx - cw * 0.28, yy0, cx + cw * 0.28, max(yy1, yy0 + 1)], fill=col)
        price -= 0.056 + (i % 2) * 0.013
    ax0, ay0 = x0 + w * 0.12, y0 + h * 0.76
    ax1, ay1 = x0 + w * 0.82, y0 + h * 0.18
    draw.line([(ax0, ay0), (ax1, ay1)], fill=(46, 125, 70), width=5)
    draw.polygon([(ax1, ay1), (ax1 - 12, ay1 + 2), (ax1 - 3, ay1 + 12)], fill=(46, 125, 70))


def scene_drones(draw, box, params):
    """Attack drones swarming a lit night skyline, tracer fire rising to meet them."""
    x0, y0, x1, y1 = box
    hy = _panel(draw, box, (16, 20, 40), (20, 20, 26), 0.72)
    w = x1 - x0
    s = w / 10
    # dense lit cityline — windows glowing warm
    x = x0 + 2
    alt = 0
    while x < x1 - 2:
        hh = 10 + ((x * 37 + alt * 11) % 20)
        draw.rectangle([x, hy - hh, x + 8, hy], fill=(30, 32, 46))
        for wy in range(int(hy - hh + 3), int(hy - 2), 5):
            for wx in (x + 2, x + 5):
                if (wx + wy) % 3 == 0:
                    draw.rectangle([wx, wy, wx + 2, wy + 2], fill=(246, 200, 96))
        x += 11
        alt += 1
    # searchlight beams sweeping up
    for bx in (0.18, 0.52, 0.85):
        draw.polygon([(x0 + w * bx, hy), (x0 + w * bx + 4, hy),
                      (x0 + w * bx - w * 0.06, y0), (x0 + w * bx - w * 0.06 - 4, y0)],
                     fill=(36, 42, 66))
    # drones: bigger, lighter quadcopters with red eyes, spread across the sky
    for i, (fx, fy, sc) in enumerate([(0.2, 0.28, 1.15), (0.44, 0.16, 0.95), (0.62, 0.34, 1.2),
                                      (0.82, 0.22, 1.0), (0.32, 0.46, 0.85)]):
        cx = x0 + w * fx
        cy = y0 + (hy - y0) * fy
        r = s * 0.4 * sc
        for ang in (45, 135, 225, 315):
            rad = math.radians(ang)
            ax = cx + math.cos(rad) * r
            ay = cy + math.sin(rad) * r * 0.6
            draw.line([(cx, cy), (ax, ay)], fill=(176, 182, 196), width=2)
            draw.ellipse([ax - 2.5, ay - 2.5, ax + 2.5, ay + 2.5], fill=(186, 192, 206))
        draw.ellipse([cx - r * 0.38, cy - r * 0.24, cx + r * 0.38, cy + r * 0.24],
                     fill=(110, 116, 132), outline=(200, 205, 216))
        draw.ellipse([cx - 2, cy - 2, cx + 2, cy + 2], fill=(240, 70, 58))
    # tracer fire arcs rising from the city toward the drones
    for lx, tx in ((0.28, 0.33), (0.55, 0.6), (0.75, 0.8)):
        x_start = x0 + w * lx
        x_end = x0 + w * tx
        y_end = y0 + (hy - y0) * 0.3
        draw.line([(x_start, hy - 2), (x_end, y_end)], fill=(250, 200, 90), width=1)
        draw.ellipse([x_end - 1.5, y_end - 1.5, x_end + 1.5, y_end + 1.5], fill=(250, 224, 140))


def scene_health(draw, box, params):
    """Spiked virus particle facing a syringe — the outbreak and the vaccine race."""
    x0, y0, x1, y1 = box
    _panel(draw, box, (232, 240, 244), (224, 232, 236), 0.99)
    w = x1 - x0
    h = y1 - y0
    cx, cy = x0 + w * 0.33, y0 + h * 0.5
    r = min(w, h) * 0.22
    for a in range(0, 360, 30):
        rad = math.radians(a)
        x2 = cx + math.cos(rad) * r * 1.55
        y2 = cy + math.sin(rad) * r * 1.55
        draw.line([(cx + math.cos(rad) * r * 0.9, cy + math.sin(rad) * r * 0.9), (x2, y2)],
                  fill=(150, 40, 40), width=3)
        draw.ellipse([x2 - 3, y2 - 3, x2 + 3, y2 + 3], fill=(170, 50, 50))
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(190, 60, 58))
    for (dx, dy, rr) in [(-0.3, -0.2, 0.18), (0.25, 0.1, 0.14), (0.0, 0.35, 0.1)]:
        draw.ellipse([cx + dx * r - rr * r, cy + dy * r - rr * r,
                      cx + dx * r + rr * r, cy + dy * r + rr * r], fill=(150, 40, 40))
    sx, sy = x0 + w * 0.68, y0 + h * 0.42
    draw.rectangle([sx, sy, sx + w * 0.17, sy + h * 0.09], fill=(226, 228, 232),
                   outline=(90, 96, 110), width=2)
    draw.rectangle([sx + w * 0.17, sy + h * 0.025, sx + w * 0.21, sy + h * 0.065],
                   fill=(90, 96, 110))
    draw.line([(sx + w * 0.21, sy + h * 0.045), (sx + w * 0.28, sy + h * 0.045)],
              fill=(60, 64, 76), width=2)
    draw.rectangle([sx - w * 0.04, sy - h * 0.02, sx, sy + h * 0.11], fill=(90, 96, 110))
    draw.rectangle([sx + w * 0.02, sy + h * 0.015, sx + w * 0.1, sy + h * 0.075],
                   fill=(120, 190, 220))


def scene_parliament(draw, box, params):
    """A big ballot box with a green check plus a blue seat-sweep — a landslide,
    composed flat so it reads even in a shallow scene."""
    x0, y0, x1, y1 = box
    _panel(draw, box, (240, 238, 230), (232, 228, 218), 0.99)
    w = x1 - x0
    h = y1 - y0
    cx = x0 + w / 2
    cy = y0 + h / 2
    # flat hemicycle arc across the lower half, coloured blue-sweep left to red right
    R = w * 0.5
    acy = y1 + h * 0.9  # deep centre so only the arc crown shows in the band
    total = 40
    dot = max(2.4, h * 0.07)
    blue_share = 0.64
    for i in range(total):
        ang = math.pi - math.pi * i / (total - 1)
        x = cx - math.cos(ang) * R * 0.82
        y = acy - math.sin(ang) * h * 1.5
        col = (40, 90, 170) if i < total * blue_share else (190, 60, 50)
        draw.ellipse([x - dot, y - dot, x + dot, y + dot], fill=col)
    # big ballot box centred-left overlapping the arc, with a bold check
    bw = min(w * 0.3, h * 0.9)
    bx0, by0 = x0 + w * 0.06, y0 + h * 0.12
    bx1, by1 = bx0 + bw, by0 + bw * 0.86
    draw.rectangle([bx0, by0, bx1, by1], fill=(58, 64, 74), outline=(30, 34, 40), width=2)
    # slot
    draw.rectangle([bx0 + bw * 0.2, by0 + bw * 0.1, bx1 - bw * 0.2, by0 + bw * 0.2], fill=(20, 24, 30))
    # ballot paper sticking out with green check
    draw.polygon([(bx0 + bw * 0.3, by0 - bw * 0.28), (bx0 + bw * 0.72, by0 - bw * 0.28),
                  (bx0 + bw * 0.66, by0 + bw * 0.12), (bx0 + bw * 0.36, by0 + bw * 0.12)],
                 fill=(250, 248, 240), outline=(200, 196, 186))
    ckx, cky = bx0 + bw * 0.51, by0 - bw * 0.12
    cr = bw * 0.16
    draw.line([(ckx - cr, cky), (ckx - cr * 0.2, cky + cr * 0.8)], fill=(34, 150, 84), width=max(2, int(cr * 0.45)))
    draw.line([(ckx - cr * 0.2, cky + cr * 0.8), (ckx + cr, cky - cr * 0.7)], fill=(34, 150, 84), width=max(2, int(cr * 0.45)))


def scene_protest(draw, box, params):
    """Dense marching crowd with big placards — composed wide for shallow boxes."""
    x0, y0, x1, y1 = box
    w = x1 - x0
    h = y1 - y0
    s = w / 10
    # horizon adapts to shallow boxes: keep the crowd readable even at 24% card height
    hy = _panel(draw, box, (206, 200, 188), (150, 144, 134), 0.6)
    shallow = (y1 - y0) < s * 2.2
    ph = s * 0.78 if not shallow else s * 0.62
    pw = s * 1.15
    for i, (fx, col, mark) in enumerate([(0.08, (250, 246, 238), 1), (0.3, (178, 52, 46), 0),
                                         (0.5, (250, 246, 238), 1), (0.68, (30, 60, 110), 0),
                                         (0.85, (250, 246, 238), 1)]):
        bx = x0 + w * fx
        by = y0 + 2 + (i % 2) * 2
        draw.line([(bx + pw / 2, by + ph), (bx + pw / 2, hy + 6)], fill=(60, 56, 50), width=3)
        draw.rectangle([bx, by, bx + pw, by + ph], fill=col, outline=(30, 28, 26), width=2)
        if mark and ph > s * 0.5:
            cxm, cym = bx + pw / 2, by + ph / 2
            r = ph * 0.3
            draw.ellipse([cxm - r, cym - r, cxm + r, cym + r], outline=(190, 40, 36), width=3)
            draw.line([(cxm - r * 0.7, cym - r * 0.7), (cxm + r * 0.7, cym + r * 0.7)],
                      fill=(190, 40, 36), width=3)
    n = 16
    for i in range(n):
        cx = x0 + w * (0.03 + 0.94 * i / (n - 1))
        cy = hy - s * 0.28 + (i % 3) * 2
        rr = s * 0.24
        col = (48 + (i * 17) % 30, 44 + (i * 13) % 26, 50 + (i * 11) % 22)
        draw.ellipse([cx - rr, cy - rr * 1.8, cx + rr, cy - rr * 0.1], fill=col)
    shoulder_top = hy - s * 0.34
    for i in range(n):
        cx = x0 + w * (0.03 + 0.94 * i / (n - 1))
        rr = s * 0.3
        col = (40 + (i * 19) % 28, 38 + (i * 7) % 20, 44 + (i * 5) % 18)
        draw.pieslice([cx - rr, shoulder_top, cx + rr, shoulder_top + rr * 2.4], 180, 360, fill=col)
    draw.rectangle([x0, shoulder_top + s * 0.5, x1, y1], fill=(42, 40, 44))


def scene_flood(draw, box, params):
    """Rooftops above the floodline under rain, an orange rescue boat."""
    x0, y0, x1, y1 = box
    hy = _panel(draw, box, (120, 138, 156), (44, 74, 96), 0.5)
    w = x1 - x0
    s = w / 10
    for i in range(24):
        rx = x0 + (i * 37) % int(w)
        ry = y0 + (i * 23) % max(1, int(hy - y0))
        draw.line([(rx, ry), (rx - 3, ry + 7)], fill=(158, 176, 194), width=1)
    for i, fx in enumerate([0.1, 0.42, 0.75]):
        hx = x0 + w * fx
        hw = s * (1.3 + (i % 2) * 0.3)
        draw.polygon([(hx, hy), (hx + hw / 2, hy - s * 0.75), (hx + hw, hy)], fill=(120, 84, 60))
        draw.polygon([(hx - s * 0.08, hy - s * 0.02), (hx + hw / 2, hy - s * 0.85),
                      (hx + hw + s * 0.08, hy - s * 0.02)], fill=(86, 56, 40))
    bx = x0 + w * 0.55
    by = hy + (y1 - hy) * 0.28
    bw2 = s * 2.2
    draw.polygon([(bx, by), (bx + bw2, by), (bx + bw2 - s * 0.3, by + s * 0.5),
                  (bx + s * 0.3, by + s * 0.5)], fill=(230, 120, 40))
    for dx in (0.5, 1.3):
        draw.ellipse([bx + s * dx - 3, by - s * 0.5, bx + s * dx + 3, by - s * 0.2],
                     fill=(60, 56, 52))
        draw.rectangle([bx + s * dx - 3.5, by - s * 0.2, bx + s * dx + 3.5, by],
                       fill=(250, 200, 70))
    for wy in range(3):
        yy = hy + wy * (y1 - hy) / 3 + 2
        pts = []
        for xx in range(int(x0), int(x1) + 1, 6):
            pts.append((xx, yy + math.sin((xx + wy * 20) / 14) * 3))
        draw.line(pts, fill=(96, 136, 166), width=2)


def scene_quake(draw, box, params):
    """A deep crack splitting the ground, a leaning house, falling debris."""
    x0, y0, x1, y1 = box
    hy = _panel(draw, box, (222, 214, 196), (178, 160, 132), 0.5)
    w = x1 - x0
    s = w / 10
    # leaning house left, cracked wall
    hx = x0 + w * 0.08
    hw = s * 1.7
    hh = s * 1.6
    tilt = 8
    pts = [(hx, hy), (hx + tilt, hy - hh), (hx + hw + tilt, hy - hh), (hx + hw, hy)]
    draw.polygon(pts, fill=(150, 132, 110), outline=(100, 86, 68))
    rp = [(hx - 3 + tilt * 1.2, hy - hh), (hx + hw / 2 + tilt * 1.2, hy - hh - s * 0.6),
          (hx + hw + 3 + tilt * 1.2, hy - hh)]
    draw.polygon(rp, fill=(110, 90, 70))
    draw.rectangle([hx + tilt * 0.7 + hw * 0.22, hy - hh * 0.72,
                    hx + tilt * 0.7 + hw * 0.58, hy - hh * 0.42], fill=(60, 70, 80))
    draw.line([(hx + tilt * 0.7 + hw * 0.22, hy - hh * 0.72),
               (hx + tilt * 0.7 + hw * 0.58, hy - hh * 0.42)], fill=(200, 200, 200), width=1)
    # crack across the house wall
    draw.line([(hx + hw * 0.5, hy - hh), (hx + hw * 0.42, hy - hh * 0.5), (hx + hw * 0.5, hy)],
              fill=(80, 66, 52), width=2)
    draw.ellipse([hx - s * 0.5, hy - s * 0.5, hx + hw + s * 0.7, hy + s * 0.2], fill=(206, 192, 166))
    # dominant fissure tearing bottom open, dark with depth shading
    crack = []
    x = x0 + w * 0.52
    y = hy + 1
    crack.append((x, y))
    step = 0
    while y < y1 - 4:
        y += (y1 - hy) * 0.2
        x += (w * 0.05) if step % 2 == 0 else -(w * 0.04)
        step += 1
        crack.append((x, min(y, y1 - 3)))
    draw.line(crack, fill=(28, 22, 16), width=7)
    draw.line([(cxp + 3, cyp) for cxp, cyp in crack], fill=(72, 60, 46), width=2)
    for sx2, sy2 in [(0.38, 0.75), (0.78, 0.8)]:
        xx = x0 + w * sx2
        yy = hy + (y1 - hy) * 0.3
        pts2 = [(xx, yy), (xx + w * 0.06, yy + 5), (xx + w * 0.03, yy + 10)]
        draw.line(pts2, fill=(50, 40, 30), width=2)
    # car tipped into the fissure edge, small and unmistakable
    cx2 = x0 + w * 0.6
    cy2 = hy + (y1 - hy) * 0.32
    draw.polygon([(cx2, cy2), (cx2 + s * 0.9, cy2 + s * 0.18), (cx2 + s * 0.82, cy2 + s * 0.5),
                  (cx2 + s * 0.05, cy2 + s * 0.32)], fill=(170, 60, 50))
    for i, (fx, fy) in enumerate([(0.66, 0.18), (0.72, 0.3), (0.58, 0.4)]):
        dx = x0 + w * fx
        dy = y0 + (hy - y0) * fy + (hy - y0) * 0.5
        sz = 3 + (i % 2) * 2
        draw.polygon([(dx, dy), (dx + sz, dy - 2), (dx + sz + 1, dy + sz), (dx - 1, dy + sz)],
                     fill=(120, 104, 84))


def scene_parade(draw, box, params):
    """Giant character balloon floating down a skyscraper canyon, handlers below."""
    x0, y0, x1, y1 = box
    hy = _panel(draw, box, (198, 222, 238), (150, 146, 140), 0.78)
    w = x1 - x0
    s = w / 10
    for side in (0, 1):
        for i, bh in enumerate([s * 2.6, s * 3.4, s * 2.9]):
            bw = s * 0.62
            xx = x0 + i * bw * 1.06 if side == 0 else x1 - (i + 1) * bw * 1.06
            draw.rectangle([xx, hy - bh, xx + bw, hy], fill=(96, 100, 108))
            for wy in range(int(hy - bh + 4), int(hy - 4), 7):
                for wxp in range(int(xx + 3), int(xx + bw - 3), 6):
                    if (wxp + wy) % 4 == 0:
                        draw.rectangle([wxp, wy, wxp + 2, wy + 3], fill=(240, 220, 140))
    bx = x0 + w * 0.5
    by = y0 + (hy - y0) * 0.32
    draw.ellipse([bx - s * 1.35, by - s * 1.0, bx + s * 1.35, by + s * 1.0], fill=(232, 90, 48))
    draw.ellipse([bx - s * 1.2, by - s * 0.4, bx - s * 0.3, by + s * 0.5], fill=(200, 66, 32))
    draw.ellipse([bx + s * 0.2, by - s * 0.45, bx + s * 0.55, by - s * 0.1], fill=(250, 244, 232))
    draw.ellipse([bx + s * 0.32, by - s * 0.38, bx + s * 0.46, by - s * 0.24], fill=(30, 30, 30))
    draw.polygon([(bx + s * 0.55, by - s * 0.34), (bx + s * 1.05, by - s * 0.2),
                  (bx + s * 0.55, by - s * 0.06)], fill=(250, 190, 60))
    sx2 = x0 + w * 0.16
    sy2 = y0 + (hy - y0) * 0.5
    pts = []
    for i in range(10):
        ang = math.pi / 2 + i * math.pi / 5
        rr = s * 0.5 if i % 2 == 0 else s * 0.22
        pts.append((sx2 + math.cos(ang) * rr, sy2 - math.sin(ang) * rr))
    draw.polygon(pts, fill=(250, 200, 70))
    draw.line([(sx2, sy2 + s * 0.5), (sx2 + s * 0.2, hy)], fill=(90, 86, 82), width=1)
    for dx in (-0.7, 0, 0.7):
        draw.line([(bx + s * dx, by + s * 1.0), (bx + s * dx * 1.5, hy)], fill=(90, 86, 82), width=1)
    for i in range(14):
        cx = x0 + 6 + i * (w - 12) / 14
        cy = hy - 3
        draw.ellipse([cx - 2, cy - 6, cx + 2, cy - 2], fill=(50 + (i * 29) % 70, 48, 54))
        draw.rectangle([cx - 2.5, cy - 2, cx + 2.5, cy + 2], fill=(40 + (i * 41) % 60, 44, 50))
    for i in range(22):
        cxx = x0 + (i * 53) % int(w)
        cyy = y0 + (i * 37) % max(1, int(hy - y0 - 10))
        col = [(232, 90, 48), (250, 200, 70), (70, 140, 200), (200, 70, 120)][i % 4]
        draw.rectangle([cxx, cyy, cxx + 2, cyy + 2], fill=col)


def scene_school(draw, box, params):
    """Schoolhouse with a sign band, ambulance racing in with lights flashing."""
    x0, y0, x1, y1 = box
    hy = _panel(draw, box, (208, 224, 236), (172, 168, 152), 0.74)
    w = x1 - x0
    s = w / 10
    hx = x0 + w * 0.06
    hw = s * 2.9
    hh = (hy - y0) * 0.62
    draw.rectangle([hx, hy - hh, hx + hw, hy], fill=(196, 122, 80))
    draw.polygon([(hx - s * 0.18, hy - hh), (hx + hw / 2, hy - hh - s * 0.75),
                  (hx + hw + s * 0.18, hy - hh)], fill=(140, 82, 52))
    draw.rectangle([hx + hw * 0.2, hy - hh - s * 0.32, hx + hw * 0.8, hy - hh - s * 0.02],
                   fill=(240, 236, 226))
    wrows = 1 if hh < s * 1.3 else 2
    for r in range(wrows):
        for i in range(3):
            wy = hy - hh + s * 0.25 + r * s * 0.55
            if wy + s * 0.45 < hy - 2:
                draw.rectangle([hx + s * 0.25 + i * s * 0.9, wy,
                                hx + s * 0.7 + i * s * 0.9, wy + s * 0.42], fill=(170, 210, 230))
    draw.rectangle([hx + hw / 2 - s * 0.28, hy - s * 0.72, hx + hw / 2 + s * 0.28, hy],
                   fill=(100, 64, 42))
    ax = x0 + w * 0.55
    aw = s * 2.6
    ah = s * 1.05
    draw.rectangle([ax, hy - ah, ax + aw, hy - ah * 0.18], fill=(240, 240, 238))
    draw.rectangle([ax + aw, hy - ah * 0.78, ax + aw + s * 0.5, hy - ah * 0.18], fill=(228, 228, 226))
    draw.rectangle([ax + aw + s * 0.08, hy - ah * 0.68, ax + aw + s * 0.4, hy - ah * 0.34],
                   fill=(170, 205, 225))
    cxx = ax + aw * 0.5
    cyy = hy - ah * 0.6
    draw.rectangle([cxx - 2, cyy - 7, cxx + 2, cyy + 7], fill=(200, 40, 36))
    draw.rectangle([cxx - 7, cyy - 2, cxx + 7, cyy + 2], fill=(200, 40, 36))
    draw.line([ax, hy - ah * 0.42, ax + aw, hy - ah * 0.42], fill=(200, 40, 36), width=3)
    draw.rectangle([ax + s * 0.3, hy - ah - 5, ax + s * 0.55, hy - ah], fill=(220, 50, 44))
    for ang in (-50, -20, 10):
        rad = math.radians(ang)
        lx = ax + s * 0.42 + math.cos(rad) * 7
        ly = hy - ah - 5 + math.sin(rad) * 7
        draw.line([(ax + s * 0.42, hy - ah - 5), (lx, ly - 2)], fill=(240, 150, 90), width=1)
    for wx in (ax + s * 0.55, ax + aw * 0.85):
        draw.ellipse([wx - 4, hy - ah * 0.18 - 4, wx + 4, hy - ah * 0.18 + 4], fill=(50, 50, 54))
    draw.ellipse([ax - s * 1.1, hy - ah * 0.75, ax - s * 0.1, hy - ah * 0.05], fill=(210, 206, 198))
    draw.ellipse([ax - s * 1.5, hy - ah * 0.55, ax - s * 0.8, hy - ah * 0.02], fill=(220, 216, 208))


SCENES = {
    "election": scene_election,
    "war": scene_war,
    "missiles": scene_missiles,
    "chart_down": scene_chart_down,
    "chart_up": scene_chart_up,
    "drones": scene_drones,
    "health": scene_health,
    "parliament": scene_parliament,
    "parliament2": scene_parliament,
    "protest": scene_protest,
    "flood": scene_flood,
    "quake": scene_quake,
    "parade": scene_parade,
    "school": scene_school,
}
