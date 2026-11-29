"""Scene drawing for 28 Nov frontpage. Each scene: flat shapes, bold silhouette, reads at 300px."""
from PIL import ImageDraw
import math

def _panel(draw, box, sky, ground=None, horizon=0.62):
    x0, y0, x1, y1 = box
    hy = y0 + (y1 - y0) * horizon
    draw.rectangle([x0, y0, x1, hy], fill=sky)
    if ground:
        draw.rectangle([x0, hy, x1, y1], fill=ground)
    return hy

def _jet(draw, cx, cy, s, col, angle=0):
    pts = [(s, 0), (-s*0.4, -s*0.16), (-s*0.85, -s*0.55), (-s*0.66, 0), (-s*0.85, s*0.55), (-s*0.4, s*0.16)]
    rad = math.radians(angle)
    rot = [(cx + px*math.cos(rad) - py*math.sin(rad), cy + px*math.sin(rad) + py*math.cos(rad)) for px, py in pts]
    draw.polygon(rot, fill=col)

def _explosion(draw, cx, cy, r, col=(245, 160, 40), core=(250, 220, 120)):
    pts = []
    for i in range(16):
        ang = math.pi * 2 * i / 16
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((cx + math.cos(ang) * rr, cy + math.sin(ang) * rr))
    draw.polygon(pts, fill=col)
    draw.ellipse([cx - r*0.3, cy - r*0.3, cx + r*0.3, cy + r*0.3], fill=core)

def _cityline(draw, x0, ybase, x1, col, hmin=8, hmax=30, w=7):
    x = x0
    alt = 0
    while x < x1:
        h = hmin + ((x * 37 + alt * 11) % (hmax - hmin))
        draw.rectangle([x, ybase - h, x + w, ybase], fill=col)
        # windows
        for wy in range(int(ybase - h + 3), int(ybase - 2), 5):
            if (x + wy) % 3 == 0:
                draw.point((x + 2, wy), fill=(240, 220, 120))
        x += w + 3
        alt += 1

def scene_election(draw, box, params):
    """Ballot box casting vote with city skyline (Taipei 101 silhouette) behind."""
    x0, y0, x1, y1 = box
    gy = _panel(draw, box, (196, 216, 232), (226, 230, 224), 0.72)
    w = x1 - x0
    s = w / 10
    # skyline with taipei-101-like tower
    bx = x0 + w * 0.72
    th = (gy - y0) * 0.8
    # tower: stacked tapering segments
    seg = th / 6
    for i in range(6):
        ww = s * (0.7 - i * 0.05)
        cxm = bx + s * 0.35
        draw.rectangle([cxm - ww/2, gy - (i+1)*seg, cxm + ww/2, gy - i*seg], fill=(90, 110, 120))
    draw.polygon([(bx + s*0.35 - 2, gy - th), (bx + s*0.35, gy - th - seg*0.9), (bx + s*0.35 + 2, gy - th)], fill=(90, 110, 120))
    # other buildings
    _cityline(draw, x0 + 2, gy, x0 + w * 0.6, (150, 165, 175), 6, 18, 8)
    # ballot box front-left
    bw, bh = s * 2.4, s * 1.7
    bxx, byy = x0 + w * 0.14, gy
    draw.rectangle([bxx, byy - bh, bxx + bw, byy], fill=(178, 52, 46))
    draw.rectangle([bxx - 4, byy - bh - 8, bxx + bw + 4, byy - bh], fill=(140, 40, 36))
    draw.rectangle([bxx + bw/2 - 13, byy - bh - 8, bxx + bw/2 + 13, byy - bh - 3], fill=(30, 30, 30))
    # ballot paper
    draw.polygon([(bxx + bw/2 - 11, byy - bh - 8), (bxx + bw/2 + 11, byy - bh - 8), (bxx + bw/2 + 9, byy - bh - 28), (bxx + bw/2 - 9, byy - bh - 28)], fill=(252, 250, 242))
    draw.line([(bxx + bw/2 - 6, byy - bh - 15), (bxx + bw/2 + 6, byy - bh - 15)], fill=(120, 120, 115), width=1)
    # big check mark above
    cxp, cyp = x0 + w * 0.52, y0 + (gy - y0) * 0.4
    draw.line([(cxp - s*0.45, cyp), (cxp - s*0.08, cyp + s*0.42)], fill=(30, 120, 70), width=6)
    draw.line([(cxp - s*0.08, cyp + s*0.42), (cxp + s*0.65, cyp - s*0.5)], fill=(30, 120, 70), width=6)

