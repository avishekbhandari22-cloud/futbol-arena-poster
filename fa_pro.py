"""Futbol Arena house look for EVERY post (Dec 25 2026; Amisha: "100% of the standard, same level as Infinite Sport
and Sports Premier"). Since Dec 29: stadium lit in the two clubs' colours, very big crests and flat white score,
white table with dark club names, yellow points. No chrome, no glitter.

render_fa(lg, rows, match, fetch, mw)            match + top 10
render_fa_rest(lg, rows, fetch, start, mw)       places start..end (comment picture; start=1 = full table)
render_fa_fixtures(lg, ms, mw, mode, tz, zone, fetch)   fixtures / results so far / results
render_preview(lg, big, others, rows_by, form, mw, tz, tzname, fetch)
All return RGB 2160x2700 (layout written in 1080x1350 units). Trophy photos: trophies/<league>.jpg."""
import os
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageStat, ImageOps
import fa_result_card as RC
import fa_lazio as LZ
import fa_poster2 as F2
from fa_result_card import s, PO, D, grad

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1080, 1350
WHITE, YEL = (255, 255, 255), (255, 222, 0)
def AN(z): return ImageFont.truetype(os.path.join(HERE, "fonts", "Anton-Regular.ttf"), max(6, s(z)))

NAME = F2.NAME
LABEL = {"eng.1": "PREMIER LEAGUE", "esp.1": "LALIGA", "ita.1": "SERIE A", "ger.1": "BUNDESLIGA", "fra.1": "LIGUE 1",
         "ksa.1": "SAUDI PRO LEAGUE", "tur.1": "SÜPER LİG", "uefa.champions": "CHAMPIONS LEAGUE",
         "uefa.europa": "EUROPA LEAGUE", "uefa.europa.conf": "CONFERENCE LEAGUE"}
COL = {"eng.1": (138, 44, 236), "esp.1": (232, 32, 48), "ita.1": (16, 118, 245), "ger.1": (222, 14, 28), "fra.1": (24, 92, 240),
       "tur.1": (244, 92, 12), "ksa.1": (206, 146, 10), "uefa.champions": (32, 84, 236), "uefa.europa": (244, 104, 8),
       "uefa.europa.conf": (12, 168, 74)}
TY = {"eng.1": 370, "esp.1": 440, "ita.1": 470, "ger.1": 420, "fra.1": 470, "tur.1": 470, "ksa.1": 520,   # where the trophy starts
      "uefa.champions": 420, "uefa.europa": 455, "uefa.europa.conf": 440}
# places: Champions League to, Europa League to, relegation play-off place, relegated from
ZONES = {"eng.1": (4, 5, 0, 18), "esp.1": (4, 5, 0, 18), "ita.1": (4, 5, 0, 18), "ger.1": (4, 5, 16, 17), "fra.1": (4, 5, 16, 17),
         "ksa.1": (3, 0, 0, 16), "tur.1": (2, 3, 0, 16)}
LEGEND = {"uefa": ("Round of 16", "Knockout play-off", "", "Eliminated"), "ksa.1": ("AFC Champions League", "", "", "Relegation"),
          "_": ("Champions League", "Europa League", "Relegation play-off", "Relegation")}
def _zone(lg, p):
    a, b, po, rel = ZONES.get(lg, (8, 24, 0, 25))
    return "ucl" if p <= a else "uel" if p <= b else "po" if p == po else "rel" if p >= rel else None


def nice(lg, name):
    """Club names spelled properly, in the European competitions too (Beşiktaş, not Besiktas)."""
    n = RC.nice(lg, name)
    if lg.startswith("uefa"):
        for l in ("tur.1", "ita.1", "eng.1", "ger.1"):
            if RC.nice(l, name) != name: return RC.nice(l, name)
    return n


def _clean(logo):
    """Some source crests carry a thin square frame left over from the editor: cut that frame off."""
    e = RC.trim(logo.convert("RGBA")); a = e.getchannel("A"); w, h = e.size; b = max(3, int(min(w, h) * .02))
    if min(w, h) < 40: return logo
    spots = [i / 10 for i in range(1, 10)]
    line = lambda f: sum(f(p) for p in spots) >= 8
    frame = (line(lambda p: a.getpixel((int(w * p), 0)) > 30) and line(lambda p: a.getpixel((int(w * p), h - 1)) > 30)
             and line(lambda p: a.getpixel((0, int(h * p))) > 30) and line(lambda p: a.getpixel((w - 1, int(h * p))) > 30))
    empty = all(a.getpixel(p) < 30 for p in ((b, b), (w - 1 - b, b), (b, h - 1 - b), (w - 1 - b, h - 1 - b)))
    return e.crop((b, b, w - b, h - b)) if frame and empty else logo


CLUB = {"Aston Villa": (122, 10, 52), "West Ham": (122, 10, 52), "Burnley": (122, 10, 52), "Barcelona": (165, 0, 68), "Roma": (142, 20, 34),
        "Leeds": (29, 66, 138), "Lazio": (60, 150, 210), "Dortmund": (24, 26, 32), "Al Ittihad": (24, 26, 32), "Al Nassr": (12, 60, 150),
        "Crystal Palace": (27, 69, 143), "C Palace": (27, 69, 143), "Villarreal": (0, 82, 160), "Hull": (24, 26, 32), "Wolves": (24, 26, 32)}
ZC = {"po": (150, 70, 220), "ucl": (28, 120, 255), "uel": (255, 128, 20), "rel": (226, 30, 44)}


# ------------------------------------------------------------------ pieces
def _photo(lg): return Image.open(os.path.join(HERE, "trophies", lg + ".jpg")).convert("RGB")


def _dark(lg, k=.13): return tuple(int(v * k + 4) for v in COL[lg])


def _vfade(size, stops):
    """Vertical alpha mask from [(y, alpha)] in layout units."""
    m = Image.new("L", (1, size[1])); px = m.load()
    for y in range(size[1]):
        yy = y / 2
        a = stops[0][1] if yy <= stops[0][0] else stops[-1][1]
        for (y0, a0), (y1, a1) in zip(stops, stops[1:]):
            if y0 <= yy <= y1: a = a0 + (a1 - a0) * (yy - y0) / max(1, y1 - y0); break
        px[0, y] = int(a)
    return m.resize(size)


