"""Futbol Arena "premium" match result + top-10 table picture (Dec 21 2026).

Amisha (Dec 21): the stadium-lights sample was not premium enough ("people would scroll past it").
This look follows top sports media pages: a dark cinematic background lit in the two clubs' own colours, film grain,
large crests, a big clean score, restrained type, and a frosted-glass standings panel with yellow points.

render(lg, m, rows, fetch, mw) -> RGB 2160x2700 (layout in 1080x1350 units, drawn at 2x)
  m: dict(home, away, hs, as_, hid, aid, hlogo, alogo, hcol, acol, hgoals=[str], agoals=[str])
  rows: table rows (sorted) with pos, team, tid, logo, mp, w, d, l, pts
  fetch(url, size) -> RGBA image or None
"""
import math, os, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

HERE = os.path.dirname(os.path.abspath(__file__))
FD = os.path.join(HERE, "fonts") + os.sep
W, H, K = 1080, 1350, 2
WHITE = (255, 255, 255); GOLD = (255, 204, 51); PTS = (255, 222, 0); MUTED = (150, 160, 182); SOFT = (205, 212, 228)
BLUE = (64, 140, 255); ORANGE = (255, 140, 40); RED = (235, 64, 72)
NAME = {"eng.1": "PREMIER LEAGUE", "esp.1": "LALIGA", "ita.1": "SERIE A", "ger.1": "BUNDESLIGA", "fra.1": "LIGUE 1",
        "ksa.1": "SAUDI PRO LEAGUE", "tur.1": "SÜPER LIG"}
EMBLEM = {"eng.1": 23, "esp.1": 15, "ita.1": 12, "ger.1": 10, "fra.1": 9, "ksa.1": 2488, "tur.1": 18}
LEAGUE_LOGO = "https://a.espncdn.com/i/leaguelogos/soccer/500/{id}.png"
ZONES = {"eng.1": (4, 5), "esp.1": (4, 5), "ita.1": (4, 5), "ger.1": (4, 5), "fra.1": (3, 4), "ksa.1": (3, 0), "tur.1": (2, 3)}


def s(v): return int(round(v * K))
def F(name, z): return ImageFont.truetype(FD + name, max(6, s(z)))
def IB(z): return F("InterDisplay-Black.otf", z)
def BB(z): return F("BarlowCondensed-Bold.ttf", z)
def BX(z): return F("BarlowCondensed-ExtraBold.ttf", z)
def PB(z): return F("Poppins-Bold.ttf", z)


def mix(a, b, t): return tuple(int(x + (y - x) * t) for x, y in zip(a, b))
def lum(c): return .299 * c[0] + .587 * c[1] + .114 * c[2]


def vivid(c):
    """Club colours as light: lift very dark ones so the glow reads on black."""
    c = tuple(c)
    return mix(c, (255, 255, 255), .35) if lum(c) < 60 else c


def text(d, xy, t, f, fill, anchor="la", track=0):
    if not track:
        d.text((s(xy[0]), s(xy[1])), t, font=f, fill=fill, anchor=anchor); return
    w = sum(d.textlength(ch, font=f) for ch in t) / K + track * (len(t) - 1)
    x = xy[0] - (w / 2 if anchor[0] == "m" else w if anchor[0] == "r" else 0)
    for ch in t:
        d.text((s(x), s(xy[1])), ch, font=f, fill=fill, anchor="l" + anchor[1]); x += d.textlength(ch, font=f) / K + track


def fit(d, t, maker, z, maxw, minz=16):
    while z > minz and d.textlength(t, font=maker(z)) / K > maxw: z -= 1
    return maker(z)


