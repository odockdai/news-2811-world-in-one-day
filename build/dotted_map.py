"""Dotted world map for the frontpage: a grid of dots inside the continents,
built from coarse equirectangular land polygons. draw_dotted_map returns a
lon/lat -> pixel conversion so story pins land on the right part of the map,
and pin() draws a numbered marker.
"""
from PIL import ImageDraw

# Coarse continent outlines as (lon, lat) polygons, simplified but recognisable
# at small size. lon -180..180, lat 90..-60.
CONTINENTS = {
    "north_america": [
        (-168, 66), (-158, 71), (-140, 70), (-125, 72), (-110, 73), (-95, 72), (-85, 70),
        (-75, 72), (-65, 60), (-55, 52), (-60, 46), (-70, 44), (-75, 38), (-80, 32),
        (-82, 26), (-90, 20), (-97, 16), (-95, 16), (-88, 14), (-83, 9), (-79, 8),
        (-82, 8), (-86, 12), (-92, 15), (-97, 18), (-105, 22), (-110, 24), (-115, 30),
        (-120, 34), (-124, 40), (-125, 48), (-132, 55), (-140, 60), (-152, 60),
        (-160, 58), (-166, 62), (-168, 66)],
    "south_america": [
        (-79, 8), (-72, 11), (-64, 10), (-60, 8), (-52, 4), (-50, 0), (-44, -3), (-38, -6),
        (-35, -9), (-38, -15), (-40, -22), (-48, -27), (-53, -33), (-58, -38), (-62, -41),
        (-65, -45), (-68, -50), (-70, -54), (-72, -52), (-73, -45), (-73, -38), (-71, -30),
        (-70, -20), (-75, -15), (-79, -8), (-81, -4), (-80, 0), (-79, 8)],
    "africa": [
        (-17, 15), (-10, 5), (-5, 5), (0, 6), (8, 4), (9, 0), (12, -5), (13, -12),
        (15, -20), (16, -28), (19, -34), (26, -34), (32, -29), (35, -25), (38, -18),
        (40, -12), (43, -5), (48, -1), (51, 2), (51, 10), (46, 11), (43, 12), (38, 18),
        (35, 22), (32, 31), (27, 32), (20, 33), (11, 34), (5, 37), (-2, 36), (-8, 34),
        (-11, 30), (-14, 25), (-16, 20), (-17, 15)],
    "europe": [
        (-10, 36), (-9, 43), (-2, 44), (-1, 46), (-5, 48), (-1, 50), (2, 51), (8, 54),
        (8, 57), (10, 59), (5, 60), (5, 62), (10, 64), (18, 69), (25, 71), (32, 70),
        (40, 68), (44, 66), (48, 64), (50, 60), (46, 56), (40, 50), (38, 46), (30, 46),
        (28, 44), (23, 40), (19, 40), (15, 38), (12, 44), (8, 44), (3, 43), (0, 40),
        (-2, 37), (-6, 36), (-10, 36)],
    "asia": [
        (32, 31), (35, 30), (38, 29), (43, 28), (48, 29), (50, 26), (55, 25), (58, 23),
        (60, 25), (57, 27), (52, 28), (48, 30), (44, 32), (40, 36), (36, 36), (32, 36),
        (30, 41), (27, 42), (30, 45), (35, 45), (40, 46), (44, 48), (48, 52), (52, 55),
        (58, 56), (65, 55), (70, 58), (75, 62), (80, 68), (90, 70), (100, 72), (110, 73),
        (120, 73), (130, 70), (140, 68), (150, 65), (155, 62), (160, 60), (162, 56),
        (158, 52), (150, 50), (142, 46), (135, 44), (128, 42), (122, 40), (118, 36),
        (115, 30), (110, 22), (106, 16), (103, 10), (100, 6), (97, 8), (95, 14),
        (92, 18), (88, 22), (85, 24), (80, 28), (75, 25), (70, 22), (66, 20),
        (62, 22), (58, 24), (55, 26), (52, 28), (48, 30), (44, 30), (40, 32),
        (36, 33), (32, 31)],
    "southeast_asia": [
        (95, 14), (97, 8), (100, 6), (103, 2), (104, -2), (106, -5), (110, -6),
        (114, -7), (118, -8), (120, -9), (118, -4), (115, 0), (112, 2), (108, 4),
        (104, 6), (100, 8), (97, 12), (95, 14)],
    "australia": [
        (113, -22), (114, -28), (115, -33), (118, -35), (124, -33), (129, -32),
        (132, -32), (135, -35), (138, -35), (140, -38), (145, -38), (148, -37),
        (150, -34), (152, -30), (153, -26), (150, -22), (146, -19), (142, -15),
        (142, -11), (137, -12), (135, -15), (132, -15), (130, -13), (126, -14),
        (122, -17), (118, -20), (113, -22)],
    "japan": [
        (130, 32), (132, 34), (135, 35), (138, 37), (140, 39), (141, 42), (143, 44),
        (145, 44), (142, 45), (140, 42), (138, 39), (135, 36), (132, 34), (130, 32)],
    "uk": [
        (-5, 50), (-3, 53), (-2, 56), (-4, 58), (-2, 58), (0, 56), (1, 53), (0, 51), (-5, 50)],
    "newzealand": [
        (167, -45), (170, -42), (173, -40), (175, -38), (177, -37), (178, -38),
        (175, -41), (172, -43), (169, -46), (167, -45)],
}


