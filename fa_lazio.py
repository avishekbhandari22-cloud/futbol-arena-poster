"""Futbol Arena match result + top-10 table, built to match Amisha's "Lazio 2-1 Roma" standard (Dec 21 2026).

Her example: a bright stadium at night (crowd, floodlights, pitch), the league logo top centre on a glowing white
badge with flag ribbons, big club crests either side of a chrome score, a silver FULL-TIME bar, club names on
brush-stroke banners in the club's colour, scorers with minutes, a bold "LEAGUE — LEAGUE TABLE" bar and a glossy
top-10 table (# / TEAM / P / GD / PTS) with crests, yellow points and the leader's row lit up. Vivid colours.

render(lg, m, rows, fetch, mw) -> RGB 2160x2700 (layout 1080x1350, drawn at 2x)
  m: home, away, hs, as_, hid, aid, hlogo, alogo, hcol, acol, hgoals, agoals
  rows: pos, team, tid, logo, mp, gd, pts
"""
import math, random
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageEnhance
import fa_result_card as RC
from fa_result_card import s, BC, IN, PO, grad, lum, chrome_text, paste_logo, D, W, H, WHITE

LEAGUE = dict(RC.LEAGUE)
# league colours: sky (top), deep (bottom of the bowl), glow, lead row, table rows, accent and flag
PAL = {
    "ita.1": dict(sky=(4, 22, 92), deep=(2, 10, 48), glow=(70, 150, 255), lead=((40, 110, 245), (20, 70, 200)),
                  row=(10, 28, 84), row2=(7, 20, 66), panel=(6, 18, 60), edge=(110, 170, 255), head=(14, 40, 110),
                  flag=[(0, 146, 70), (255, 255, 255), (206, 43, 55)]),
    "eng.1": dict(sky=(46, 6, 92), deep=(18, 2, 44), glow=(190, 90, 255), lead=((150, 50, 240), (100, 20, 190)),
                  row=(40, 10, 80), row2=(30, 7, 64), panel=(24, 6, 52), edge=(200, 130, 255), head=(66, 16, 120),
                  flag=[(255, 255, 255), (206, 17, 36), (255, 255, 255)]),
    "esp.1": dict(sky=(92, 8, 26), deep=(40, 2, 12), glow=(255, 110, 70), lead=((235, 50, 60), (180, 20, 40)),
                  row=(74, 10, 22), row2=(58, 7, 17), panel=(46, 6, 14), edge=(255, 140, 120), head=(120, 14, 30),
                  flag=[(198, 11, 30), (255, 196, 0), (198, 11, 30)]),
    "ger.1": dict(sky=(88, 6, 14), deep=(30, 2, 6), glow=(255, 70, 70), lead=((230, 30, 45), (170, 10, 25)),
                  row=(66, 10, 16), row2=(52, 7, 12), panel=(40, 5, 10), edge=(255, 120, 120), head=(110, 12, 22),
                  flag=[(30, 30, 30), (221, 0, 0), (255, 206, 0)]),
    "tur.1": dict(sky=(110, 30, 0), deep=(40, 10, 0), glow=(255, 140, 30), lead=((245, 120, 20), (200, 80, 10)),
                  row=(60, 24, 8), row2=(48, 18, 6), panel=(36, 14, 6), edge=(255, 170, 90), head=(100, 40, 10),
                  flag=[(227, 10, 23), (255, 255, 255), (227, 10, 23)]),
    "fra.1": dict(sky=(8, 26, 96), deep=(2, 10, 44), glow=(80, 140, 255), lead=((50, 110, 245), (25, 70, 200)),
                  row=(12, 28, 84), row2=(8, 20, 66), panel=(6, 18, 58), edge=(120, 170, 255), head=(16, 40, 110),
                  flag=[(0, 35, 149), (255, 255, 255), (237, 41, 57)]),
    "ksa.1": dict(sky=(4, 70, 40), deep=(0, 26, 14), glow=(60, 220, 140), lead=((20, 170, 90), (10, 120, 60)),
                  row=(8, 52, 30), row2=(6, 40, 23), panel=(4, 32, 18), edge=(120, 240, 170), head=(10, 80, 44),
                  flag=[(0, 108, 53), (255, 255, 255), (0, 108, 53)]),
}
LEAGUE.setdefault("fra.1", dict(name="LIGUE 1", full="LIGUE 1", emblem=9))
LEAGUE.setdefault("ksa.1", dict(name="SAUDI PRO LEAGUE", full="ROSHN SAUDI LEAGUE", emblem=2488))
PTS = (255, 226, 0)