def scene_war(draw, box, params):
    """Night airstrike: jet + explosion over village."""
    x0, y0, x1, y1 = box
    hy = _panel(draw, box, (18, 22, 38), (30, 28, 26), 0.72)
    w = x1 - x0
    s = w / 10
    # stars
    for i in range(12):
        sx = x0 + (i * 53) % int(w)
        sy = y0 + (i * 29) % int(hy - y0 - 6)
        draw.point((sx, sy), fill=(200, 205, 220))
    # village silhouettes
    _cityline(draw, x0 + 2, hy, x1 - 2, (44, 40, 38), 6, 16, 9)
    # jet incoming
    _jet(draw, x0 + w * 0.72, y0 + (hy - y0) * 0.35, s * 0.85, (150, 156, 166), angle=160)
    # explosion on ground
    _explosion(draw, x0 + w * 0.3, hy - 4, s * 0.7)
    # smoke
    draw.ellipse([x0 + w*0.24, hy - s*1.5, x0 + w*0.38, hy - s*0.7], fill=(60, 56, 52))

def scene_missiles(draw, box, params):
    """Interceptors rising over night city, trails crossing."""
    x0, y0, x1, y1 = box
    hy = _panel(draw, box, (16, 20, 36), (28, 26, 30), 0.78)
    w = x1 - x0
    s = w / 10
    _cityline(draw, x0 + 2, hy, x1 - 2, (40, 38, 44), 8, 22, 8)
    # missile trails
    for i, xstart in enumerate([0.15, 0.4, 0.65]):
        sx = x0 + w * xstart
        ex = sx + w * 0.22
        ey = y0 + 6 + i * 4
        draw.line([(sx, hy - 4), (ex, ey)], fill=(240, 230, 200), width=2)
        draw.line([(sx, hy - 4), (ex - w*0.06, ey + (hy-ey)*0.35)], fill=(230, 140, 60), width=3)
    # intercept bursts
    _explosion(draw, x0 + w * 0.62, y0 + 12, s * 0.32, col=(250, 210, 90))
    _explosion(draw, x0 + w * 0.84, y0 + 8, s * 0.26, col=(250, 210, 90))

def scene_chart_down(draw, box, params):
    """Red descending candlesticks."""
    x0, y0, x1, y1 = box
    _panel(draw, box, (248, 246, 238), (240, 236, 226), 0.99)
    w = x1 - x0; h = y1 - y0
    # gridlines
    for i in range(1, 4):
        gy = y0 + h * i / 4
        draw.line([(x0 + 4, gy), (x1 - 4, gy)], fill=(220, 216, 205), width=1)
    n = 9
    cw = (w - 16) / n
    price = 0.25
    for i in range(n):
        cx = x0 + 8 + i * cw + cw / 2
        top = y0 + h * price
        drop = h * (0.05 + (i % 3) * 0.03)
        col = (190, 50, 44) if i % 4 != 2 else (60, 130, 80)
        enddrop = drop if col[0] > 100 else -drop * 0.7
        draw.line([(cx, top - 4), (cx, top + abs(enddrop) + 4)], fill=col, width=1)
        yy0,yy1=sorted([top,top+enddrop]);draw.rectangle([cx - cw*0.28, yy0, cx + cw*0.28, max(yy1,yy0+1)], fill=col)
        price += 0.055 + (i % 2) * 0.015
    # big red arrow down
    ax0, ay0 = x0 + w * 0.55, y0 + h * 0.2
    ax1, ay1 = x0 + w * 0.9, y0 + h * 0.75
    draw.line([(ax0, ay0), (ax1, ay1)], fill=(190, 50, 44), width=5)
    draw.polygon([(ax1, ay1), (ax1 - 12, ay1 - 2), (ax1 - 3, ay1 - 12)], fill=(190, 50, 44))

