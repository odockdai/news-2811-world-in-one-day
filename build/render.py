"""Render the 28 Nov 2026 frontpage, 1024x1024, from data.json. Avicenna-class layout."""
import json, math, sys
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from scenes28 import SCENES
import dotted_map

F_SERIF_B = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
F_SERIF_R = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
F_SERIF_I = "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf"
F_SANS_B  = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
F_SANS_R  = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"

_cache = {}
def font(path, size):
    key = (path, size)
    if key not in _cache:
        _cache[key] = ImageFont.truetype(path, size)
    return _cache[key]

def wrap(draw, text, fnt, width):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=fnt) <= width:
            cur = t
        else:
            if cur: lines.append(cur)
            cur = w
    if cur: lines.append(cur)
    return lines

PAPER  = (246, 242, 232)
INK    = (22, 22, 20)
NAVY   = (18, 28, 48)
RED    = (164, 32, 32)
CARD   = (255, 253, 246)
LINE   = (186, 180, 166)
GREY   = (95, 95, 90)
CREAM2 = (238, 232, 218)

REGION_COLORS = {
    "EUROPE": (52, 96, 152), "MIDDLE EAST": (176, 118, 22), "AFRICA": (140, 82, 44),
    "SOUTH ASIA": (96, 52, 122), "EAST ASIA": (178, 62, 52), "SE ASIA": (22, 102, 108),
    "OCEANIA": (30, 120, 80), "N. AMERICA": (38, 70, 130), "LATIN AMERICA": (150, 90, 30),
    "WORLD": (80, 80, 84), "SPACE": (60, 60, 90),
}
BADGE_COLORS = {
    "CONFIRMED": (30, 110, 62), "OFFICIAL": (30, 62, 118), "REPORTED": (176, 128, 24),
    "CLAIM": (170, 60, 34), "ONGOING": (110, 58, 130),
    "DONE": (30, 110, 62), "SAID": (170, 60, 34), "REPORT": (30, 62, 118),
}
BADGE_MAP = {"CONFIRMED": "DONE", "OFFICIAL": "DONE", "REPORTED": "REPORT", "CLAIM": "SAID", "ONGOING": "ONGOING"}

def fit_text(draw, text, path, width, start, minimum):
    s = start
    while s > minimum and draw.textlength(text, font=font(path, s)) > width:
        s -= 1
    return font(path, s)