def _canvas(lg, hero, side="centre"):
    """Dark league-coloured page with the blurred stadium behind and the trophy photo in the hero area."""
    ph = _photo(lg); k = ph.width / 2
    base = Image.new("RGB", (s(W), s(H))); bd = ImageDraw.Draw(base)
    for y in range(base.height): bd.line([(0, y), (base.width, y)], fill=grad(_dark(lg, .62), _dark(lg, .24), y / base.height))
    y0 = TY[lg] * 2
    amb = ph.crop((0, y0 - 160, ph.width, y0 + 520)).resize((270, 338), Image.BICUBIC).filter(ImageFilter.GaussianBlur(14)).resize((s(W), s(H)), Image.BICUBIC)
    amb = ImageEnhance.Color(amb).enhance(1.35)
    tint = Image.new("RGB", amb.size, COL[lg]); amb = Image.blend(ImageEnhance.Brightness(amb).enhance(.8), ImageChops.multiply(tint, Image.new("RGB", amb.size, (205, 205, 205))), .62)
    base.paste(amb, (0, 0), _vfade(base.size, [(0, 235), (hero * .7, 200), (hero + 160, 90), (H, 40)]))
    tw = 500 if side == "centre" else 330
    hh = int(ph.width * hero / tw); c = ph.crop((0, y0, ph.width, min(ph.height, y0 + hh)))
    c = c.resize((s(tw), int(c.height * s(tw) / c.width)), Image.LANCZOS)
    c = ImageEnhance.Contrast(ImageEnhance.Color(c).enhance(1.15)).enhance(1.05)
    if side == "centre": c = c.filter(ImageFilter.GaussianBlur(3.2))   # out of focus behind the score, like a real photo
    m = Image.new("L", c.size, 255); md = ImageDraw.Draw(m); fw = s(110 if side == "centre" else 90)
    for x in range(fw):
        a = int(255 * (x / fw) ** 1.3); md.line([(x, 0), (x, c.height)], fill=a)
        if side == "centre": md.line([(c.width - 1 - x, 0), (c.width - 1 - x, c.height)], fill=a)
    top = [(0, 255), (hero * .45, 255), (hero * .97, 0), (H, 0)]
    m = ImageChops.multiply(m, _vfade(c.size, top))
    base.paste(c, (s((W - tw) / 2) if side == "centre" else s(W - tw), 0), m)
    return base.convert("RGBA")


def _shade(im, stops, col=(0, 0, 0)):
    l = Image.new("RGBA", im.size, col + (0,)); l.putalpha(_vfade(im.size, stops)); im.alpha_composite(l)


def tx(im, x, y, t, f, c=WHITE, a="mm", sh=.6):
    """Flat text; only a small soft shadow behind it, never on the letters."""
    bb = ImageDraw.Draw(im).textbbox((s(x), s(y)), t, font=f, anchor=a); p = s(9)
    b = (max(0, int(bb[0]) - p), max(0, int(bb[1]) - p), min(im.width, int(bb[2]) + p), min(im.height, int(bb[3]) + p))
    if b[2] <= b[0] or b[3] <= b[1]: return
    m = Image.new("L", (b[2] - b[0], b[3] - b[1]), 0)
    ImageDraw.Draw(m).text((s(x) - b[0] + 2, s(y) - b[1] + 5), t, font=f, anchor=a, fill=255)
    k = Image.new("RGBA", m.size, (0, 0, 0, 0)); k.putalpha(m.filter(ImageFilter.GaussianBlur(5)).point(lambda v: int(v * sh)))
    im.alpha_composite(k, b[:2]); ImageDraw.Draw(im).text((s(x), s(y)), t, font=f, anchor=a, fill=c)


def fit(t, mk, z, w):
    d = ImageDraw.Draw(Image.new("L", (4, 4)))
    while z > 12 and d.textlength(t, font=mk(z)) / 2 > w: z -= 1
    return mk(z)


def tl(t, f): return ImageDraw.Draw(Image.new("L", (4, 4))).textlength(t, font=f) / 2


def sticker(im, logo, cx, cy, box, w=4, name="?"):
    """Big crest with a clean white cut-out edge, so any crest stands out on any colour."""
    if logo is None:
        RC.initials(D(im), cx, cy, name, box * .86, (40, 46, 70)); return
    e = RC.trim(_clean(logo)); k = min(s(box) / e.width, s(box) / e.height); e = e.resize((max(1, int(e.width * k)), max(1, int(e.height * k))), Image.LANCZOS)
    p = s(26); c = Image.new("L", (e.width + 2 * p, e.height + 2 * p), 0); c.paste(e.getchannel("A").point(lambda v: 255 if v > 90 else 0), (p, p))
    o = c.filter(ImageFilter.MaxFilter(2 * int(s(w)) + 1)).filter(ImageFilter.GaussianBlur(1.5))
    x, y = int(s(cx) - c.width / 2), int(s(cy) - c.height / 2)
    x, y = max(0, x), max(0, y)
    sh = Image.new("RGBA", c.size, (0, 0, 0, 0)); sh.putalpha(o.filter(ImageFilter.GaussianBlur(s(8))).point(lambda v: int(v * .8)))
    im.alpha_composite(sh, (x, y + s(6)))
    q = Image.new("RGBA", c.size, (255, 255, 255, 0)); q.putalpha(o); im.alpha_composite(q, (x, y)); im.alpha_composite(e, (x + p, y + p))


def crest(im, logo, cx, cy, box, name="?"):
    """Row crest: plain, with a thin white edge only when the crest is dark."""
    if logo is None:
        RC.initials(D(im), cx, cy, name, box, (70, 76, 100)); return
    logo = _clean(logo); e = RC.trim(logo); a = e.getchannel("A").point(lambda v: 255 if v > 128 else 0)
    lum = ImageStat.Stat(e.convert("L"), a).mean[0] if a.getbbox() else 255
    if lum < 95: sticker(im, logo, cx, cy, box * .93, 1.6, name)
    else: RC.paste_logo(im, logo, cx, cy, box, shadow=False)