def scene_chart_up(draw, box, params):
    """Green ascending chart with big arrow."""
    x0, y0, x1, y1 = box
    _panel(draw, box, (246, 248, 240), (238, 240, 228), 0.99)
    w = x1 - x0; h = y1 - y0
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
        yy0,yy1=sorted([top+endrise,top]);draw.rectangle([cx - cw*0.28, yy0, cx + cw*0.28, max(yy1,yy0+1)], fill=col)
        price -= 0.06 + (i % 2) * 0.014
    ax0, ay0 = x0 + w * 0.15, y0 + h * 0.8
    ax1, ay1 = x0 + w * 0.85, y0 + h * 0.2
    draw.line([(ax0, ay0), (ax1, ay1)], fill=(46, 125, 70), width=5)
    draw.polygon([(ax1, ay1), (ax1 - 12, ay1 + 2), (ax1 - 3, ay1 + 12)], fill=(46, 125, 70))

def scene_drones(draw, box, params):
    """Night skyline with drone swarm."""
    x0, y0, x1, y1 = box
    hy = _panel(draw, box, (20, 24, 44), (24, 24, 30), 0.75)
    w = x1 - x0
    s = w / 10
    _cityline(draw, x0 + 2, hy, x1 - 2, (34, 36, 48), 10, 30, 8)
    # drone shapes: x-quad silhouettes with red eyes
    for i, (fx, fy, sc) in enumerate([(0.2, 0.25, 1.0), (0.42, 0.15, 0.8), (0.6, 0.3, 1.1), (0.8, 0.2, 0.9), (0.32, 0.42, 0.7)]):
        cx = x0 + w * fx
        cy = y0 + (hy - y0) * fy
        r = s * 0.32 * sc
        for ang in (45, 135, 225, 315):
            rad = math.radians(ang)
            ax = cx + math.cos(rad) * r
            ay = cy + math.sin(rad) * r * 0.6
            draw.line([(cx, cy), (ax, ay)], fill=(140, 146, 160), width=2)
            draw.ellipse([ax - 2, ay - 2, ax + 2, ay + 2], fill=(150, 156, 170))
        draw.ellipse([cx - r*0.35, cy - r*0.22, cx + r*0.35, cy + r*0.22], fill=(90, 96, 110))
        draw.ellipse([cx - 1.5, cy - 1.5, cx + 1.5, cy + 1.5], fill=(230, 60, 50))
    # tracer fire upward
    for lx in (0.28, 0.55, 0.75):
        draw.line([(x0 + w*lx, hy - 2), (x0 + w*(lx+0.05), y0 + (hy-y0)*0.4)], fill=(250, 200, 90), width=1)

def scene_health(draw, box, params):
    """Virus particle + shield cross."""
    x0, y0, x1, y1 = box
    _panel(draw, box, (232, 240, 244), (224, 232, 236), 0.99)
    w = x1 - x0; h = y1 - y0
    cx, cy = x0 + w * 0.35, y0 + h * 0.5
    r = min(w, h) * 0.22
    # virus: red sphere with spikes
    for a in range(0, 360, 30):
        rad = math.radians(a)
        x2 = cx + math.cos(rad) * r * 1.55
        y2 = cy + math.sin(rad) * r * 1.55
        draw.line([(cx + math.cos(rad) * r * 0.9, cy + math.sin(rad) * r * 0.9), (x2, y2)], fill=(150, 40, 40), width=3)
        draw.ellipse([x2 - 3, y2 - 3, x2 + 3, y2 + 3], fill=(170, 50, 50))
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(190, 60, 58))
    for (dx, dy, rr) in [(-0.3, -0.2, 0.18), (0.25, 0.1, 0.14), (0.0, 0.35, 0.1)]:
        draw.ellipse([cx + dx*r - rr*r, cy + dy*r - rr*r, cx + dx*r + rr*r, cy + dy*r + rr*r], fill=(150, 40, 40))
    # syringe/vaccine on right
    sx, sy = x0 + w * 0.72, y0 + h * 0.42
    draw.rectangle([sx, sy, sx + w*0.16, sy + h*0.09], fill=(226, 228, 232), outline=(90, 96, 110), width=2)
    draw.rectangle([sx + w*0.16, sy + h*0.025, sx + w*0.2, sy + h*0.065], fill=(90, 96, 110))
    draw.line([(sx + w*0.2, sy + h*0.045), (sx + w*0.27, sy + h*0.045)], fill=(60, 64, 76), width=2)
    draw.rectangle([sx - w*0.04, sy - h*0.02, sx, sy + h*0.11], fill=(90, 96, 110))
    draw.rectangle([sx + w*0.02, sy + h*0.015, sx + w*0.1, sy + h*0.075], fill=(120, 190, 220))