# ------------------------------------------------------------------ stadium background
def stadium(lg, pal):
    Wp, Hp = s(W), s(H)
    rnd = random.Random(11)
    im = Image.new("RGB", (Wp, Hp)); d = ImageDraw.Draw(im)
    for y in range(Hp):
        t = y / Hp
        d.line([(0, y), (Wp, y)], fill=grad(pal["sky"], pal["deep"], min(1, t * 1.25)))
    # stands: smooth curved tiers, softly lit (no speckles), like a blurred stadium photo
    st = Image.new("RGB", (Wp // 2, Hp // 2), (0, 0, 0)); sd = ImageDraw.Draw(st)
    def arc(y, x):
        return y + 38 * math.sin(math.pi * x / W)
    for y0, y1, k in ((70, 330, .55), (340, 640, .42), (650, 1000, .30)):
        for yy in range(int(y0), int(y1), 2):
            t_ = (yy - y0) / (y1 - y0)
            c = tuple(int(v * k * (.55 + .45 * math.sin(math.pi * t_))) for v in pal["glow"])
            sd.line([(s(x) // 2, s(arc(yy, x)) // 2) for x in range(-20, W + 40, 20)], fill=c, width=2)
        sd.line([(s(x) // 2, s(arc(y1, x)) // 2) for x in range(-20, W + 40, 20)], fill=tuple(int(v * .8) for v in pal["glow"]), width=3)
    st = st.filter(ImageFilter.GaussianBlur(s(7) // 2)).resize((Wp, Hp), Image.BICUBIC)
    im = ImageChops.add(im, st)
    # a few large, very soft bokeh lights in the stands
    bk = Image.new("RGB", (Wp // 4, Hp // 4), (0, 0, 0)); bd = ImageDraw.Draw(bk)
    for _ in range(14):
        x = rnd.uniform(0, W); y = rnd.uniform(90, 560); r = rnd.uniform(8, 18)
        c = tuple(int(v * rnd.uniform(.08, .18)) for v in (230, 236, 255))
        bd.ellipse([s(x - r) // 4, s(y - r) // 4, s(x + r) // 4, s(y + r) // 4], fill=c)
    im = ImageChops.add(im, bk.filter(ImageFilter.GaussianBlur(s(6) // 4)).resize((Wp, Hp), Image.BICUBIC))
    # crowd texture in the stands: heavily blurred, low contrast (reads as a crowd, not as glitter)
    nz = Image.effect_noise((Wp // 6, Hp // 6), 60).filter(ImageFilter.GaussianBlur(.9)).resize((Wp, Hp), Image.BICUBIC)
    nz = nz.point(lambda v: max(0, v - 120) // 5)
    sm = Image.new("L", (Wp, Hp), 0); smd = ImageDraw.Draw(sm)
    for y in range(80, 1000, 2):
        smd.line([(0, s(y)), (Wp, s(y))], fill=int(255 * min(1, (y - 80) / 120) * max(0, min(1, (1000 - y) / 300))), width=s(2))
    nz = ImageChops.multiply(nz, sm)
    im = ImageChops.add(im, Image.merge("RGB", (nz, nz, nz)))
    # floodlight banks + glow + rays
    fl = Image.new("RGB", (Wp, Hp), (0, 0, 0)); fd = ImageDraw.Draw(fl)
    banks = ((70, 70), (210, 34), (870, 34), (1010, 70), (540, 10))
    for bx, by in banks:
        for i in range(5):
            for j in range(3):
                x, y = bx + (i - 2) * 15, by + j * 13
                fd.ellipse([s(x - 5.5), s(y - 5.5), s(x + 5.5), s(y + 5.5)], fill=(255, 255, 255))
    glow = fl.filter(ImageFilter.GaussianBlur(s(30)))
    im = ImageChops.add(im, ImageChops.add(glow, ImageChops.add(glow, glow)))
    im = ImageChops.add(im, fl.filter(ImageFilter.GaussianBlur(s(1.4))))
    ry = Image.new("RGB", (Wp, Hp), (0, 0, 0)); rd = ImageDraw.Draw(ry)
    for bx, by in banks[:4]:
        for k in range(5):
            a = math.radians(rnd.uniform(-70, 70) + (180 if by > 2000 else 0))
            L = 1300
            a2 = a + math.radians(2.2)
            rd.polygon([(s(bx), s(by)), (s(bx + L * math.sin(a)), s(by + L * math.cos(a))), (s(bx + L * math.sin(a2)), s(by + L * math.cos(a2)))],
                       fill=tuple(int(c * .10) for c in (220, 230, 255)))
    im = ImageChops.add(im, ry.filter(ImageFilter.GaussianBlur(s(10))))
    # big soft league-colour glow behind the score
    gl = Image.new("RGB", (Wp // 4, Hp // 4), (0, 0, 0)); gd = ImageDraw.Draw(gl)
    gd.ellipse([s(140) // 4, s(40) // 4, s(940) // 4, s(520) // 4], fill=tuple(int(c * .45) for c in pal["glow"]))
    im = ImageChops.add(im, gl.filter(ImageFilter.GaussianBlur(s(60) // 4)).resize((Wp, Hp), Image.BICUBIC))
    # pitch with mowing stripes in perspective, lit from the top
    pt = Image.new("RGB", (Wp, Hp), (0, 0, 0)); pd = ImageDraw.Draw(pt)
    top = 1215
    for y in range(top, H):
        k = (y - top) / (H - top)
        n = 12
        for i in range(n):
            xa = 540 + (i - n / 2) * (90 + 120 * k)
            xb = xa + (90 + 120 * k)
            g = (24, int(120 + 70 * k), 40) if i % 2 == 0 else (18, int(98 + 60 * k), 32)
            pd.line([(s(xa), s(y)), (s(xb), s(y))], fill=g)
    mk = Image.new("L", (Wp, Hp), 0); md = ImageDraw.Draw(mk)
    for y in range(top, H):
        md.line([(0, s(y)), (Wp, s(y))], fill=int(255 * min(1, (y - top) / 50)))
    im = Image.composite(pt, im, mk)
    return im.convert("RGBA")


def ribbons(im, pal, y, side_w=330, up=True):
    """Flag ribbons sweeping out from the centre (top) or along the bottom."""
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    cols = pal["flag"]
    for sgn in (-1, 1):
        for i, c in enumerate(cols):
            pts = []
            for k in range(0, 41):
                t = k / 40
                x = 540 + sgn * (70 + t * side_w)
                yy = y + i * 9 + (-1 if up else 1) * 46 * t * t - 6 * math.sin(t * math.pi)
                pts.append((s(x), s(yy)))
            for k in range(40, -1, -1):
                t = k / 40
                x = 540 + sgn * (70 + t * side_w)
                yy = y + (i + 1) * 9 + (-1 if up else 1) * 46 * t * t - 6 * math.sin(t * math.pi) - 2 * t
                pts.append((s(x), s(yy)))
            ld.polygon(pts, fill=c + (int(235 - 120 * 0),))
    # fade the tips
    m = Image.new("L", im.size, 0); md = ImageDraw.Draw(m)
    for x in range(0, s(W), 4):
        dist = abs(x / 2 - 540)
        md.line([(x, 0), (x, im.size[1])], fill=int(255 * max(0, min(1, (420 - dist) / 160))), width=4)
    lay.putalpha(ImageChops.multiply(lay.split()[3], m))
    im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(s(.8))))


def bottom_flag(im, pal):
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    for i, c in enumerate(pal["flag"]):
        pts = [(s(x), s(1306 + 13 * i - 40 * math.sin(math.pi * x / W) + .03 * x)) for x in range(0, W + 21, 20)]
        pts += [(s(x), s(1306 + 13 * (i + 1) - 40 * math.sin(math.pi * x / W) + .03 * x)) for x in range(W + 20, -1, -20)]
        ld.polygon(pts, fill=c + (240,))
    im.alpha_composite(lay)


def _sat(c):
    mx, mn = max(c), min(c)
    return 0 if mx == 0 else (mx - mn) / mx


def _ok(c):
    return c is not None and _sat(c) >= .38 and 45 <= lum(c) <= 165


def _crest_colour(img):
    """Most common strong colour in a crest (ignores white, black, grey and see-through pixels)."""
    if img is None:
        return None
    sm = img.convert("RGBA").resize((64, 64))
    bins = {}
    for r, g, b_, a in sm.getdata():
        if a < 200:
            continue
        c = (r, g, b_)
        if _sat(c) < .45 or max(c) < 70:
            continue
        k = (r // 32, g // 32, b_ // 32)
        e = bins.setdefault(k, [0, 0, 0, 0]); e[0] += r; e[1] += g; e[2] += b_; e[3] += 1
    if not bins:
        return None
    e = max(bins.values(), key=lambda v: v[3])
    if e[3] < 40:
        return None
    return tuple(int(v / e[3]) for v in e[:3])


CLUB_BANNER = {  # clubs whose own colours are white/grey or misleading in the data: the colour fans know them by
    "Real Madrid": (28, 44, 120), "Beşiktaş": (24, 26, 32), "Besiktas": (24, 26, 32), "Juventus": (24, 26, 32),
    "Newcastle": (24, 26, 32), "Tottenham": (20, 30, 80), "Fulham": (24, 26, 32), "Valencia": (24, 26, 32),
    "Udinese": (24, 26, 32), "Eintracht Frankfurt": (24, 26, 32), "Frankfurt": (24, 26, 32),
}


def _hue(c):
    import colorsys
    return colorsys.rgb_to_hsv(*(v / 255 for v in c))[0] * 360


def separate_from_background(c, pal):
    """If the banner is the same hue as the background, deepen it so it still stands apart."""
    bg = pal["lead"][0]
    if _sat(c) < .35 or _sat(bg) < .35:
        return c
    d = abs(_hue(c) - _hue(bg)); d = min(d, 360 - d)
    return grad(c, (0, 0, 0), .5) if d < 28 else c


def banner_colour(col, col2, crest):
    """A strong, mid-dark colour for the name banner so pure white text always reads: the club colour if it is
    strong; near-black clubs keep a glossy black; otherwise the alternate colour or the crest's main colour."""
    if col is not None and lum(col) < 45:
        return (26, 28, 36)
    for c in (col, col2, _crest_colour(crest)):
        if c is None:
            continue
        if _ok(c):
            return c
        if _sat(c) >= .38 and lum(c) > 165:   # strong but light: darken it
            return grad(c, (0, 0, 0), .38)
    return (26, 28, 36)


def brush(im, cx, cy, w, h, col, seed=3):
    """A bold paint-swipe banner in the club's colour, like the Lazio example: a thick vivid stroke with a slight
    upward slant, wavy top and bottom edges, ragged bristle 'fingers' at both ends and streaky paint texture."""
    rnd = random.Random(seed)
    pad = 50
    Wb, Hb = s(w + 2 * pad), s(h + 50)
    m = Image.new("L", (Wb, Hb), 0); md = ImageDraw.Draw(m)
    y0, y1 = 25, 25 + h
    ph1, ph2 = rnd.uniform(0, 6.28), rnd.uniform(0, 6.28)
    yy = float(y0)
    while yy < y1:
        bh = rnd.uniform(2.0, 5.5)
        t = (yy - y0) / h
        edge = abs(t - .5) * 2                       # 0 in the middle, 1 at the edges
        base = 6 + 26 * edge ** 2.2                  # ends pull in towards the top and bottom
        l = pad + base + rnd.uniform(-14, 14) * (0.5 + edge)
        r = pad + w - base - rnd.uniform(-14, 14) * (0.5 + edge)
        if rnd.random() < .14:                       # a long bristle finger
            if rnd.random() < .5:
                l -= rnd.uniform(8, 24)
            else:
                r += rnd.uniform(8, 24)
        md.rectangle([s(l), s(yy), s(r), s(yy + bh)], fill=255)
        yy += bh
    # wavy top and bottom edges
    ex = Image.new("L", (Wb, Hb), 0); ed = ImageDraw.Draw(ex)
    for xx in range(0, Wb, 2):
        u = xx / Wb
        top = s(y0 + 3 * math.sin(u * 9 + ph1) + 2 * math.sin(u * 23 + ph2))
        bot = s(y1 - 3 * math.sin(u * 7 + ph2) - 2 * math.sin(u * 19 + ph1))
        ed.rectangle([xx, top, xx + 2, bot], fill=255)
    m = ImageChops.multiply(m, ex).filter(ImageFilter.GaussianBlur(s(.8)))
    # vivid colour body with streaky paint texture
    c = col
    fill = Image.new("RGB", (Wb, Hb)); fd = ImageDraw.Draw(fill)
    hi = grad(c, (255, 255, 255), .22); lo = grad(c, (0, 0, 0), .30)
    for y in range(Hb):
        tt = (y - s(y0)) / max(1, s(h))
        cc = grad(hi, c, tt / .4) if tt < .4 else grad(c, lo, (tt - .4) / .6)
        fd.line([(0, y), (Wb, y)], fill=cc)
    streak = Image.effect_noise((6, max(1, Hb // 3)), 60).resize((Wb, Hb), Image.BICUBIC).filter(ImageFilter.GaussianBlur(s(1)))
    streak = streak.point(lambda v: max(0, min(255, int(238 + (v - 128) * .35))))
    fill = ImageChops.multiply(fill, Image.merge("RGB", (streak, streak, streak)))
    fill = fill.convert("RGBA"); fill.putalpha(m)
    fill = fill.rotate(3, resample=Image.BICUBIC, expand=False)
    mm = fill.getchannel("A")
    sh = Image.new("RGBA", (Wb, Hb), (0, 0, 0, 0)); sh.putalpha(mm.point(lambda v: int(v * .6)))
    x, y = s(cx - (w + 2 * pad) / 2), s(cy - (h + 50) / 2)
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(s(7))), (x + s(3), y + s(7)))
    im.alpha_composite(fill, (x, y))


def name_text(im, cx, cy, t, f):
    """Big bold pure-white club name, centred, with a dark edge and shadow (drawn after the colour pass)."""
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).text((s(cx), s(cy + 3)), t, font=f, anchor="mm", fill=255, stroke_width=s(2))
    blk = Image.new("RGBA", im.size, (0, 0, 0, 0)); blk.putalpha(m.filter(ImageFilter.GaussianBlur(s(4))).point(lambda v: int(v * .85)))
    im.alpha_composite(blk)
    ImageDraw.Draw(im).text((s(cx), s(cy)), t, font=f, fill=(255, 255, 255), anchor="mm",
                            stroke_width=s(1.2), stroke_fill=(0, 0, 0, 120))


def chrome_score(im, cx, cy, hs, as_):
    """Bold chrome numerals like the Lazio example: pure bright white figures with a slim silver horizon line,
    a crisp dark-navy outline and a strong drop shadow; a short chrome dash between. Drawn after the colour
    pass so the white stays pure white."""
    f = PO(150)
    W2, H2 = im.size
    parts = [(cx - 112, str(hs)), (cx + 112, str(as_))]
    mask = Image.new("L", (W2, H2), 0); md = ImageDraw.Draw(mask)
    for x, t in parts:
        md.text((s(x), s(cy)), t, font=f, fill=255, anchor="mm")
    md.rounded_rectangle([s(cx - 28), s(cy - 6), s(cx + 28), s(cy + 12)], s(4), fill=255)
    edge = mask.filter(ImageFilter.MaxFilter(5))
    bb = mask.getbbox() or (0, 0, W2, H2)
    glow = Image.new("RGBA", (W2, H2), (255, 255, 255, 0)); glow.putalpha(mask.filter(ImageFilter.GaussianBlur(s(14))).point(lambda v: int(v * .35)))
    im.alpha_composite(glow)
    sh = Image.new("RGBA", (W2, H2), (0, 0, 0, 0)); sh.putalpha(ImageChops.offset(mask, s(2), s(4)).filter(ImageFilter.GaussianBlur(s(4))).point(lambda v: int(v * .35)))
    im.alpha_composite(sh)
    out = Image.new("RGBA", (W2, H2), (20, 30, 70, 255)); out.putalpha(edge.point(lambda v: int(v * .85))); im.alpha_composite(out)
    top, bot = bb[1], bb[3]; hgt = max(1, bot - top)
    g = Image.new("RGB", (1, 512))
    stops = [(0, (255, 255, 255)), (.46, (255, 255, 255)), (.495, (226, 230, 238)), (.50, (150, 158, 176)),
             (.53, (214, 219, 230)), (.62, (250, 251, 253)), (1, (255, 255, 255))]
    for y in range(512):
        u = y / 511
        for (a, ca), (b, cb) in zip(stops, stops[1:]):
            if a <= u <= b:
                g.putpixel((0, y), grad(ca, cb, (u - a) / max(1e-6, b - a))); break
    full = Image.new("RGB", (W2, H2), (255, 255, 255)); full.paste(g.resize((W2, hgt)), (0, top))
    full = full.convert("RGBA"); full.putalpha(mask); im.alpha_composite(full)


def white_text(im, xy, t, f, anchor="mm"):
    """Clean bright white text with only a very light soft shadow."""
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).text((s(xy[0]), s(xy[1] + 2)), t, font=f, anchor=anchor, fill=255)
    blk = Image.new("RGBA", im.size, (0, 0, 0, 0)); blk.putalpha(m.filter(ImageFilter.GaussianBlur(s(2))).point(lambda v: int(v * .38)))
    im.alpha_composite(blk)
    ImageDraw.Draw(im).text((s(xy[0]), s(xy[1])), t, font=f, fill=(255, 255, 255), anchor=anchor)


def silver_bar(im, cx, cy, w, h, label):
    bar = Image.new("RGB", (1, 64))
    for y in range(64):
        t = y / 63
        bar.putpixel((0, y), grad((255, 255, 255), (168, 174, 188), t / .55) if t < .55 else grad((150, 156, 170), (232, 236, 242), (t - .55) / .45))
    bar = bar.resize((s(w), s(h))).convert("RGBA")
    mk = Image.new("L", bar.size, 0); md = ImageDraw.Draw(mk)
    sl = s(h * .45)
    md.polygon([(sl, 0), (bar.width - sl, 0), (bar.width, bar.height), (0, bar.height)], fill=255)
    bar.putalpha(mk)
    sh = Image.new("RGBA", bar.size, (0, 0, 0, 0)); sh.putalpha(mk.point(lambda v: int(v * .6)))
    x, y = s(cx - w / 2), s(cy - h / 2)
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(s(5))), (x + s(2), y + s(5)))
    im.alpha_composite(bar, (x, y))
    d = ImageDraw.Draw(im)
    d.text((s(cx), s(cy + 1)), label, font=BC("ExtraBold", h * .74), fill=(22, 26, 40), anchor="mm")


def badge(im, lg, fetch, pal, cx=540, cy=78):
    g = Image.new("RGBA", im.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
    gd.rounded_rectangle([s(cx - 74), s(cy - 74), s(cx + 74), s(cy + 74)], s(30), fill=pal["glow"] + (210,))
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(s(18))))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([s(cx - 60), s(cy - 62), s(cx + 60), s(cy + 62)], s(24), fill=WHITE, outline=pal["edge"], width=s(3))
    logo = fetch(RC.LEAGUE_LOGO.format(id=LEAGUE[lg]["emblem"]), 400) if fetch else None
    if not paste_logo(im, logo, cx, cy - 6, 84, shadow=False):
        d.text((s(cx), s(cy)), LEAGUE[lg]["name"][:2], font=BC("ExtraBold", 50), fill=(20, 20, 30), anchor="mm")
    d = ImageDraw.Draw(im)
    nm = LEAGUE[lg]["name"]
    d.text((s(cx), s(cy + 44)), nm, font=BC("ExtraBold", 17 if len(nm) < 12 else 13), fill=(20, 24, 40), anchor="mm")


def fa_mark(im, x=948, y=46):
    d = ImageDraw.Draw(im); r = 17
    d.ellipse([s(x - r), s(y - r), s(x + r), s(y + r)], fill=WHITE, outline=(10, 14, 30), width=s(1.5))
    d.polygon([(s(x + r * .46 * math.cos(-math.pi / 2 + k * 2 * math.pi / 5)), s(y + r * .46 * math.sin(-math.pi / 2 + k * 2 * math.pi / 5))) for k in range(5)], fill=(10, 14, 30))
    for t, yy, c in (("FUTBOL", y - 9, WHITE), ("ARENA", y + 11, (255, 204, 51))):
        d.text((s(x + 24), s(yy)), t, font=BC("ExtraBold", 21), fill=(0, 0, 0), anchor="lm", stroke_width=s(2), stroke_fill=(0, 0, 0))
        d.text((s(x + 24), s(yy)), t, font=BC("ExtraBold", 21), fill=c, anchor="lm")


def text_sh(im, xy, t, f, fill, anchor="mm", sh=3):
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).text((s(xy[0]), s(xy[1] + sh)), t, font=f, anchor=anchor, fill=210)
    blk = Image.new("RGBA", im.size, (0, 0, 0, 0)); blk.putalpha(m.filter(ImageFilter.GaussianBlur(s(3))))
    im.alpha_composite(blk)
    ImageDraw.Draw(im).text((s(xy[0]), s(xy[1])), t, font=f, fill=fill, anchor=anchor)


def gline(m):
    """'Tijjani Noslin 4\u2019' style lines; more than 3 scorers share lines so every goal shows."""
    return RC.pack_goals(m)


# ------------------------------------------------------------------ picture
def render(lg, m, rows, fetch, mw):
    pal = PAL.get(lg, PAL["ita.1"])
    im = stadium(lg, pal)
    ribbons(im, pal, 70)
    badge(im, lg, fetch, pal)
    fa_mark(im)
    m = dict(m); m["home"], m["away"] = RC.nice(lg, m["home"]), RC.nice(lg, m["away"])
    cy = 262
    crests = {}
    for cx, key, nm, col in ((205, "hlogo", m["home"], m["hcol"]), (875, "alogo", m["away"], m["acol"])):
        lg_img = fetch(m.get(key), 500) if (fetch and m.get(key)) else None
        crests[key] = lg_img
        if not paste_logo(im, lg_img, cx, cy - 10, 200, shadow=True):
            RC.initials(D(im), cx, cy - 10, nm, 170, col)
    late = [lambda o: chrome_score(o, 540, cy - 24, m["hs"], m["as_"])]
    silver_bar(im, 540, cy + 70, 270, 50, "FULL-TIME")
    ny = cy + 138
    for cx, nm, col, col2, key, sd in ((205, m["home"], m["hcol"], m.get("hcol2"), "hlogo", 5),
                                       (875, m["away"], m["acol"], m.get("acol2"), "alogo", 9)):
        c = CLUB_BANNER.get(nm) or banner_colour(col, col2, crests.get(key))
        mx = max(c)
        if 0 < mx < 225 and lum(c) > 40:              # a little brighter and more vivid
            c = tuple(min(255, int(v * 225 / mx)) for v in c)
        c = separate_from_background(c, pal)
        brush(im, cx, ny, 280, 64, c, seed=sd)
        f = D(im).fit(nm, lambda z: PO(z), 42, 262)
        late.append(lambda o, cx=cx, nm=nm, f=f: name_text(o, cx, ny + 3, nm, f))
    gy = ny + 58
    hl, al = gline(m.get("hgoals", [])), gline(m.get("agoals", []))
    n = max(len(hl[:3]), len(al[:3]), 1)
    for i, t in enumerate(hl[:3]):
        fnt = D(im).fit(t, lambda z: BC("ExtraBold", z), 31, 400)
        late.append(lambda o, i=i, t=t, fnt=fnt: white_text(o, (505, gy + i * 34), t, fnt, anchor="rm"))
    for i, t in enumerate(al[:3]):
        fnt = D(im).fit(t, lambda z: BC("ExtraBold", z), 31, 400)
        late.append(lambda o, i=i, t=t, fnt=fnt: white_text(o, (575, gy + i * 34), t, fnt, anchor="lm"))
    late.append(lambda o: ImageDraw.Draw(o).line([(s(540), s(gy - 14)), (s(540), s(gy + (n - 1) * 34 + 14))], fill=(255, 255, 255), width=s(2)))
    # ---- league table
    hy = max(gy + (n - 1) * 34 + 50, 590)
    px0, px1 = 42, 1038
    # glossy panel
    ty0 = hy - 30
    rh, hh = 58, 48
    ty1 = hy + 34 + hh + rh * 10 + 12
    pan = Image.new("RGBA", im.size, (0, 0, 0, 0)); pd = ImageDraw.Draw(pan)
    pd.rounded_rectangle([s(px0), s(ty0), s(px1), s(ty1)], s(22), fill=pal["panel"] + (238,))
    im.alpha_composite(pan)
    gl = Image.new("RGBA", im.size, (0, 0, 0, 0)); gld = ImageDraw.Draw(gl)
    gld.rounded_rectangle([s(px0 - 3), s(ty0 - 3), s(px1 + 3), s(ty1 + 3)], s(24), outline=pal["edge"] + (255,), width=s(3))
    im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(s(5))))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([s(px0), s(ty0), s(px1), s(ty1)], s(22), outline=pal["edge"], width=s(2))
    # header bar: "SERIE A — LEAGUE TABLE" with flag stripes either side
    d.rounded_rectangle([s(px0 + 2), s(ty0 + 2), s(px1 - 2), s(hy + 30)], s(20), fill=pal["head"])
    a, b = f"{LEAGUE[lg]['name']} — ", "LEAGUE TABLE"
    z = 44
    while z > 26 and (d.textlength(a + b, font=PO(z)) / 2) > 640: z -= 2
    f = PO(z); wa, wb = d.textlength(a, font=f) / 2, d.textlength(b, font=f) / 2; x = 540 - (wa + wb) / 2
    text_sh(im, (x, hy), a, f, WHITE, anchor="lm", sh=2); text_sh(im, (x + wa, hy), b, f, PTS, anchor="lm", sh=2)
    d = ImageDraw.Draw(im)
    for sgn in (-1, 1):
        x0 = 540 + sgn * ((wa + wb) / 2 + 26)
        for i, c in enumerate(pal["flag"]):
            xa = x0 + sgn * i * 34
            d.rectangle([s(min(xa, xa + sgn * 32)), s(hy - 4), s(max(xa, xa + sgn * 32)), s(hy + 4)], fill=c)
    # column header
    cols = dict(pos=96, logo=196, team=246, p=700, gd=828, pts=962)
    yh = hy + 34
    for k, t in (("pos", "#"), ("p", "P"), ("gd", "GD"), ("pts", "PTS")):
        text_sh(im, (cols[k], yh + hh / 2), t, PO(30), WHITE, sh=2)
    text_sh(im, (cols["team"] - 26, yh + hh / 2), "TEAM", PO(30), WHITE, anchor="lm", sh=2)
    d = ImageDraw.Draw(im)
    d.line([(s(px0 + 14), s(yh + hh)), (s(px1 - 14), s(yh + hh))], fill=pal["edge"], width=s(1.5))
    y = yh + hh + 4
    for i, r in enumerate(rows[:10]):
        if i == 0:  # leader's row lit up
            lr = Image.new("RGBA", (s(px1 - px0 - 16), s(rh - 4)))
            ld = ImageDraw.Draw(lr)
            for yy in range(lr.height):
                ld.line([(0, yy), (lr.width, yy)], fill=grad(pal["lead"][0], pal["lead"][1], yy / lr.height) + (255,))
            mk = Image.new("L", lr.size, 0); ImageDraw.Draw(mk).rounded_rectangle([0, 0, lr.width - 1, lr.height - 1], s(10), fill=255)
            lr.putalpha(mk)
            glw = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(glw).rounded_rectangle([s(px0 + 8), s(y + 2), s(px1 - 8), s(y + rh - 2)], s(12), fill=pal["glow"] + (200,))
            im.alpha_composite(glw.filter(ImageFilter.GaussianBlur(s(8))))
            im.alpha_composite(lr, (s(px0 + 8), s(y + 2)))
            d = ImageDraw.Draw(im)
            d.rounded_rectangle([s(px0 + 8), s(y + 2), s(px1 - 8), s(y + rh - 2)], s(10), outline=(255, 255, 255), width=s(1.5))
        else:
            d.rounded_rectangle([s(px0 + 8), s(y + 3), s(px1 - 8), s(y + rh - 3)], s(8), fill=pal["row"] if i % 2 else pal["row2"])
        cyr = y + rh / 2
        text_sh(im, (cols["pos"], cyr), str(r["pos"]), PO(32), WHITE, sh=2)
        logo = fetch(r.get("logo"), 160) if (fetch and r.get("logo")) else None
        if not paste_logo(im, logo, cols["logo"], cyr, 44, shadow=True):
            RC.initials(D(im), cols["logo"], cyr, r["team"], 36, (90, 90, 100))
        nm = RC.nice(lg, r["team"])
        text_sh(im, (cols["team"], cyr), nm, D(im).fit(nm, lambda z: PO(z), 33, 400), WHITE, anchor="lm", sh=2)
        text_sh(im, (cols["p"], cyr), str(r["mp"]), PO(33), WHITE, sh=2)
        gd = r.get("gd", 0)
        text_sh(im, (cols["gd"], cyr), f"+{gd}" if gd > 0 else str(gd), PO(33), WHITE, sh=2)
        text_sh(im, (cols["pts"], cyr), str(r["pts"]), IN(40), PTS, sh=2)
        d = ImageDraw.Draw(im)
        y += rh
    bottom_flag(im, pal)
    out = ImageEnhance.Color(im.convert("RGB")).enhance(1.32)
    out = ImageEnhance.Contrast(out).enhance(1.08).convert("RGBA")
    for fn in late:
        fn(out)
    return ImageEnhance.Sharpness(out.convert("RGB")).enhance(1.15)