def _badge(im, lg, fetch, cx, cy, box=92):
    """White rounded badge with the league's own logo."""
    d = ImageDraw.Draw(im); b = box / 2
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle([s(cx - b), s(cy - b + 5), s(cx + b), s(cy + b + 5)], s(20), fill=(0, 0, 0, 170))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(s(7)))); d = ImageDraw.Draw(im)
    d.rounded_rectangle([s(cx - b), s(cy - b), s(cx + b), s(cy + b)], s(20), fill=WHITE)
    import stadium as ST
    logo = fetch(ST.LEAGUE_LOGO.format(id=ST.STYLE[lg]["emblem"]), 400) if fetch else None
    if not RC.paste_logo(im, logo, cx, cy, box * .8, shadow=False):
        ImageDraw.Draw(im).text((s(cx), s(cy)), LABEL[lg][:2], font=AN(box * .4), fill=COL[lg], anchor="mm")


def _mark(im, x=1050, y=34):
    tx(im, x, y, "ARENA", AN(27), YEL, "rm"); tx(im, x - tl("ARENA", AN(27)) - 7, y, "FUTBOL", AN(27), WHITE, "rm")


def _panel(im, lg, x0, y0, x1, y1, r=20):
    p = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(p).rounded_rectangle([s(x0), s(y0), s(x1), s(y1)], s(r), fill=_dark(lg, .17) + (244,))
    im.alpha_composite(p); ImageDraw.Draw(im).rounded_rectangle([s(x0), s(y0), s(x1), s(y1)], s(r), outline=grad(COL[lg], WHITE, .15), width=s(2.5))


def _pill(im, cx, cy, t, z=30, pad=20, bg=YEL, fg=(12, 12, 18), h=None):
    f = AN(z); w = tl(t, f) + 2 * pad; h = h or z * 1.55
    ImageDraw.Draw(im).rounded_rectangle([s(cx - w / 2), s(cy - h / 2), s(cx + w / 2), s(cy + h / 2)], s(9), fill=bg)
    ImageDraw.Draw(im).text((s(cx), s(cy)), t, font=f, fill=fg, anchor="mm")


def _banner_col(lg, name, col, col2, logo):
    c = CLUB.get(name) or LZ.CLUB_BANNER.get(name) or (LZ.banner_colour(col, col2, logo) if col else (LZ._crest_colour(logo) or (26, 28, 36)))
    mx = max(c)
    if LZ.lum(c) > 165: c = grad(c, (0, 0, 0), .38)
    elif 0 < mx < 215 and LZ.lum(c) > 40: c = tuple(min(255, int(v * 215 / mx)) for v in c)
    hue = min(abs(LZ._hue(c) - LZ._hue(COL[lg])), 360 - abs(LZ._hue(c) - LZ._hue(COL[lg])))
    return grad(c, (0, 0, 0), .5) if LZ._sat(c) > .35 and hue < 26 else c


def _name(im, lg, cx, cy, name, logo, col=None, col2=None, seed=5, w=304):
    LZ.brush(im, cx, cy, w, 66, _banner_col(lg, name, col, col2, logo), seed=seed)
    return lambda o: tx(o, cx, cy + 1, name.upper(), fit(name.upper(), AN, 47, w - 30))


def _finish(im, late):
    o = ImageEnhance.Contrast(ImageEnhance.Color(im.convert("RGB")).enhance(1.12)).enhance(1.03).convert("RGBA")
    for f in late: f(o)          # white text goes on last so it stays pure #FFFFFF
    return o.convert("RGB")


def _table(im, lg, rows, fetch, y0, y1, late, featured=(), total=None):
    """Bright, roomy table: coloured place chip, crest, club, P W GD, big yellow points."""
    x0, x1 = 30, 1050; _panel(im, lg, x0, y0, x1, y1); hh = 40; n = len(rows)
    leg = 34; rh = min(92, (y1 - 6 - leg - (y0 + hh)) / n); total = total or n
    C = dict(P=668, W=752, GD=846, PTS=972); d = ImageDraw.Draw(im)
    cp = Image.new("RGBA", im.size, (0, 0, 0, 0)); cd = ImageDraw.Draw(cp)
    cd.rounded_rectangle([s(x0 + 2), s(y0 + 2), s(x1 - 2), s(y0 + hh)], s(18), fill=COL[lg] + (255,)); cd.rectangle([s(x0 + 2), s(y0 + 22), s(x1 - 2), s(y0 + hh)], fill=COL[lg] + (255,))
    im.alpha_composite(cp)
    hf = PO(23)
    late += [lambda o: tx(o, 70, y0 + hh / 2 + 1, "#", hf), lambda o: tx(o, 180, y0 + hh / 2 + 1, "CLUB", hf, a="lm")]
    late += [lambda o, k=k, x=x: tx(o, x, y0 + hh / 2 + 1, k, hf, YEL if k == "PTS" and lg != "ksa.1" else WHITE) for k, x in C.items()]
    zs = set(); z = min(33, rh * .56)
    y = y0 + hh + 3
    for i, r in enumerate(rows):
        cy = y + rh / 2; d = ImageDraw.Draw(im); zone = _zone(lg, r["pos"]); lead = r["pos"] == 1
        l = Image.new("RGBA", (s(x1 - x0 - 12), s(rh - 4)), (0, 0, 0, 0)); ld = ImageDraw.Draw(l)
        if lead:
            for x in range(l.width): ld.line([(x, 0), (x, l.height)], fill=grad(COL[lg], grad(COL[lg], (0, 0, 0), .55), x / l.width) + (255,))
            mk = Image.new("L", l.size, 0); ImageDraw.Draw(mk).rounded_rectangle([0, 0, l.width - 1, l.height - 1], s(8), fill=255); l.putalpha(mk)
        else:
            ld.rounded_rectangle([0, 0, l.width - 1, l.height - 1], s(8), fill=_dark(lg, .40 if i % 2 else .30) + (255,))
        im.alpha_composite(l, (s(x0 + 6), s(y + 2))); d = ImageDraw.Draw(im)
        if r.get("tid") in featured: d.rounded_rectangle([s(x0 + 6), s(y + 2), s(x1 - 6), s(y + rh - 2)], s(8), outline=YEL, width=s(2.2))
        if zone: zs.add(zone)
        b = min(23, rh * .39); d.rounded_rectangle([s(70 - b * 1.12), s(cy - b), s(70 + b * 1.12), s(cy + b)], s(7), fill=ZC[zone] if zone else (92, 98, 122))
        crest(im, fetch(r["logo"], 240) if (fetch and r.get("logo")) else None, 138, cy, min(48, rh * .76), r["team"])
        nm = nice(lg, r["team"]); gd = r.get("gd", 0)
        late.append(lambda o, c=cy, v=str(r["pos"]): tx(o, 70, c + 1, v, AN(z * .86)))
        late.append(lambda o, c=cy, v=nm: tx(o, 180, c + 1, v, fit(v, PO, z, 430), a="lm"))
        for k, v in (("P", str(r["mp"])), ("W", str(r["w"])), ("GD", f"+{gd}" if gd > 0 else str(gd))):
            late.append(lambda o, c=cy, v=v, k=k: tx(o, C[k], c + 1, v, PO(z * .94)))
        late.append(lambda o, c=cy, v=str(r["pts"]): tx(o, C["PTS"], c, v, AN(z * 1.3), YEL))
        y += rh
    lab = LEGEND["uefa"] if lg.startswith("uefa") else LEGEND.get(lg, LEGEND["_"])
    x = 56; ly = y1 - leg / 2 - 1
    for k, t in zip(("ucl", "uel", "po", "rel"), lab):
        if k in zs and t:
            ImageDraw.Draw(im).rounded_rectangle([s(x), s(ly - 8), s(x + 16), s(ly + 8)], s(4), fill=ZC[k])
            late.append(lambda o, x=x, t=t: tx(o, x + 24, ly + 1, t, PO(19), a="lm")); x += 24 + tl(t, PO(19)) + 28
    return x