def scene_parliament(draw, box, params):
    """Hemicycle dot-chart two colors."""
    x0, y0, x1, y1 = box
    _panel(draw, box, (240, 238, 230), (232, 228, 218), 0.99)
    w = x1 - x0; h = y1 - y0
    cx, cy = x0 + w / 2, y1 - 6
    rows = [(0.32, 8), (0.5, 12), (0.68, 16), (0.85, 20)]
    R = min(w * 0.44, h * 0.8)
    total = sum(cnt for _, cnt in rows)
    left_share = 0.62  # blue majority vs red
    idx = 0
    for ri, (rf, cnt) in enumerate(rows):
        r = R * rf
        for i in range(cnt):
            ang = math.pi - math.pi * i / (cnt - 1)
            x = cx - math.cos(ang) * r
            y = cy - math.sin(ang) * r * 0.72
            col = (40, 90, 170) if idx < total * left_share else (190, 60, 50)
            idx += 1
            draw.ellipse([x - 2.6, y - 2.6, x + 2.6, y + 2.6], fill=col)

def scene_protest(draw, box, params):
    """Dense crowd marching with large placards, unmistakably a street protest."""
    x0, y0, x1, y1 = box
    w = x1 - x0
    s = w / 10
    # dusk sky, no buildings clutter
    hy = _panel(draw, box, (206, 200, 188), (150, 144, 134), 0.62)
    # big placards overlapping top, bold blocks with thick black edge + slash marks
    for i, (fx, col, mark) in enumerate([(0.08, (250, 246, 238), 1), (0.3, (178, 52, 46), 0), (0.5, (250, 246, 238), 1), (0.68, (30, 60, 110), 0), (0.85, (250, 246, 238), 1)]):
        bx = x0 + w * fx
        by = y0 + (hy - y0) * (0.08 + (i % 2) * 0.1)
        pw, ph = s * 1.15, s * 0.78
        draw.line([(bx + pw/2, by + ph), (bx + pw/2, hy + 6)], fill=(60, 56, 50), width=3)
        draw.rectangle([bx, by, bx + pw, by + ph], fill=col, outline=(30, 28, 26), width=2)
        if mark:
            # bold NO-slash circle
            cxm, cym = bx + pw/2, by + ph/2
            r = ph * 0.32
            draw.ellipse([cxm - r, cym - r, cxm + r, cym + r], outline=(190, 40, 36), width=3)
            draw.line([(cxm - r*0.7, cym - r*0.7), (cxm + r*0.7, cym + r*0.7)], fill=(190, 40, 36), width=3)
    # dense crowd: overlapping heads in two rows + body mass at bottom
    n = 16
    for i in range(n):
        cx = x0 + w * (0.03 + 0.94 * i / (n - 1))
        cy = hy - s * 0.28 + (i % 3) * 2
        rr = s * 0.24
        col = (48 + (i * 17) % 30, 44 + (i * 13) % 26, 50 + (i * 11) % 22)
        draw.ellipse([cx - rr, cy - rr*1.8, cx + rr, cy - rr*0.1], fill=col)
    # solid shoulder band
    shoulder_top = hy - s * 0.34
    for i in range(n):
        cx = x0 + w * (0.03 + 0.94 * i / (n - 1))
        rr = s * 0.3
        col = (40 + (i * 19) % 28, 38 + (i * 7) % 20, 44 + (i * 5) % 18)
        draw.pieslice([cx - rr, shoulder_top, cx + rr, shoulder_top + rr * 2.4], 180, 360, fill=col)
    draw.rectangle([x0, shoulder_top + s*0.5, x1, y1], fill=(42, 40, 44))

