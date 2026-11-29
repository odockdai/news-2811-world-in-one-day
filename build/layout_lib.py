"""Shared drawing helpers for the 24 Nov front page. Serif broadsheet, flat vector art."""
from PIL import Image, ImageDraw, ImageFont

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
    """Word-wrap text to width px, return list of lines."""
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

def text_block(draw, xy, text, fnt, fill, width, leading=None, max_lines=None):
    """Draw wrapped text, return the y after the last line."""
    x, y = xy
    leading = leading or int(fnt.size * 1.22)
    lines = wrap(draw, text, fnt, width)
    if max_lines: lines = lines[:max_lines]
    for ln in lines:
        draw.text((x, y), ln, font=fnt, fill=fill)
        y += leading
    return y

# palette (broadsheet cream)
PAPER   = (247, 243, 234)
INK     = (24, 24, 22)
RED     = (164, 32, 32)
BLUE    = (28, 60, 110)
GREEN   = (30, 92, 58)
AMBER   = (176, 118, 22)
PURPLE  = (96, 52, 122)
TEAL    = (22, 102, 108)
GREY    = (96, 96, 92)
CARD    = (255, 253, 247)
LINE    = (190, 184, 170)

BADGE = {
    "CONFIRMED": (30, 92, 58),
    "OFFICIAL":  (28, 60, 110),
    "REPORTED":  (150, 110, 20),
    "CLAIM":     (150, 60, 30),
    "ONGOING":   (96, 52, 122),
}