# ================================================================== look of Dec 29 2026 (Amisha: the dark cards were too dull)
# Bright stadium lit in the two clubs' own colours, very big crests and score, and a clean WHITE table with dark club names.
INK = (14, 18, 34); PALE = (238, 241, 249); PICK = (255, 232, 110)
def deep(lg, k=.42): return grad(COL[lg], (0, 0, 0), k)


def _vivid(c):
    """A club colour bright enough to light half a stadium (black and navy clubs are lifted a little)."""
    mx = max(c)
    if LZ._sat(c) > .4 and 42 < LZ._hue(c) < 78: return (224, 162, 0)      # yellow -> warm gold, never olive
    if LZ._sat(c) < .22: return (92, 100, 124) if LZ.lum(c) < 150 else (150, 160, 186)
    if mx < 205: c = tuple(min(255, int(v * 205 / max(1, mx))) for v in c)
    return grad(c, (0, 0, 0), .26 if LZ.lum(c) > 175 else .14) if LZ.lum(c) > 150 else c


def _stadium(w, h, left, right=None, slant=70):
    """The floodlit stadium photo, recoloured: left half in one colour, right half in the other. Lights stay white."""
    ph = Image.open(os.path.join(HERE, "fa_stadium.jpg")).convert("L")
    k = max(w / ph.width, h / ph.height); ph = ph.resize((int(ph.width * k) + 1, int(ph.height * k) + 1), Image.LANCZOS)
    x = (ph.width - w) // 2; ph = ImageOps.autocontrast(ph.crop((x, 0, x + w, h)), cutoff=1)
    def tone(c):
        dk, md, br = grad(c, (0, 0, 0), .34), grad(c, WHITE, .06), grad(c, WHITE, .55)
        l = [[], [], []]
        for v in range(256):
            q = grad(dk, md, v / 90) if v < 90 else grad(md, br, (v - 90) / 95) if v < 185 else grad(br, WHITE, (v - 185) / 60)
            for j in range(3): l[j].append(q[j])
        return Image.merge("RGB", [ph.point(z) for z in l])
    im = tone(left)
    if right and right != left:
        m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).polygon([(w // 2 + s(slant), 0), (w, 0), (w, h), (w // 2 - s(slant), h)], fill=255)
        im.paste(tone(right), (0, 0), m.filter(ImageFilter.GaussianBlur(1.2)))
    return im


def _page(lg, hero, left=None, right=None):
    """Whole page: league colour below, stadium on top."""
    base = Image.new("RGB", (s(W), s(H))); d = ImageDraw.Draw(base)
    for y in range(base.height): d.line([(0, y), (base.width, y)], fill=grad(COL[lg], deep(lg, .5), y / base.height))
    base.paste(_stadium(s(W), s(hero), left or COL[lg], right), (0, 0)); im = base.convert("RGBA")
    # light behind the crests and the score, so the middle is never dark; the bottom edge melts into the league colour
    a, b = left or COL[lg], right or left or COL[lg]; l = Image.new("RGB", im.size, grad(a, WHITE, .10))
    ImageDraw.Draw(l).polygon([(s(540 + 70), 0), (s(W), 0), (s(W), s(hero)), (s(540 - 70), s(hero))], fill=grad(b, WHITE, .10))
    g = Image.new("L", (270, 338), 0); ImageDraw.Draw(g).ellipse([10, -20, 260, 112], fill=190)
    l.putalpha(g.filter(ImageFilter.GaussianBlur(22)).resize(im.size, Image.BICUBIC)); im.alpha_composite(l)
    f = Image.new("RGBA", (s(W), s(120)), COL[lg] + (0,)); f.putalpha(Image.linear_gradient("L").resize(f.size)); im.alpha_composite(f, (0, s(hero - 120)))
    return im


def _top(im, lg, fetch, left, late, cy=58):
    """Matchweek left, league badge centre, page name right, on small dark plates so they read on any colour."""
    f = AN(28)
    for x0, x1 in ((22, 22 + tl(left, f) + 32), (1058 - tl("FUTBOL ARENA", f) - 40, 1058)):
        p = Image.new("RGBA", (s(x1 - x0), s(46)), (0, 0, 0, 0)); ImageDraw.Draw(p).rounded_rectangle([0, 0, p.width - 1, p.height - 1], s(10), fill=INK + (225,)); im.alpha_composite(p, (s(x0), s(18)))
    w = tl("ARENA", f)
    late += [lambda o: tx(o, 38, 42, left, f, a="lm", sh=0), lambda o: tx(o, 1042, 42, "ARENA", f, YEL, "rm", sh=0), lambda o: tx(o, 1042 - w - 7, 42, "FUTBOL", f, a="rm", sh=0)]
    _badge(im, lg, fetch, 540, cy, 92)


HALF = {"Dortmund": (222, 160, 0), "Al Ittihad": (222, 160, 0), "Hull": (238, 120, 10), "Wolves": (236, 142, 8), "Newcastle": (58, 66, 92), "Valencia": (240, 118, 0), "Fenerbahçe": (18, 52, 156), "Spurs": (30, 48, 140), "Nacional": (116, 48, 158),
        "Al Wasl": (214, 158, 0), "Udinese": (70, 78, 104), "Juventus": (58, 66, 92)}


def _duel_cols(lg, hn, an, L, hc, hc2, ac, ac2):
    """Two clearly different colours for the two halves."""
    def cand(n, c, c2, logo): return [CLUB.get(n) or LZ.CLUB_BANNER.get(n)] + ([LZ.banner_colour(c, c2, logo)] if c else []) + [LZ._crest_colour(logo) if logo else None, c2, c]
    far = lambda a, b: sum(abs(x - y) for x, y in zip(a, b)) > 125
    # black / grey clubs: their accent colour first, so no half of the picture is ever grey when the club has a real colour
    order = lambda n, cs: ([HALF[n]] if n in HALF else []) + sorted((_vivid(c) for c in cs if c), key=lambda c: LZ._sat(c) < .35)
    A = order(hn, cand(hn, hc, hc2, L["hlogo"])) or [COL[lg]]; B = order(an, cand(an, ac, ac2, L["alogo"])) or [INK]
    a = A[0]; b = next((c for c in B if far(a, c)), None)
    if b is None: b = next((c for c in ((30, 44, 104), (196, 24, 40), COL[lg]) if far(a, c)), (92, 100, 124))
    return a, b


def _name2(im, cx, cy, name, col, seed, w=344):
    """Club name: white on one solid paint stroke, a deep shade of the club's colour."""
    d = grad(col, (0, 0, 0), .62)
    LZ.brush(im, cx, cy + 5, w, 80, grad(d, (0, 0, 0), .7), seed=seed); LZ.brush(im, cx, cy, w, 78, d, seed=seed)
    return lambda o: tx(o, cx, cy + 1, name.upper(), fit(name.upper(), AN, 54, w - 52), sh=.35)


def _duel(im, lg, fetch, h, a, late, mid):
    """Two huge crests, names below, `mid` drawn between them. h/a: dict(name, logo image, half colour)"""
    for cx, q in ((196, h), (884, a)): sticker(im, q["logo"], cx, 212, 262, 5, q["name"])
    late += [_name2(im, 196, 402, h["name"], h["col"], 5), _name2(im, 884, 402, a["name"], a["col"], 9)]
    mid()


def _band(im, y0, y1, a=205):
    l = Image.new("RGBA", (s(W), s(y1 - y0)), INK + (a,)); im.alpha_composite(l, (0, s(y0)))


def _shadow_card(im, x0, y0, x1, y1, r=20, fill=WHITE):
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle([s(x0), s(y0 + 8), s(x1), s(y1 + 8)], s(r), fill=(0, 0, 0, 150))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(s(9)))); ImageDraw.Draw(im).rounded_rectangle([s(x0), s(y0), s(x1), s(y1)], s(r), fill=fill)


def crest_w(im, logo, cx, cy, box, name="?"):
    """Crest on a white row: a thin dark edge only for pale crests."""
    if logo is None: RC.initials(D(im), cx, cy, name, box, (70, 76, 100)); return
    e = RC.trim(_clean(logo)); al = e.getchannel("A").point(lambda v: 255 if v > 128 else 0)
    if al.getbbox() and ImageStat.Stat(e.convert("L"), al).mean[0] > 205:
        k = s(box * .94) / max(e.size); q = e.resize((max(1, int(e.width * k)), max(1, int(e.height * k))), Image.LANCZOS); p = 8
        m = Image.new("L", (q.width + 2 * p, q.height + 2 * p), 0); m.paste(q.getchannel("A"), (p, p)); m = m.filter(ImageFilter.MaxFilter(7))
        b = Image.new("RGBA", m.size, (60, 68, 92, 0)); b.putalpha(m); xy = (int(s(cx) - m.width / 2), int(s(cy) - m.height / 2)); im.alpha_composite(b, xy); im.alpha_composite(q, (xy[0] + p, xy[1] + p)); return
    RC.paste_logo(im, e, cx, cy, box, shadow=False)


def _table2(im, lg, rows, fetch, y0, y1, late, title=None, featured=(), note=None, rmax=92):
    """White table: league-colour bar with the title and column names, coloured place block, dark names, yellow points on a deep column."""
    x0, x1, hh, leg = 22, 1058, 62, 38; n = len(rows); rh = min(rmax, (y1 - leg - y0 - hh) / n); yb = y0 + hh + rh * n; C = dict(P=690, W=774, GD=868)
    px0 = 938; _shadow_card(im, x0, y0, x1, yb, 18)
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay); bar = deep(lg, .5)
    d.rectangle([s(x0), s(y0), s(x1), s(y0 + hh)], fill=bar + (255,)); zs = set()
    for i, r in enumerate(rows):
        y = y0 + hh + i * rh; z = _zone(lg, r["pos"]); z and zs.add(z); hot = r.get("tid") in featured
        if r["pos"] == 1 and not hot:
            for x in range(s(x0), s(px0)): d.line([(x, s(y)), (x, s(y + rh))], fill=grad(COL[lg], grad(COL[lg], WHITE, .22), (x - s(x0)) / s(px0 - x0)) + (255,))
        else: d.rectangle([s(x0), s(y), s(px0), s(y + rh)], fill=(PICK if hot else PALE if i % 2 else WHITE) + (255,))
        d.rectangle([s(x0), s(y), s(x0 + 74), s(y + rh) - 2], fill=(ZC[z] if z else (112, 120, 146)) + (255,))
    d.rectangle([s(px0), s(y0 + hh), s(x1), s(yb)], fill=deep(lg, .62) + (255,))
    for i in range(1, n): d.line([s(px0), s(y0 + hh + i * rh), s(x1), s(y0 + hh + i * rh)], fill=grad(deep(lg, .62), WHITE, .16) + (255,), width=2)
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rounded_rectangle([s(x0), s(y0), s(x1), s(yb)], s(18), fill=255); im.paste(lay, (0, 0), m)
    cy = y0 + hh / 2 + 1; hf = AN(29)
    if title:
        a, b = title; z = 42
        while tl(a + " " + b, AN(z)) > 560: z -= 1
        late += [lambda o: tx(o, x0 + 24, cy, a, AN(z), a="lm", sh=0), lambda o: tx(o, x0 + 24 + tl(a + " ", AN(z)), cy, b, AN(z), YEL, "lm", sh=0)]
    else: late += [lambda o: tx(o, x0 + 37, cy, "#", hf, sh=0), lambda o: tx(o, 184, cy, "CLUB", hf, a="lm", sh=0)]
    late += [lambda o, k=k, x=x: tx(o, x, cy, k, hf, sh=0) for k, x in C.items()] + [lambda o: tx(o, (px0 + x1) / 2, cy, "PTS", hf, YEL, sh=0)]
    z = min(37, rh * .54)
    for i, r in enumerate(rows):
        c = y0 + hh + (i + .5) * rh; hot = r.get("tid") in featured; led = r["pos"] == 1 and not hot; ink = WHITE if led else INK
        lo = fetch(r["logo"], 240) if (fetch and r.get("logo")) else None; bx = min(58, rh * .8)
        if led: ImageDraw.Draw(im).ellipse([s(140 - bx * .58), s(c - bx * .58), s(140 + bx * .58), s(c + bx * .58)], fill=WHITE)
        crest_w(im, lo, 140, c, bx * (.84 if led else 1), r["team"]); gd = r.get("gd", 0); nm = nice(lg, r["team"])
        late.append(lambda o, c=c, v=str(r["pos"]): tx(o, x0 + 37, c, v, AN(z * 1.06), sh=0))
        late.append(lambda o, c=c, v=nm, k=ink: tx(o, 184, c + 1, v, fit(v, PO, z, 450), k, "lm", sh=0))
        for q, v in (("P", str(r["mp"])), ("W", str(r["w"]))): late.append(lambda o, c=c, v=v, q=q, k=ink: tx(o, C[q], c + 1, v, PO(z * .92), k, sh=0))
        g = WHITE if led else (0, 134, 66) if gd > 0 else (208, 22, 40) if gd < 0 else INK
        late.append(lambda o, c=c, v=f"+{gd}" if gd > 0 else str(gd), g=g: tx(o, C["GD"], c + 1, v, PO(z * .92), g, sh=0))
        late.append(lambda o, c=c, v=str(r["pts"]): tx(o, (px0 + x1) / 2, c, v, AN(z * 1.36), YEL, sh=0))
    lab = LEGEND["uefa"] if lg.startswith("uefa") else LEGEND.get(lg, LEGEND["_"]); x = 32; ly = yb + leg / 2 + 3
    for k, t in zip(("ucl", "uel", "po", "rel"), lab):
        if k in zs and t:
            ImageDraw.Draw(im).rounded_rectangle([s(x), s(ly - 9), s(x + 18), s(ly + 9)], s(4), fill=ZC[k], outline=WHITE, width=3)
            late.append(lambda o, x=x, t=t: tx(o, x + 26, ly + 1, t, PO(21), a="lm")); x += 26 + tl(t, PO(21)) + 28
    if note: late.append(lambda o: tx(o, 1048, ly + 1, note, PO(21), YEL, "rm"))
    return yb