def scene_flood(draw, box, params):
    """Street under water, rooftops above the floodline, rescue boat."""
    x0, y0, x1, y1 = box
    hy = _panel(draw, box, (120, 138, 156), (44, 74, 96), 0.5)
    w = x1 - x0
    s = w / 10
    # rain
    for i in range(24):
        rx = x0 + (i * 37) % int(w)
        ry = y0 + (i * 23) % int(hy - y0)
        draw.line([(rx, ry), (rx - 3, ry + 7)], fill=(158, 176, 194), width=1)
    # rooftops + tree above waterline
    for i, fx in enumerate([0.1, 0.42, 0.75]):
        hx = x0 + w * fx
        hw = s * (1.3 + (i % 2) * 0.3)
        # only roof visible above hy
        draw.polygon([(hx, hy), (hx + hw/2, hy - s*0.75), (hx + hw, hy)], fill=(120, 84, 60))
        draw.polygon([(hx - s*0.08, hy - s*0.02), (hx + hw/2, hy - s*0.85), (hx + hw + s*0.08, hy - s*0.02)], fill=(86, 56, 40))
    # rescue boat right-center, orange with two figures
    bx = x0 + w * 0.55
    by = hy + (y1 - hy) * 0.3
    bw2 = s * 2.2
    draw.polygon([(bx, by), (bx + bw2, by), (bx + bw2 - s*0.3, by + s*0.5), (bx + s*0.3, by + s*0.5)], fill=(230, 120, 40))
    for dx in (0.5, 1.3):
        draw.ellipse([bx + s*dx - 3, by - s*0.5, bx + s*dx + 3, by - s*0.2], fill=(60, 56, 52))
        draw.rectangle([bx + s*dx - 3.5, by - s*0.2, bx + s*dx + 3.5, by], fill=(250, 200, 70))
    # waves
    for wy in range(3):
        yy = hy + wy * (y1 - hy) / 3 + 2
        pts = []
        for xx in range(int(x0), int(x1) + 1, 6):
            pts.append((xx, yy + math.sin((xx + wy * 20) / 14) * 3))
        draw.line(pts, fill=(96, 136, 166), width=2)