def background(hc, ac):
    Wp, Hp = s(W), s(H)
    im = Image.new("RGB", (Wp, Hp), (6, 8, 13))
    d = ImageDraw.Draw(im)
    for y in range(Hp):  # deep graphite, a touch lighter at the top
        d.line([(0, y), (Wp, y)], fill=mix((14, 17, 26), (5, 6, 10), (y / Hp) ** .8))
    # the two clubs' colours as soft stadium light from either side of the score
    lt = Image.new("RGB", (Wp // 4, Hp // 4), (0, 0, 0)); ld = ImageDraw.Draw(lt)
    for cx, c in ((150, hc), (930, ac)):
        ld.ellipse([s(cx - 430) // 4, s(-260) // 4, s(cx + 430) // 4, s(760) // 4], fill=tuple(int(v * .42) for v in c))
    ld.ellipse([s(300) // 4, s(-200) // 4, s(780) // 4, s(260) // 4], fill=(46, 50, 62))  # white key light from above
    lt = lt.filter(ImageFilter.GaussianBlur(s(90) // 4)).resize((Wp, Hp), Image.BICUBIC)
    im = ImageChops.add(im, lt)
    # two faint light beams
    bm = Image.new("RGB", (Wp, Hp), (0, 0, 0)); bd = ImageDraw.Draw(bm)
    for x0, x1, c in ((-80, 260, hc), (820, 1160, ac)):
        bd.polygon([(s(x0 + 140), 0), (s(x0 + 230), 0), (s(x1), s(700)), (s(x0 - 120), s(700))], fill=tuple(int(v * .10) for v in c))
    im = ImageChops.add(im, bm.filter(ImageFilter.GaussianBlur(s(30))))
    # fine diagonal texture + film grain + vignette
    tx = Image.new("L", (Wp, Hp), 0); td = ImageDraw.Draw(tx)
    for x in range(-Hp, Wp, s(14)):
        td.line([(x, 0), (x + Hp, Hp)], fill=7, width=s(1))
    im = ImageChops.add(im, Image.merge("RGB", (tx, tx, tx)))
    rnd = random.Random(21)
    gr = Image.effect_noise((Wp // 2, Hp // 2), 22).resize((Wp, Hp)).point(lambda v: max(0, v - 128) // 6)
    im = ImageChops.add(im, Image.merge("RGB", (gr, gr, gr)))
    vg = Image.new("L", (Wp // 8, Hp // 8), 0); vd = ImageDraw.Draw(vg)
    vd.ellipse([-s(180) // 8, -s(120) // 8, s(W + 180) // 8, s(H + 160) // 8], fill=255)
    vg = vg.filter(ImageFilter.GaussianBlur(s(110) // 8)).resize((Wp, Hp), Image.BICUBIC)
    im = Image.composite(im, Image.new("RGB", (Wp, Hp), (0, 0, 0)), vg.point(lambda v: 90 + v * 165 // 255))
    return im.convert("RGBA")


def trim(im):
    bb = im.getbbox(); return im.crop(bb) if bb else im


def crest(im, img, cx, cy, box, glow=None, shadow=True, name=""):
    if img is None:
        d = ImageDraw.Draw(im)
        d.ellipse([s(cx - box * .42), s(cy - box * .42), s(cx + box * .42), s(cy + box * .42)], fill=(30, 34, 46), outline=(90, 98, 120), width=s(2))
        t = "".join(w[0] for w in name.split()[:2]).upper() or "?"
        d.text((s(cx), s(cy)), t, font=BX(box * .34), fill=WHITE, anchor="mm"); return
    e = trim(img.convert("RGBA"))
    k = min(s(box) / e.width, s(box) / e.height)
    e = e.resize((max(1, int(e.width * k)), max(1, int(e.height * k))), Image.LANCZOS)
    x, y = int(s(cx) - e.width / 2), int(s(cy) - e.height / 2)
    a = e.split()[3]
    if glow:
        pad = s(80); g = Image.new("RGBA", (e.width + 2 * pad, e.height + 2 * pad), (0, 0, 0, 0))
        gm = Image.new("RGBA", e.size, glow + (0,)); gm.putalpha(a.point(lambda v: int(v * .9)))
        g.alpha_composite(gm, (pad, pad)); g = g.filter(ImageFilter.GaussianBlur(s(34)))
        im.alpha_composite(g, (x - pad, y - pad))
    if shadow:
        pad = s(30); sh = Image.new("RGBA", (e.width + 2 * pad, e.height + 2 * pad), (0, 0, 0, 0))
        sm = Image.new("RGBA", e.size, (0, 0, 0, 0)); sm.putalpha(a.point(lambda v: int(v * .7)))
        sh.alpha_composite(sm, (pad, pad)); sh = sh.filter(ImageFilter.GaussianBlur(s(10)))
        im.alpha_composite(sh, (x - pad + s(3), y - pad + s(10)))
    im.alpha_composite(e, (x, y))


def ball(d, cx, cy, r, fill=WHITE, ink=(10, 12, 18)):
    d.ellipse([s(cx - r), s(cy - r), s(cx + r), s(cy + r)], fill=fill)
    d.polygon([(s(cx + r * .46 * math.cos(-math.pi / 2 + k * 2 * math.pi / 5)), s(cy + r * .46 * math.sin(-math.pi / 2 + k * 2 * math.pi / 5))) for k in range(5)], fill=ink)


def glass(im, box, r=26, a=16):
    x0, y0, x1, y1 = box
    p = Image.new("RGBA", im.size, (0, 0, 0, 0)); pd = ImageDraw.Draw(p)
    pd.rounded_rectangle([s(x0), s(y0), s(x1), s(y1)], s(r), fill=(255, 255, 255, a))
    im.alpha_composite(p)
    # border: brighter at the top, fading down
    b = Image.new("RGBA", im.size, (0, 0, 0, 0)); bd = ImageDraw.Draw(b)
    bd.rounded_rectangle([s(x0), s(y0), s(x1), s(y1)], s(r), outline=(255, 255, 255, 70), width=s(1.5))
    m = Image.new("L", im.size, 0); md = ImageDraw.Draw(m)
    for y in range(s(y0), s(y1) + 1, 2):
        md.line([(0, y), (im.size[0], y)], fill=int(255 - 190 * (y - s(y0)) / max(1, s(y1 - y0))), width=2)
    b.putalpha(ImageChops.multiply(b.split()[3], m)); im.alpha_composite(b)


def goals_lines(lst):
    if len(lst) <= 3: return lst
    import re
    out = []
    for t in lst:
        mm = re.match(r"^(.*?) (\d.*)$", t); nm, rest = (mm.group(1), mm.group(2)) if mm else (t, "")
        out.append(f"{nm.split()[-1]} {rest}".strip())
    return ["  ·  ".join(out[i:i + 2]) for i in range(0, len(out), 2)]


def render(lg, m, rows, fetch, mw):
    hc, ac = vivid(m.get("hcol") or (200, 40, 50)), vivid(m.get("acol") or (40, 90, 220))
    im = background(hc, ac); d = ImageDraw.Draw(im)
    # ---- top bar: league + matchweek left, Futbol Arena right
    em = fetch(LEAGUE_LOGO.format(id=EMBLEM.get(lg)), 300) if fetch else None
    if em is not None:
        a = trim(em.convert("RGBA")); k = s(70) / max(a.width, a.height)
        from PIL import ImageStat
        al = a.split()[3].point(lambda v: 255 if v > 128 else 0)
        fill = (sum(al.point(lambda v: 1 if v else 0).getdata()) / max(1, al.width * al.height)) if al.getbbox() else 1
        if al.getbbox() and fill < .62 and ImageStat.Stat(a.convert("L"), al).mean[0] < 110:  # dark see-through emblem (e.g. Premier League): draw it white; plates (Bundesliga) stay as they are
            wt = Image.new("RGBA", a.size, (255, 255, 255, 0)); wt.putalpha(a.split()[3]); a = wt
        a = a.resize((max(1, int(a.width * k)), max(1, int(a.height * k))), Image.LANCZOS)
        im.alpha_composite(a, (s(52 + 31) - a.width // 2, s(72) - a.height // 2)); tx0 = 128
    else:
        tx0 = 52
    text(d, (tx0, 58), NAME.get(lg, ""), IB(27), WHITE, "lm", track=1.5)
    text(d, (tx0, 88), f"MATCHWEEK {mw}" if mw else "", BB(22), MUTED, "lm", track=2.5)
    ball(d, 896, 72, 15)
    text(d, (920, 60), "FUTBOL", BX(25), WHITE, "lm", track=1.5)
    text(d, (920, 85), "ARENA", BX(25), GOLD, "lm", track=1.5)
    ov = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(ov).line([(s(52), s(122)), (s(1028), s(122))], fill=(255, 255, 255, 46), width=s(1))
    im.alpha_composite(ov); d = ImageDraw.Draw(im)
    # ---- hero: crests, score, names, scorers
    cy = 300
    crest(im, fetch(m.get("hlogo"), 600) if fetch and m.get("hlogo") else None, 205, cy, 230, glow=hc, name=m["home"])
    crest(im, fetch(m.get("alogo"), 600) if fetch and m.get("alogo") else None, 875, cy, 230, glow=ac, name=m["away"])
    d = ImageDraw.Draw(im)
    # FULL TIME tag
    tw = 150
    d.rounded_rectangle([s(540 - tw / 2), s(170), s(540 + tw / 2), s(206)], s(18), outline=GOLD, width=s(2))
    text(d, (540, 189), "FULL TIME", BX(22), GOLD, "mm", track=3)
    # score: two numbers and a thin dash, with a soft shadow
    f = IB(168)
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
    for x, t in ((432, str(m["hs"])), (648, str(m["as_"]))):
        sd.text((s(x), s(cy + 10)), t, font=f, fill=(0, 0, 0, 200), anchor="mm")
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(s(14))))
    d = ImageDraw.Draw(im)
    win = (m["hs"] > m["as_"], m["as_"] > m["hs"])
    for (x, t), w in zip(((432, str(m["hs"])), (648, str(m["as_"]))), win):
        d.text((s(x), s(cy)), t, font=f, fill=WHITE if (w or m["hs"] == m["as_"]) else (178, 186, 204), anchor="mm")
    d.rounded_rectangle([s(522), s(cy - 4), s(558), s(cy + 6)], s(4), fill=GOLD)
    # names
    ny = cy + 150
    for cx, nm in ((205, m["home"]), (875, m["away"])):
        text(d, (cx, ny), nm.upper(), fit(d, nm.upper(), BX, 40, 330), WHITE, "mm", track=1.5)
    for cx, c in ((205, hc), (875, ac)):
        d.rounded_rectangle([s(cx - 26), s(ny + 26), s(cx + 26), s(ny + 30)], s(2), fill=c)
    # scorers under each team
    gy = ny + 58
    hl, al = goals_lines(m.get("hgoals", [])), goals_lines(m.get("agoals", []))
    for cx, lines in ((205, hl), (875, al)):
        for i, t in enumerate(lines[:3]):
            text(d, (cx, gy + i * 32), t, fit(d, t, BB, 27, 380), SOFT, "mm")
    if hl or al:
        ball(d, 540, gy, 9, fill=(220, 226, 238))
    n = max(len(hl[:3]), len(al[:3]), 1)
    # ---- standings
    ty = max(gy + n * 32 + 10, 596)
    text(d, (540, ty), "STANDINGS", BX(24), GOLD, "mm", track=6)
    for x0, x1 in ((52, 440), (640, 1028)):
        g = Image.new("RGBA", (s(x1 - x0), s(2)), (0, 0, 0, 0))
        for x in range(g.width):
            t = x / g.width; t = t if x0 > 500 else 1 - t
            g.putpixel((x, 0), GOLD + (int(150 * (1 - t)),)); g.putpixel((x, 1), GOLD + (int(150 * (1 - t)),))
        im.alpha_composite(g, (s(x0), s(ty)))
    d = ImageDraw.Draw(im)
    px0, px1, py0 = 40, 1040, ty + 26
    hh, rh = 42, 60
    py1 = py0 + hh + rh * 10 + 12
    glass(im, (px0, py0, px1, py1))
    d = ImageDraw.Draw(im)
    cols = dict(pos=86, logo=148, team=184, p=676, w=750, d=822, l=894, pts=982)
    hf = BB(21)
    for k, t in (("pos", "#"), ("p", "P"), ("w", "W"), ("d", "D"), ("l", "L"), ("pts", "PTS")):
        text(d, (cols[k], py0 + hh / 2 + 4), t, hf, MUTED, "mm", track=2)
    text(d, (cols["team"], py0 + hh / 2 + 4), "CLUB", hf, MUTED, "lm", track=2)
    zu, ze = ZONES.get(lg, (4, 5))
    hlid = {m.get("hid"): hc, m.get("aid"): ac}
    y = py0 + hh + 6
    for i, r in enumerate(rows[:10]):
        c = hlid.get(r.get("tid"))
        if c:  # tonight's clubs: their colour washes in from the left
            gw = Image.new("RGBA", (s(px1 - px0 - 12), s(rh - 6)), (0, 0, 0, 0))
            for x in range(0, gw.width, 2):
                al = int(70 * (1 - x / gw.width) ** 1.6)
                ImageDraw.Draw(gw).line([(x, 0), (x, gw.height)], fill=c + (al,), width=2)
            mk = Image.new("L", gw.size, 0); ImageDraw.Draw(mk).rounded_rectangle([0, 0, gw.width - 1, gw.height - 1], s(10), fill=255)
            gw.putalpha(ImageChops.multiply(gw.split()[3], mk)); im.alpha_composite(gw, (s(px0 + 6), s(y + 3)))
        d = ImageDraw.Draw(im)
        zc = BLUE if r["pos"] <= zu else (ORANGE if r["pos"] <= ze else None)
        if zc: d.rounded_rectangle([s(px0 + 12), s(y + 14), s(px0 + 16), s(y + rh - 14)], s(2), fill=zc)
        if c: d.rounded_rectangle([s(px1 - 16), s(y + 14), s(px1 - 12), s(y + rh - 14)], s(2), fill=c)
        cyr = y + rh / 2
        text(d, (cols["pos"], cyr), str(r["pos"]), BX(30), WHITE if r["pos"] == 1 else SOFT, "mm")
        crest(im, fetch(r.get("logo"), 160) if (fetch and r.get("logo")) else None, cols["logo"], cyr, 38, shadow=False, name=r["team"])
        d = ImageDraw.Draw(im)
        text(d, (cols["team"], cyr + 1), r["team"], fit(d, r["team"], PB, 27, 440), WHITE, "lm")
        for k in ("p", "w", "d", "l"):
            v = r["mp"] if k == "p" else r[k]
            text(d, (cols[k], cyr + 1), str(v), BB(29), SOFT, "mm")
        ov = Image.new("RGBA", im.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
        od.rounded_rectangle([s(cols["pts"] - 34), s(cyr - 19), s(cols["pts"] + 34), s(cyr + 19)], s(10), fill=(255, 222, 0, 30) if r["pos"] > 1 else PTS + (255,))
        if i < 9: od.line([(s(px0 + 24), s(y + rh)), (s(px1 - 24), s(y + rh))], fill=(255, 255, 255, 22), width=s(1))
        im.alpha_composite(ov); d = ImageDraw.Draw(im)
        text(d, (cols["pts"], cyr + 1), str(r["pts"]), IB(27), PTS if r["pos"] > 1 else (16, 14, 6), "mm")
        y += rh
    # ---- footer
    fy = py1 + (H - py1) / 2
    d = ImageDraw.Draw(im)
    for x, c, t in ((52, BLUE, "Champions League"), (238, ORANGE, "Europa League")):
        if (c == ORANGE and not ze) or (c == BLUE and not zu): continue
        d.rounded_rectangle([s(x), s(fy - 5), s(x + 10), s(fy + 5)], s(2), fill=c)
        text(d, (x + 18, fy), t, BB(21), MUTED, "lm")
    text(d, (1028, fy), "Full table in the comments", BB(21), MUTED, "rm")
    return im.convert("RGB")