# ------------------------------------------------------------------ match + top 10
def render_fa(lg, rows, match, fetch, mw, n=10):
    late = []; wk = f"{'MATCHDAY' if lg.startswith('uefa') else 'MATCHWEEK'} {mw}" if mw else LABEL[lg]; note = f"Places {n + 1}–{len(rows)} in the comments" if len(rows) > n else None
    if not match:
        im = _page(lg, 420); _head(im, lg, fetch, LABEL[lg], "TABLE", late, wk)
        _table2(im, lg, rows[:n], fetch, 262, 1342, late, None, (), note); return _finish(im, late)
    m = match; hn, an = nice(lg, m["home"]), nice(lg, m["away"]); L = {k: (fetch(m.get(k), 500) if (fetch and m.get(k)) else None) for k in ("hlogo", "alogo")}
    ca, cb = _duel_cols(lg, hn, an, L, m.get("hcol"), m.get("hcol2"), m.get("acol"), m.get("acol2"))
    im = _page(lg, 640, ca, cb); _top(im, lg, fetch, wk, late)
    hl, al = F2._scorer_lines(m) if "goals" in m else (m.get("hgoals", []), m.get("agoals", []))
    fx = lambda l: [t.replace("'+", "+") for t in l]; hl, al = RC.pack_goals(fx(hl)), RC.pack_goals(fx(al)); k = max(len(hl), len(al)); lh = 40 if k <= 2 else 35; y1 = 456 + (k * lh + 18 if k else 0)
    if k: _band(im, 456, y1)
    def mid():
        sc = [str(m["hs"]), str(m["as_"])]; z = 236 if max(map(len, sc)) == 1 else 170; g = max(tl(q, AN(z)) for q in sc)
        late.extend([lambda o: tx(o, 540 - 34 - g / 2, 246, sc[0], AN(z), sh=.45), lambda o: tx(o, 540 + 34 + g / 2, 246, sc[1], AN(z), sh=.45), lambda o: ImageDraw.Draw(o).rounded_rectangle([s(521), s(240), s(559), s(258)], s(4), fill=WHITE)])
        _pill(im, 540, 404, "FULL-TIME", 38, 22)
    _duel(im, lg, fetch, dict(name=hn, logo=L["hlogo"], col=ca), dict(name=an, logo=L["alogo"], col=cb), late, mid)
    for i in range(k):
        yy = 456 + 9 + (i + .5) * lh
        for l, x, a in ((hl, 516, "rm"), (al, 564, "lm")):
            if i < len(l): late.append(lambda o, t=l[i], yy=yy, x=x, a=a: tx(o, x, yy, t, fit(t, PO, 30 if k <= 2 else 26, 486), a=a, sh=0))
    if k: late.append(lambda o: ImageDraw.Draw(o).rounded_rectangle([s(538), s(470), s(542), s(y1 - 14)], s(2), fill=YEL))
    t = (LABEL[lg], "TABLE"); _table2(im, lg, rows[:n], fetch, y1 + 14, 1346, late, t, (m.get("hid"), m.get("aid")) if m.get("hid") else (), note)
    return _finish(im, late)