def draw_dotted_map(draw, box, dot_col=(160, 168, 160), spacing=None, radius=None):
    """Draw the continents as a grid of dots inside box = (x0, y0, x1, y1).
    Returns lonlat(lon, lat) -> (x, y) for pin placement.
    """
    x0, y0, x1, y1 = box
    w = x1 - x0
    h = y1 - y0
    spacing = spacing or max(4, int(w / 52))
    radius = radius or max(1, spacing // 4)

    lon_min, lon_max = -170, 180
    lat_min, lat_max = -55, 78

    def lonlat(lon, lat):
        x = x0 + (lon - lon_min) / (lon_max - lon_min) * w
        y = y0 + (lat_max - lat) / (lat_max - lat_min) * h
        return (x, y)

    # rasterise the polygons into a small mask, then dot the cells inside it
    mw = max(60, int(w / spacing))
    mh = max(30, int(h / spacing))
    mask = ImageDraw.Draw(_mask_img := __import__("PIL.Image", fromlist=["Image"]).new("L", (mw, mh), 0))
    for poly in CONTINENTS.values():
        pts = [((lon - lon_min) / (lon_max - lon_min) * mw,
                (lat_max - lat) / (lat_max - lat_min) * mh) for lon, lat in poly]
        mask.polygon(pts, fill=255)
    px = _mask_img.load()

    yy = y0 + spacing / 2
    row = 0
    while yy < y1:
        xx = x0 + spacing / 2 + (spacing / 2 if row % 2 else 0)
        while xx < x1:
            mx = int((xx - x0) / w * mw)
            my = int((yy - y0) / h * mh)
            if 0 <= mx < mw and 0 <= my < mh and px[mx, my]:
                draw.ellipse([xx - radius, yy - radius, xx + radius, yy + radius], fill=dot_col)
            xx += spacing
        yy += spacing
        row += 1
    return lonlat


def pin(draw, xy, num, col=(178, 52, 46), rr=7):
    """Numbered circle pin at xy."""
    x, y = xy
    draw.ellipse([x - rr, y - rr, x + rr, y + rr], fill=col, outline=(252, 250, 244), width=1)
    from PIL import ImageFont
    f = ImageFont.truetype("/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf", 9)
    t = str(num)
    tw = draw.textlength(t, font=f)
    draw.text((x - tw / 2, y - 5), t, font=f, fill=(255, 255, 255))