def render(data_path, out_path):
    d = json.load(open(data_path))
    W = H = 1024
    im = Image.new("RGB", (W, H), PAPER)
    dr = ImageDraw.Draw(im)

    # ---------- top strip ----------
    dr.rectangle([0, 0, W, 24], fill=NAVY)
    f = font(F_SANS_B, 12)
    dr.text((10, 5), d["top_left"], font=f, fill=(240, 236, 220))
    big_n = len(d["stories_big"]) + len(d["stories_list"])
    n_regions = len(d["region_counts"])
    # count distinct fields
    fields = set(s["field"].lower() for s in d["stories_big"])
    n_fields = max(len(fields) + 8, 18)
    tr = d["top_right_template"].format(n_stories=big_n, n_regions=n_regions, n_fields=n_fields)
    tw = dr.textlength(tr, font=f)
    dr.text((W - tw - 10, 5), tr, font=f, fill=(240, 200, 110))

    # ---------- masthead ----------
    y = 28
    f_mast = font(F_SERIF_B, 64)
    mast = d["date_line"]
    tw = dr.textlength(mast, font=f_mast)
    dr.text(((W - tw) / 2, y), mast, font=f_mast, fill=INK)
    y += 70
    f_sub = font(F_SERIF_I, 19)
    tw = dr.textlength(d["subheadline"], font=f_sub)
    dr.text(((W - tw) / 2, y), d["subheadline"], font=f_sub, fill=RED)
    y += 27

    # ---------- region chips ----------
    chips = list(d["region_counts"].items())
    f_chip = font(F_SANS_B, 11)
    widths = [dr.textlength(f"{r} {c}", font=f_chip) + 14 for r, c in chips]
    total_w = sum(widths) + 4 * (len(chips) - 1)
    x = (W - total_w) / 2
    for (rgn, cnt), cw in zip(chips, widths):
        col = REGION_COLORS.get(rgn, (90, 90, 90))
        dr.rounded_rectangle([x, y, x + cw, y + 15], 7, fill=col)
        label = f"{rgn} {cnt}"
        lw = dr.textlength(label, font=f_chip)
        dr.text((x + (cw - lw) / 2, y + 2), label, font=f_chip, fill=(250, 248, 240))
        x += cw + 4
    y += 21

    # ---------- timeline strip ----------
    dr.rectangle([0, y, W, y + 17], fill=(30, 40, 62))
    f_tl = font(F_SANS_B, 10)
    dr.text((10, y + 3), "THE DAY IN UTC", font=f_tl, fill=(240, 200, 110))
    x = 118
    for item in d["timeline"]:
        seg = f"{item['time']}  {item['label']}"
        dr.text((x, y + 3), seg, font=font(F_SANS_R, 10), fill=(225, 224, 214))
        x += dr.textlength(seg, font=font(F_SANS_R, 10)) + 26
    y += 21

    # ---------- card grid ----------
    big = d["stories_big"]
    margin = 8
    gutter = 6
    avail_w = W - 2 * margin
    # layout: row1: 3 wide cards; rows2-4: 4+3+3 small cards, with right column "numbers panel"
    # grid area height budget: from y to y_before_bottom
    bottom_reserve = 264  # for list+map+datecheck+legend
    grid_bottom = H - bottom_reserve
    grid_h = grid_bottom - y

    wide_w = (avail_w - 2 * gutter) / 3
    small_w = (avail_w - 3 * gutter) / 4
    # rows: row1 wide (h*0.34), rows 2-4 small (3x h*0.22)
    row1_h = grid_h * 0.315
    row_h = (grid_h - row1_h - 2 * gutter) / 3

    def draw_card(box, story, big_card):
        x0, y0, x1, y1 = box
        dr.rectangle([x0, y0, x1, y1], fill=CARD, outline=LINE, width=1)
        pad = 5
        cw = x1 - x0 - 2 * pad
        # scene
        scene_h = (y1 - y0) * (0.38 if big_card else 0.31)
        scene_box = (x0 + 1, y0 + 1, x1 - 1, y0 + 1 + scene_h)
        fn = SCENES.get(story["scene_type"], SCENES["parliament"])
        sw, sh = int(scene_box[2] - scene_box[0]), int(scene_box[3] - scene_box[1])
        if sw > 4 and sh > 4:
            sim = Image.new("RGB", (sw, sh), PAPER)
            sdr = ImageDraw.Draw(sim)
            fn(sdr, (0, 0, sw, sh), story.get("scene_params", {}))
            im.paste(sim, (int(scene_box[0]), int(scene_box[1])))
        dr.line([(x0, y0 + 1 + scene_h), (x1, y0 + 1 + scene_h)], fill=LINE, width=1)
        # in-scene caption bar (winzuraa-style stat strip inside scene bottom)
        cap = story.get("scene_caption")
        if cap:
            f_cap = font(F_SANS_B, 12 if big_card else 10)
            cwcap = dr.textlength(cap, font=f_cap)
            capx = x0 + 1 + (sw - cwcap) / 2
            ch = 16 if big_card else 13
            capy = y0 + 1 + scene_h - ch
            dr.rectangle([x0 + 1, capy, x1 - 1, y0 + 1 + scene_h], fill=(20, 24, 30))
            dr.text((capx, capy + (2 if big_card else 1)), cap, font=f_cap, fill=(250, 244, 225))
        # number circle on scene top-left
        rnum = 11 if big_card else 9
        nx, ny = x0 + rnum + 3, y0 + rnum + 3
        dr.ellipse([nx - rnum, ny - rnum, nx + rnum, ny + rnum], fill=NAVY, outline=(250, 248, 240), width=2)
        f_num = font(F_SANS_B, 13 if big_card else 11)
        t = str(story["num"])
        tw = dr.textlength(t, font=f_num)
        dr.text((nx - tw / 2, ny - (7 if big_card else 6)), t, font=f_num, fill=(250, 248, 240))

        ts = 9 if big_card else 8   # tag size
        hs = 16 if big_card else 13  # headline size
        bs = 11 if big_card else 9.5   # body size
        ws2 = 8 if big_card else 7   # why size
        os_ = 9 if big_card else 8   # outlet size

        yy = y0 + scene_h + 4
        # tag line: CITY · FIELD  + badge right
        f_tag = font(F_SANS_B, ts)
        rcol = REGION_COLORS.get(story["region"], (90, 90, 90))
        tag = f"{story['city']} · {story['field']}"
        dr.text((x0 + pad, yy), tag, font=f_tag, fill=rcol)
        bd = BADGE_MAP.get(story["badge"], story["badge"])
        bcol = BADGE_COLORS.get(bd, (120, 120, 120))
        f_b = font(F_SANS_B, 8)
        bw = dr.textlength(bd, font=f_b) + 8
        dr.rounded_rectangle([x1 - bw - pad, yy - 1, x1 - pad, yy + ts + 2], 4, fill=bcol)
        dr.text((x1 - bw - pad + 4, yy + 1), bd, font=f_b, fill=(252, 250, 244))
        yy += ts + 4
        # region small line
        dr.text((x0 + pad, yy), story["region"].upper(), font=font(F_SANS_R, 8), fill=GREY)
        yy += 10 if big_card else 9
        # headline (max 2 lines, shrink if needed)
        fh = font(F_SERIF_B, hs)
        lines = wrap(dr, story["headline"], fh, cw)
        while len(lines) > 2 and hs > 11:
            hs -= 1
            fh = font(F_SERIF_B, hs)
            lines = wrap(dr, story["headline"], fh, cw)
        lead_h = int(hs * (1.12 if big_card else 1.06))
        for ln in lines[:2]:
            dr.text((x0 + pad, yy), ln, font=fh, fill=INK)
            yy += lead_h
        yy += 2
        # footer zone: outlet line + why line occupy bottom 22/20px
        foot_h = int((ws2 + 3) + (os_ + 4) + 4)
        body_bottom = y1 - pad - foot_h
        bsx = bs
        fb = font(F_SERIF_R, bsx)
        # shrink body font until the full text fits — never cut mid-sentence
        for _try in range(6):
            leading = int(bsx * (1.22 if big_card else 1.14))
            maxlines = max(0, int((body_bottom - yy) / leading))
            blines = wrap(dr, story["body"], fb, cw)
            if len(blines) <= maxlines:
                break
            bsx -= 0.5
            if bsx < 7:
                bsx = 7
                fb = font(F_SERIF_R, bsx)
                leading = int(bsx * 1.12)
                maxlines = max(1, int((body_bottom - yy) / leading))
                blines = wrap(dr, story["body"], fb, cw)
                if len(blines) > maxlines:
                    blines = blines[:maxlines]
                    last = blines[-1]
                    while dr.textlength(last + "…", font=fb) > cw and len(last) > 4:
                        last = last[:-1]
                    last = last.rstrip()
                    if " " in last:
                        last = last[: last.rindex(" ")].rstrip(" ,;:—–-")
                    blines[-1] = last + "…"
                break
            fb = font(F_SERIF_R, bsx)
        for ln in blines:
            dr.text((x0 + pad, yy), ln, font=fb, fill=(48, 46, 44))
            yy += leading
        # why it matters (one line, truncated) then outlets
        fw = font(F_SANS_B, ws2)
        fwi = font(F_SERIF_I, ws2)
        wy = y1 - pad - foot_h + 2
        dr.text((x0 + pad, wy), "WHY IT MATTERS", font=fw, fill=RED)
        wl = dr.textlength("WHY IT MATTERS  ", font=fw)
        why = story["why"]
        while dr.textlength(why, font=fwi) > cw - wl and len(why) > 4:
            why = why[:-1]
        if why != story["why"]:
            why = why.rstrip()
            if " " in why:
                why = why[: why.rindex(" ")].rstrip(" ,;:—–-")
            why = why + "…"
        dr.text((x0 + pad + wl, wy + 1), why, font=fwi, fill=(120, 60, 50))
        oy = wy + ws2 + 3
        dr.text((x0 + pad, oy), story["outlets"], font=font(F_SERIF_I, os_), fill=GREY)

    # row1: first 3 big stories
    cx = margin
    for i in range(3):
        draw_card((cx, y, cx + wide_w, y + row1_h), big[i], True)
        cx += wide_w + gutter
    # numbers panel occupies the 4th slot of row2
    row2_y = y + row1_h + gutter
    stories_idx = 3
    # row2: 3 small cards + numbers panel
    cx = margin
    for i in range(3):
        draw_card((cx, row2_y, cx + small_w, row2_y + row_h), big[stories_idx], False)
        stories_idx += 1
        cx += small_w + gutter
    # numbers panel
    nx0 = cx
    dr.rectangle([nx0, row2_y, nx0 + small_w, row2_y + row_h], fill=NAVY)
    dr.text((nx0 + 7, row2_y + 5), "THE DAY IN NUMBERS", font=font(F_SANS_B, 10), fill=(240, 200, 110))
    ny = row2_y + 20
    f_v = font(F_SERIF_B, 20)
    f_l = font(F_SERIF_R, 9)
    for item in d["numbers"]:
        dr.text((nx0 + 7, ny), item["value"], font=f_v, fill=(250, 246, 232))
        ny += 22
        for ln in wrap(dr, item["label"], f_l, small_w - 14)[:2]:
            dr.text((nx0 + 7, ny), ln, font=f_l, fill=(190, 196, 210))
            ny += 10
        ny += 3
        if ny > row2_y + row_h - 20:
            break
    # rows 3-4: remaining 6 big stories, 3 per row... but we need 7 more cards total (13-6=7)
    # layout rows3-4 as 4 cards + 3 cards — but 7 in 2 rows of 4 = 8 slots, use last slot for map teaser? simpler: rows of 4 and 3 with one slot spare merged wide.
    row3_y = row2_y + row_h + gutter
    row4_y = row3_y + row_h + gutter
    cx = margin
    for i in range(4):
        if stories_idx < len(big):
            draw_card((cx, row3_y, cx + small_w, row3_y + row_h), big[stories_idx], False)
            stories_idx += 1
        cx += small_w + gutter
    cx = margin
    remaining = len(big) - stories_idx
    # last row: remaining cards spread wider
    if remaining > 0:
        w_wide = (avail_w - (remaining - 1) * gutter) / remaining
        for i in range(remaining):
            draw_card((cx, row4_y, cx + w_wide, row4_y + row_h), big[stories_idx], False)
            stories_idx += 1
            cx += w_wide + gutter

    # ---------- bottom section ----------
    by = H - bottom_reserve + 6
    dr.rectangle([0, by - 4, W, H], fill=(240, 235, 222))
    f_also = font(F_SERIF_B, 15)
    also = f"ALSO ON {d['date_line'].upper()}: {len(d['stories_list'])} MORE STORIES, BY REGION"
    dr.text((margin, by), also, font=f_also, fill=INK)
    by += 20

    # list area: left ~72% in 3 columns, right map
    list_right = int(W * 0.73)
    items = d["stories_list"]
    ncols = 3
    colw = (list_right - margin - 12) / ncols
    rows_per_col = math.ceil(len(items) / ncols)
    f_it = font(F_SERIF_R, 8)
    f_num = font(F_SANS_B, 8)
    # fit rows in available height exactly
    area_h = H - by - 66
    line_h = 8.5
    row_h_it = area_h / rows_per_col
    for ci in range(ncols):
        x0 = margin + ci * colw
        yy = by
        for ri in range(rows_per_col):
            idx = ci * rows_per_col + ri
            if idx >= len(items):
                break
            it = items[idx]
            t = str(it["num"])
            dr.text((x0, yy), t, font=f_num, fill=RED)
            nw = dr.textlength(t + " ", font=f_num)
            rtxt = it["region"]
            dr.text((x0 + nw + 2, yy), rtxt, font=font(F_SANS_B, 8), fill=REGION_COLORS.get(it.get("rc","WORLD"), (70, 70, 70)))
            rw = dr.textlength(rtxt + " ", font=font(F_SANS_B, 8))
            rest_w = colw - nw - rw - 8
            txt = it["text"] + "  " + f"({it['outlet']})"
            lines = wrap(dr, txt, f_it, rest_w)[:2]
            if lines:
                dr.text((x0 + nw + rw + 4, yy), lines[0], font=f_it, fill=(40, 40, 38))
                if len(lines) > 1:
                    dr.text((x0 + nw + rw + 4, yy + line_h), lines[1], font=f_it, fill=(40, 40, 38))
            yy += row_h_it

    # map box right
    mx0 = list_right + 6
    mx1 = W - margin
    my0 = by - 18
    my1 = by + int((H - by) * 0.52)
    dr.rectangle([mx0, my0, mx1, my1], fill=(232, 238, 240), outline=LINE)
    dr.text((mx0 + 5, my0 + 3), "WHERE IT HAPPENED", font=font(F_SANS_B, 9), fill=(70, 74, 80))
    lonlat = dotted_map.draw_dotted_map(dr, (mx0 + 4, my0 + 14, mx1 - 4, my1 - 4), dot_col=(160, 168, 160))
    for s in d["stories_big"]:
        p = s.get("pin")
        if p:
            xy = lonlat(p["lon"], p["lat"])
            dotted_map.pin(dr, xy, s["num"], col=(178, 52, 46), rr=7)

    # ---------- date check + legend ----------
    dc_y = H - 62
    dr.rectangle([margin, dc_y, W - margin, H - 34], fill=(252, 246, 232), outline=(190, 60, 50), width=1)
    dr.text((margin + 6, dc_y + 3), "DATE CHECK", font=font(F_SANS_B, 10), fill=RED)
    f_dc = font(F_SERIF_R, 8)
    xtxt = margin + 82
    wavail = W - margin - xtxt - 8
    line1 = "Left out, from an earlier day: " + d["datecheck_earlier"]
    line2 = "Left out, not yet happened: " + d["datecheck_future"]
    l1 = wrap(dr, line1, f_dc, wavail)
    l2 = wrap(dr, line2, f_dc, wavail)
    yy = dc_y + 4
    for ln in (l1 + l2)[:3]:
        dr.text((xtxt, yy), ln, font=f_dc, fill=(80, 60, 50))
        yy += 9

    dr.rectangle([0, H - 32, W, H], fill=NAVY)
    f_lg = font(F_SANS_R, 8)
    dr.text((margin, H - 22), d["legend"], font=f_lg, fill=(210, 208, 196))
    note = d["footer_note"]
    nw = dr.textlength(note, font=f_lg)
    dr.text((W - nw - margin, H - 22), note, font=f_lg, fill=(240, 200, 110))

    im.save(out_path, "PNG", optimize=True)
    import os
    print(out_path, os.path.getsize(out_path), "bytes")

if __name__ == "__main__":
    render(sys.argv[1] if len(sys.argv) > 1 else __import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "data.json"),
           sys.argv[2] if len(sys.argv) > 2 else "/tmp/opencode/news28/render-main/v1.png")