def _head(im, lg, fetch, t1, t2, late, wk=None):
    """Header of the full table and the fixtures: stadium in the league colour, league badge, two big lines, bright trophy."""
    try:
        ph = _photo(lg); y0 = TY[lg] * 2; k = 300 / 320; c = ph.crop((0, y0 - 60, ph.width, min(ph.height, y0 + 640))); c = c.resize((s(320), int(c.height * s(320) / c.width)), Image.LANCZOS)
        c = ImageEnhance.Brightness(c.filter(ImageFilter.UnsharpMask(2, 60, 2))).enhance(1.25); l = c.convert("L").point(lambda v: max(0, min(255, int((v - 58) * 2.6)))).filter(ImageFilter.GaussianBlur(2))
        e = Image.new("L", c.size, 0); ImageDraw.Draw(e).rectangle([s(26), s(10), c.width - s(26), c.height], fill=255); l = ImageChops.multiply(l, e.filter(ImageFilter.GaussianBlur(s(12))))
        h = s(250); im.paste(c.crop((0, 0, c.width, h)), (s(748), 0), l.crop((0, 0, c.width, h)))
    except (OSError, KeyError): pass
    _shade(im, [(0, 90), (150, 60), (250, 40), (300, 0)], INK); _badge(im, lg, fetch, 98, 128, 140)
    f = AN(28); w = tl("FUTBOL ARENA", f) + 40; p = Image.new("RGBA", (s(w), s(46)), (0, 0, 0, 0)); ImageDraw.Draw(p).rounded_rectangle([0, 0, p.width - 1, p.height - 1], s(10), fill=INK + (225,)); im.alpha_composite(p, (s(1058 - w), s(14)))
    a = tl("ARENA", f)
    late += [lambda o: tx(o, 1042, 38, "ARENA", f, YEL, "rm", sh=0), lambda o: tx(o, 1042 - a - 7, 38, "FUTBOL", f, a="rm", sh=0),
             lambda o: tx(o, 192, 80, t1, fit(t1, AN, 92, 570), a="lm"), lambda o: tx(o, 192, 182, t2, fit(t2, AN, 92, 640), YEL, "lm")]