def scene_quake(draw, box, params):
    """Big crack splitting the ground open, leaning house, unmistakably an earthquake."""
    x0, y0, x1, y1 = box
    hy = _panel(draw, box, (216, 208, 190), (176, 158, 130), 0.58)
    w = x1 - x0
    s = w / 10
    # one leaning house left
    hx = x0 + w * 0.12
    hw = s * 1.6
    hh = s * 1.5
    tilt = 7
    pts = [(hx, hy), (hx + tilt, hy - hh), (hx + hw + tilt, hy - hh), (hx + hw, hy)]
    draw.polygon(pts, fill=(148, 130, 108))
    rp = [(hx - 3 + tilt*1.2, hy - hh), (hx + hw/2 + tilt*1.2, hy - hh - s*0.6), (hx + hw + 3 + tilt*1.2, hy - hh)]
    draw.polygon(rp, fill=(110, 90, 70))
    # broken window
    draw.rectangle([hx + tilt*0.7 + hw*0.25, hy - hh*0.72, hx + tilt*0.7 + hw*0.6, hy - hh*0.42], fill=(60, 70, 80))
    draw.line([(hx + tilt*0.7 + hw*0.25, hy - hh*0.72), (hx + tilt*0.7 + hw*0.6, hy - hh*0.42)], fill=(200, 200, 200), width=1)
    # dust cloud at base
    draw.ellipse([hx - s*0.5, hy - s*0.5, hx + hw + s*0.7, hy + s*0.2], fill=(204, 190, 164))
    # THE crack: dominant jagged black fissure across bottom with dark depth
    crack = [(x0 + w*0.55, hy + 1)]
    x = x0 + w * 0.55
    y = hy + 1
    import random as _r
    _r.seed(7)
    while y < y1 - 4:
        y += (y1 - hy) * 0.18
        x += _r.choice([-1, 1]) * w * 0.05
        crack.append((x, min(y, y1 - 3)))
    draw.line(crack, fill=(30, 24, 18), width=6)
    draw.line([(cx + 3, cy) for cx, cy in crack], fill=(70, 58, 44), width=1)
    # secondary cracks
    for sx, sy in [(0.4, 0.75), (0.75, 0.8)]:
        x = x0 + w * sx
        y = hy + (y1 - hy) * 0.3
        pts = [(x, y), (x + w*0.06, y + 5), (x + w*0.03, y + 10)]
        draw.line(pts, fill=(50, 40, 30), width=2)
    # falling debris chunks
    for i, (fx, fy) in enumerate([(0.62, 0.2), (0.7, 0.34), (0.55, 0.42)]):
        dx = x0 + w * fx
        dy = y0 + (hy - y0) * fy + (hy - y0) * 0.5
        sz = 3 + (i % 2) * 2
        draw.polygon([(dx, dy), (dx + sz, dy - 2), (dx + sz + 1, dy + sz), (dx - 1, dy + sz)], fill=(120, 104, 84))
    # warning: seismograph small inset bottom-right corner only
    pts = []
    base_y = y1 - 6
    for xx in range(int(x1 - s*2.2), int(x1 - 4), 5):
        amp = 2 if xx % 20 < 10 else 6
        pts.append((xx, base_y - (amp if (xx // 5) % 2 == 0 else -amp)))
    draw.line(pts, fill=(170, 50, 40), width=1)

def scene_parade(draw, box, params):
    """Giant character balloon floating down a skyscraper canyon, handlers with tethers."""
    x0, y0, x1, y1 = box
    hy = _panel(draw, box, (198, 222, 238), (150, 146, 140), 0.78)
    w = x1 - x0
    s = w / 10
    # skyscraper canyon both sides, dark windows
    for side in (0, 1):
        bx = x0 if side == 0 else x1 - s * 1.9
        for i, bh in enumerate([s*2.6, s*3.4, s*2.9]):
            bw = s * 0.62
            xx = bx + i * bw * 1.06 if side == 0 else bx + (2 - i) * bw * 1.06
            xx = x0 + i * bw * 1.06 if side == 0 else x1 - (i + 1) * bw * 1.06
            draw.rectangle([xx, hy - bh, xx + bw, hy], fill=(96, 100, 108))
            for wy in range(int(hy - bh + 4), int(hy - 4), 7):
                for wxp in range(int(xx + 3), int(xx + bw - 3), 6):
                    if (wxp + wy) % 4 == 0:
                        draw.rectangle([wxp, wy, wxp + 2, wy + 3], fill=(240, 220, 140))
    # giant balloon: round body + beak = cartoon bird, bright orange-red
    bx = x0 + w * 0.5
    by = y0 + (hy - y0) * 0.32
    draw.ellipse([bx - s*1.35, by - s*1.0, bx + s*1.35, by + s*1.0], fill=(232, 90, 48))
    # wing
    draw.ellipse([bx - s*1.2, by - s*0.4, bx - s*0.3, by + s*0.5], fill=(200, 66, 32))
    # face
    draw.ellipse([bx + s*0.2, by - s*0.45, bx + s*0.55, by - s*0.1], fill=(250, 244, 232))
    draw.ellipse([bx + s*0.32, by - s*0.38, bx + s*0.46, by - s*0.24], fill=(30, 30, 30))
    # beak
    draw.polygon([(bx + s*0.55, by - s*0.34), (bx + s*1.05, by - s*0.2), (bx + s*0.55, by - s*0.06)], fill=(250, 190, 60))
    # star balloon beside
    sx2 = x0 + w * 0.16
    sy2 = y0 + (hy - y0) * 0.5
    pts = []
    for i in range(10):
        ang = math.pi / 2 + i * math.pi / 5
        rr = s * 0.5 if i % 2 == 0 else s * 0.22
        pts.append((sx2 + math.cos(ang) * rr, sy2 - math.sin(ang) * rr))
    draw.polygon(pts, fill=(250, 200, 70))
    draw.line([(sx2, sy2 + s*0.5), (sx2 + s*0.2, hy)], fill=(90, 86, 82), width=1)
    # tethers from balloon to handlers
    for dx in (-0.7, 0, 0.7):
        draw.line([(bx + s*dx, by + s*1.0), (bx + s*dx*1.5, hy)], fill=(90, 86, 82), width=1)
    # handlers + crowd rows
    for i in range(14):
        cx = x0 + 6 + i * (w - 12) / 14
        cy = hy - 3
        draw.ellipse([cx - 2, cy - 6, cx + 2, cy - 2], fill=(50 + (i*29) % 70, 48, 54))
        draw.rectangle([cx - 2.5, cy - 2, cx + 2.5, cy + 2], fill=(40 + (i*41) % 60, 44, 50))
    # confetti
    for i in range(22):
        cxx = x0 + (i * 53) % int(w)
        cyy = y0 + (i * 37) % int(hy - y0 - 10)
        col = [(232, 90, 48), (250, 200, 70), (70, 140, 200), (200, 70, 120)][i % 4]
        draw.rectangle([cxx, cyy, cxx + 2, cyy + 2], fill=col)

def scene_school(draw, box, params):
    """Schoolhouse with sign + ambulance racing in, dust behind."""
    x0, y0, x1, y1 = box
    hy = _panel(draw, box, (208, 224, 236), (172, 168, 152), 0.74)
    w = x1 - x0
    s = w / 10
    # schoolhouse left, tall enough to read
    hx = x0 + w * 0.06
    hw = s * 2.9
    hh = (hy - y0) * 0.62
    draw.rectangle([hx, hy - hh, hx + hw, hy], fill=(196, 122, 80))
    draw.polygon([(hx - s*0.18, hy - hh), (hx + hw/2, hy - hh - s*0.75), (hx + hw + s*0.18, hy - hh)], fill=(140, 82, 52))
    # sign above door: white band
    draw.rectangle([hx + hw*0.2, hy - hh - s*0.32, hx + hw*0.8, hy - hh - s*0.02], fill=(240, 236, 226))
    # windows
    wrows = 1 if hh < s * 1.3 else 2
    for r in range(wrows):
        for i in range(3):
            wy = hy - hh + s*0.25 + r * s*0.55
            if wy + s*0.45 < hy - 2:
                draw.rectangle([hx + s*0.25 + i*s*0.9, wy, hx + s*0.7 + i*s*0.9, wy + s*0.42], fill=(170, 210, 230))
    draw.rectangle([hx + hw/2 - s*0.28, hy - s*0.72, hx + hw/2 + s*0.28, hy], fill=(100, 64, 42))
    # ambulance right, bigger
    ax = x0 + w * 0.55
    aw = s * 2.6
    ah = s * 1.05
    draw.rectangle([ax, hy - ah, ax + aw, hy - ah*0.18], fill=(240, 240, 238))
    draw.rectangle([ax + aw, hy - ah*0.78, ax + aw + s*0.5, hy - ah*0.18], fill=(228, 228, 226))
    draw.rectangle([ax + aw + s*0.08, hy - ah*0.68, ax + aw + s*0.4, hy - ah*0.34], fill=(170, 205, 225))
    # red cross
    cxx = ax + aw * 0.5
    cyy = hy - ah * 0.6
    draw.rectangle([cxx - 2, cyy - 7, cxx + 2, cyy + 7], fill=(200, 40, 36))
    draw.rectangle([cxx - 7, cyy - 2, cxx + 7, cyy + 2], fill=(200, 40, 36))
    draw.line([ax, hy - ah*0.42, ax + aw, hy - ah*0.42], fill=(200, 40, 36), width=3)
    # flashing light
    draw.rectangle([ax + s*0.3, hy - ah - 5, ax + s*0.55, hy - ah], fill=(220, 50, 44))
    for ang in (-50, -20, 10):
        rad = math.radians(ang)
        lx = ax + s*0.42 + math.cos(rad) * 7
        ly = hy - ah - 5 + math.sin(rad) * 7
        draw.line([(ax + s*0.42, hy - ah - 5), (lx, ly - 2)], fill=(240, 150, 90), width=1)
    # wheels
    for wx in (ax + s*0.55, ax + aw*0.85):
        draw.ellipse([wx - 4, hy - ah*0.18 - 4, wx + 4, hy - ah*0.18 + 4], fill=(50, 50, 54))
    # dust cloud behind
    draw.ellipse([ax - s*1.1, hy - ah*0.75, ax - s*0.1, hy - ah*0.05], fill=(210, 206, 198))
    draw.ellipse([ax - s*1.5, hy - ah*0.55, ax - s*0.8, hy - ah*0.02], fill=(220, 216, 208))

def scene_parliament2(draw, box, params):
    return scene_parliament(draw, box, params)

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