def render_fa_rest(lg, rows, fetch, start, mw):
    late = []; im = _page(lg, 420); w = f"{'MATCHDAY' if lg.startswith('uefa') else 'MATCHWEEK'} {mw}"
    _head(im, lg, fetch, LABEL[lg], f"PLACES {start}–{len(rows)}" if start > 1 else f"AFTER {w}", late)
    _table2(im, lg, rows[start - 1:], fetch, 254, 1344, late, None, (), None, 101); return _finish(im, late)


# ------------------------------------------------------------------ fixtures, results so far, results
def render_fa_fixtures(lg, ms, mw, mode, tzinfo, zone, fetch):
    late = []; im = _page(lg, 420); done = all(m.get("score") for m in ms)
    kind = "FIXTURES" if mode == "fixtures" else "RESULTS" if (mode == "results" or done) else "RESULTS SO FAR"
    _head(im, lg, fetch, f"{'MATCHDAY' if lg.startswith('uefa') else 'MATCHWEEK'} {mw}" if mw else ("KNOCKOUTS" if lg.startswith("uefa") else "THIS MATCHWEEK"), kind, late)
    days = []
    for m in ms:
        k = m["t"].astimezone(tzinfo).date()
        if not days or days[-1][0] != k: days.append((k, []))
        days[-1][1].append(m)
    y, bot, dh = 252, 1302, 50; rh = min(130, (bot - y - (dh + 8) * len(days)) / len(ms)); z = min(48, rh * .5)
    y += max(0, (bot - y - (dh + 8) * len(days) - rh * len(ms)) / 2) * .35
    for k, lst in days:
        ImageDraw.Draw(im).rounded_rectangle([s(22), s(y), s(1058), s(y + dh)], s(10), fill=INK)
        late.append(lambda o, y=y, t=f"{k:%A} {k.day} {k:%B}".upper(): tx(o, 540, y + dh / 2, t, AN(33), YEL, sh=0)); y += dh + 4
        for m in lst:
            cy = y + rh / 2; ImageDraw.Draw(im).rounded_rectangle([s(22), s(y + 3), s(1058), s(y + rh - 3)], s(12), fill=WHITE); c = min(92, rh * .8)
            for kk, cx, nm in (("hl", 80, "h"), ("al", 1000, "a")): crest_w(im, fetch(m.get(kk), 300) if (fetch and m.get(kk)) else None, cx, cy, c, m[nm])
            hn, an = nice(lg, m["h"]).upper(), nice(lg, m["a"]).upper(); nx = 80 + c / 2 + 16
            late += [lambda o, c=cy, t=hn, nx=nx: tx(o, nx, c, t, fit(t, AN, z, 440 - nx), INK, "lm", sh=0), lambda o, c=cy, t=an, nx=nx: tx(o, 1080 - nx, c, t, fit(t, AN, z, 440 - nx), INK, "rm", sh=0)]
            bh = min(78, rh * .74); sc = m.get("score"); t = sc.replace(" ", "").replace("-", " - ") if sc else "TBC" if m.get("tbd") else m["t"].astimezone(tzinfo).strftime("%H:%M")
            ImageDraw.Draw(im).rounded_rectangle([s(456), s(cy - bh / 2), s(624), s(cy + bh / 2)], s(10), fill=deep(lg, .5) if sc else YEL)
            late.append(lambda o, c=cy, t=t, f=fit(t, AN, bh * .74, 148), q=WHITE if sc else INK: ImageDraw.Draw(o).text((s(540), s(c)), t, font=f, fill=q, anchor="mm")); y += rh
        y += 4
    late.append(lambda o: tx(o, 540, 1326, ("DATES IN " if mode == "results" or done else "KICK-OFF TIMES: ") + zone.upper(), PO(24))); return _finish(im, late)


# ------------------------------------------------------------------ match preview
def render_preview(lg, big, others, rows_by, form, mw, tz, tzname, fetch):
    late = []; h, a = big["h"], big["a"]; hn, an = nice(lg, h["name"]), nice(lg, a["name"]); L = {k: (fetch(x["logo"], 500) if (fetch and x.get("logo")) else None) for k, x in (("hlogo", h), ("alogo", a))}
    ca, cb = _duel_cols(lg, hn, an, L, h.get("col"), h.get("col2"), a.get("col"), a.get("col2")); im = _page(lg, 640, ca, cb)
    _top(im, lg, fetch, f"MATCHWEEK {mw}" if mw else "MATCH PREVIEW", late); k = big["t"].astimezone(tz); _band(im, 456, 506)
    def mid():
        late.append(lambda o: tx(o, 540, 244, "VS", AN(176), sh=.45)); _pill(im, 540, 404, f"{k:%a} {k.day} {k:%b}".upper() + ("" if big["tbd"] else f"  {k:%H:%M}"), 36, 18)
    _duel(im, lg, fetch, dict(name=hn, logo=L["hlogo"], col=ca), dict(name=an, logo=L["alogo"], col=cb), late, mid)
    v = " • ".join(x for x in (big["venue"], tzname) if x); late.append(lambda o: tx(o, 540, 481, v, fit(v, PO, 27, 1000), sh=0))
    y0 = 520; _shadow_card(im, 22, y0, 1058, y0 + 252, 18); R = [rows_by.get(h["tid"]), rows_by.get(a["tid"])]
    def o_(n): return f"{n}{'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"
    for i, (lab, f) in enumerate((("POSITION", lambda r: o_(r["pos"]).upper()), ("POINTS", lambda r: str(r["pts"])), ("GOAL DIFFERENCE", lambda r: f"+{r['gd']}" if r["gd"] > 0 else str(r["gd"])), ("LAST 5", None))):
        yc = y0 + 34 + i * 61.5
        if i % 2: ImageDraw.Draw(im).rectangle([s(22), s(yc - 30), s(1058), s(yc + 31) - (0 if i < 3 else s(18))], fill=PALE)
        if i == 3: ImageDraw.Draw(im).rounded_rectangle([s(22), s(yc - 2), s(1058), s(y0 + 252)], s(18), fill=PALE)
        late.append(lambda o, yc=yc, lab=lab: tx(o, 540, yc + 1, lab, PO(26), (84, 92, 118), sh=0))
        for x, r in zip((196, 884), R):
            if f and r: late.append(lambda o, yc=yc, x=x, v=f(r): tx(o, x, yc, v, AN(48), INK, sh=0))
        if not f:
            for cx, sd in ((196, h), (884, a)):
                fm = form.get(sd["tid"]) or []
                for j, r in enumerate(fm):
                    x = cx + (j - (len(fm) - 1) / 2) * 54; ImageDraw.Draw(im).rounded_rectangle([s(x - 23), s(yc - 23), s(x + 23), s(yc + 23)], s(8), fill={"W": (12, 160, 72), "D": (112, 120, 146)}.get(r, (222, 30, 44)))
                    late.append(lambda o, x=x, r=r, yc=yc: tx(o, x, yc, r, AN(29), sh=0))
    rs = others[:9]; ty = y0 + 290
    if rs:
        t1, t2 = "ALSO THIS ", "MATCHWEEK"; x = 540 - tl(t1 + t2, AN(46)) / 2
        late += [lambda o: tx(o, x, ty, t1, AN(46), a="lm"), lambda o: tx(o, x + tl(t1, AN(46)), ty, t2, AN(46), YEL, "lm")]; y = ty + 34; rh = min(124, (1340 - y) / len(rs))
        for m in rs:
            cy = y + rh / 2; ImageDraw.Draw(im).rounded_rectangle([s(22), s(y + 2), s(1058), s(y + rh - 3)], s(10), fill=WHITE); k = m["t"].astimezone(tz); z = min(40, rh * .54)
            for cx, sd in ((64, m["h"]), (1016, m["a"])): crest_w(im, fetch(sd["logo"], 200) if (fetch and sd.get("logo")) else None, cx, cy, min(66, rh * .78), sd["name"])
            late += [lambda o, c=cy, t=nice(lg, m["h"]["name"]), z=z: tx(o, 110, c, t, fit(t, PO, z, 330), INK, "lm", sh=0), lambda o, c=cy, t=nice(lg, m["a"]["name"]), z=z: tx(o, 970, c, t, fit(t, PO, z, 330), INK, "rm", sh=0)]
            t = f"{k:%a}".upper() + (" TBC" if m["tbd"] else f" {k:%H:%M}"); ImageDraw.Draw(im).rounded_rectangle([s(450), s(cy - rh * .36), s(630), s(cy + rh * .36)], s(8), fill=YEL)
            late.append(lambda o, c=cy, t=t: ImageDraw.Draw(o).text((s(540), s(c)), t, font=fit(t, AN, rh * .5, 164), fill=INK, anchor="mm")); y += rh
    return _finish(im, late)
