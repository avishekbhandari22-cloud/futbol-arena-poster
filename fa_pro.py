"""Futbol Arena house look for EVERY post (Dec 25 2026; Amisha: "100% of the standard, same level as Infinite Sport
and Sports Premier"). League trophy photo behind the match, Anton headlines, Poppins text, flat pure white score,
club names on brush banners in club colours, bright yellow points. No chrome, no glitter.

render_fa(lg, rows, match, fetch, mw)            match + top 10
render_fa_rest(lg, rows, fetch, start, mw)       places start..end (comment picture; start=1 = full table)
render_fa_fixtures(lg, ms, mw, mode, tz, zone, fetch)   fixtures / results so far / results
render_preview(lg, big, others, rows_by, form, mw, tz, tzname, fetch)
All return RGB 2160x2700 (layout written in 1080x1350 units). Trophy photos: trophies/<league>.jpg."""
import os
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageStat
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


# ------------------------------------------------------------------ match + top 10
def render_fa(lg, rows, match, fetch, mw, n=10):
    late = []; hero = 520
    im = _canvas(lg, hero); _shade(im, [(0, 70), (90, 10), (200, 40), (420, 105), (600, 90), (H, 60)])
    _badge(im, lg, fetch, 540, 62); _mark(im)
    wk = f"{'MATCHDAY' if lg.startswith('uefa') else 'MATCHWEEK'} {mw}" if mw else ""
    late.append(lambda o: tx(o, 34, 34, wk, AN(27), a="lm"))
    ty = 600
    if match:
        m = match; hn, an = nice(lg, m["home"]), nice(lg, m["away"])
        L = {k: (fetch(m.get(k), 500) if (fetch and m.get(k)) else None) for k in ("hlogo", "alogo")}
        sticker(im, L["hlogo"], 190, 208, 206, name=hn); sticker(im, L["alogo"], 890, 208, 206, name=an)
        late += [lambda o: tx(o, 432, 226, str(m["hs"]), AN(186)), lambda o: tx(o, 648, 226, str(m["as_"]), AN(186)),
                 lambda o: ImageDraw.Draw(o).rounded_rectangle([s(518), s(222), s(562), s(238)], s(4), fill=WHITE)]
        _pill(im, 540, 370, "FULL-TIME", 30)
        late += [_name(im, lg, 190, 370, hn, L["hlogo"], m.get("hcol"), m.get("hcol2"), 5), _name(im, lg, 890, 370, an, L["alogo"], m.get("acol"), m.get("acol2"), 9)]
        hl, al = F2._scorer_lines(m) if "goals" in m else (m.get("hgoals", []), m.get("agoals", []))
        fx = lambda l: [t.replace("'+", "+") for t in l]   # 45'+1' -> 45+1'
        hl, al = RC.pack_goals(fx(hl)), RC.pack_goals(fx(al)); k = max(len(hl), len(al)); lh = 34 if k <= 3 else 30
        for i in range(k):
            yy = 430 + i * lh
            if i < len(hl): late.append(lambda o, t=hl[i], yy=yy: tx(o, 512, yy, t, fit(t, PO, 25 if k <= 3 else 22, 470), a="rm"))
            if i < len(al): late.append(lambda o, t=al[i], yy=yy: tx(o, 568, yy, t, fit(t, PO, 25 if k <= 3 else 22, 470), a="lm"))
        if k: late.append(lambda o: ImageDraw.Draw(o).rounded_rectangle([s(538), s(430 - 12), s(542), s(430 + (k - 1) * lh + 12)], s(2), fill=YEL))
        ty = 430 + max(k, 1) * lh + 22 if k else 446
    a, b = f"{LABEL[lg]} ", "TABLE"; z = 50
    while tl(a + b, AN(z)) > 900: z -= 2
    x = 540 - tl(a + b, AN(z)) / 2
    late += [lambda o: tx(o, x, ty + 12, a, AN(z), a="lm"), lambda o: tx(o, x + tl(a, AN(z)), ty + 12, b, AN(z), YEL, "lm")]
    end = _table(im, lg, rows[:n], fetch, ty + 50, 1330, late, (match["hid"], match["aid"]) if match and match.get("hid") else (), len(rows))
    if len(rows) > n: late.append(lambda o: tx(o, 1026, 1330 - 18, f"Places {n + 1}–{len(rows)} in the comments", PO(19), a="rm"))
    return _finish(im, late)


def _side_head(im, lg, fetch, t1, t2, late):
    """Header used by the full table and the fixtures: league badge + two big lines, trophy on the right."""
    _badge(im, lg, fetch, 92, 116, 118)
    late += [lambda o: tx(o, 172, 42, LABEL[lg], PO(28), a="lm"),
             lambda o: tx(o, 170, 100, t1, fit(t1, AN, 78, 590), a="lm"), lambda o: tx(o, 170, 186, t2, fit(t2, AN, 78, 590), YEL, "lm")]
    w = tl("FUTBOL ARENA", AN(27)); p = Image.new("RGBA", (s(w + 30), s(44)), (0, 0, 0, 0))
    ImageDraw.Draw(p).rounded_rectangle([0, 0, p.width - 1, p.height - 1], s(10), fill=(0, 0, 0, 165)); im.alpha_composite(p, (s(1064 - w - 28), s(12)))
    _mark(im)


def render_fa_rest(lg, rows, fetch, start, mw):
    late = []; im = _canvas(lg, 560, "right"); _shade(im, [(0, 25), (230, 30), (400, 70), (H, 70)])
    _side_head(im, lg, fetch, "LEAGUE TABLE", f"PLACES {start}–{len(rows)}" if start > 1 else f"AFTER {'MATCHDAY' if lg.startswith('uefa') else 'MATCHWEEK'} {mw}", late)
    k = len(rows) - start + 1
    _table(im, lg, rows[start - 1:], fetch, 246, min(1330, 246 + 80 + k * 92), late, (), len(rows))
    return _finish(im, late)


# ------------------------------------------------------------------ fixtures, results so far, results
def render_fa_fixtures(lg, ms, mw, mode, tzinfo, zone, fetch):
    late = []; im = _canvas(lg, 560, "right"); _shade(im, [(0, 25), (230, 30), (400, 70), (H, 70)])
    done = all(m.get("score") for m in ms)
    kind = "FIXTURES" if mode == "fixtures" else "RESULTS" if (mode == "results" or done) else "RESULTS SO FAR"
    _side_head(im, lg, fetch, f"{'MATCHDAY' if lg.startswith('uefa') else 'MATCHWEEK'} {mw}" if mw else ("KNOCKOUTS" if lg.startswith("uefa") else "THIS MATCHWEEK"), kind, late)
    days = []
    for m in ms:
        k = m["t"].astimezone(tzinfo).date()
        if not days or days[-1][0] != k: days.append((k, []))
        days[-1][1].append(m)
    y, bot, dh = 246, 1296, 46
    rh = min(112 if len(ms) > 7 else 142, (bot - y - (dh + 8) * len(days)) / len(ms)); z = min(48, rh * .52)
    y += max(0, (bot - y - (dh + 8) * len(days) - rh * len(ms)) / 2) * .35
    for k, lst in days:
        d = ImageDraw.Draw(im); d.rounded_rectangle([s(30), s(y), s(1050), s(y + dh)], s(10), fill=COL[lg])
        late.append(lambda o, y=y, t=f"{k:%A} {k.day} {k:%B}".upper(): tx(o, 540, y + dh / 2, t, AN(30)))
        y += dh + 4
        for m in lst:
            cy = y + rh / 2
            p = Image.new("RGBA", (s(1020), s(rh - 6)), (0, 0, 0, 0)); ImageDraw.Draw(p).rounded_rectangle([0, 0, p.width - 1, p.height - 1], s(12), fill=_dark(lg, .26) + (246,), outline=grad(COL[lg], WHITE, .12) + (255,), width=s(1.5))
            im.alpha_composite(p, (s(30), s(y + 3))); c = min(92, rh * .78)
            crest(im, fetch(m.get("hl"), 300) if (fetch and m.get("hl")) else None, 84, cy, c, m["h"]); crest(im, fetch(m.get("al"), 300) if (fetch and m.get("al")) else None, 996, cy, c, m["a"])
            hn, an = nice(lg, m["h"]).upper(), nice(lg, m["a"]).upper()
            nx = 84 + c / 2 + 14; late += [lambda o, c=cy, t=hn, nx=nx: tx(o, nx, c, t, fit(t, AN, z, 446 - nx), a="lm"), lambda o, c=cy, t=an, nx=nx: tx(o, 1080 - nx, c, t, fit(t, AN, z, 446 - nx), a="rm")]
            bh = min(72, rh * .7); sc = m.get("score")
            t = sc.replace(" ", "").replace("-", " - ") if sc else "TBC" if m.get("tbd") else m["t"].astimezone(tzinfo).strftime("%H:%M")
            ImageDraw.Draw(im).rounded_rectangle([s(464), s(cy - bh / 2), s(616), s(cy + bh / 2)], s(10), fill=WHITE if sc else YEL)
            late.append(lambda o, c=cy, t=t, f=fit(t, AN, bh * .72, 134): ImageDraw.Draw(o).text((s(540), s(c)), t, font=f, fill=(12, 12, 20), anchor="mm"))
            y += rh
        y += 4
    late.append(lambda o: tx(o, 540, 1322, ("DATES IN " if mode == "results" or done else "KICK-OFF TIMES: ") + zone.upper(), PO(22)))
    return _finish(im, late)


# ------------------------------------------------------------------ match preview
def render_preview(lg, big, others, rows_by, form, mw, tz, tzname, fetch):
    late = []; im = _canvas(lg, 520); _shade(im, [(0, 70), (90, 10), (200, 40), (420, 105), (600, 90), (H, 60)])
    _badge(im, lg, fetch, 540, 62); _mark(im)
    late += [lambda o: tx(o, 34, 34, f"MATCHWEEK {mw}" if mw else "MATCH PREVIEW", AN(27), a="lm"), lambda o: tx(o, 34, 72, "BIG MATCH", AN(27), YEL, "lm")]
    h, a = big["h"], big["a"]; hn, an = nice(lg, h["name"]), nice(lg, a["name"])
    lh, la = (fetch(x["logo"], 500) if (fetch and x.get("logo")) else None for x in (h, a))
    sticker(im, lh, 190, 208, 206, name=hn); sticker(im, la, 890, 208, 206, name=an)
    late.append(lambda o: tx(o, 540, 232, "VS", AN(150)))
    late += [_name(im, lg, 190, 370, hn, lh, h.get("col"), h.get("col2"), 5), _name(im, lg, 890, 370, an, la, a.get("col"), a.get("col2"), 9)]
    k = big["t"].astimezone(tz)
    _pill(im, 540, 366, f"{k:%a} {k.day} {k:%b}".upper() + ("" if big["tbd"] else f"  {k:%H:%M}"), 33)
    late.append(lambda o: tx(o, 540, 424, " • ".join(x for x in (big["venue"], tzname) if x), fit(" • ".join(x for x in (big["venue"], tzname) if x), PO, 24, 900)))
    y0 = 456; _panel(im, lg, 30, y0, 1050, y0 + 218)
    def o_(n): return f"{n}{'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"
    R = [rows_by.get(h["tid"]), rows_by.get(a["tid"])]
    gd = lambda r: f"+{r['gd']}" if r["gd"] > 0 else str(r["gd"])
    for i, (lab, f) in enumerate((("POSITION", lambda r: o_(r["pos"]).upper()), ("POINTS", lambda r: str(r["pts"])), ("GOAL DIFFERENCE", gd))):
        yc = y0 + 32 + i * 51
        if i: ImageDraw.Draw(im).line([s(60), s(yc - 25), s(1020), s(yc - 25)], fill=grad(_dark(lg), WHITE, .22), width=2)
        late.append(lambda o, yc=yc, lab=lab: tx(o, 540, yc, lab, PO(24)))
        for x, r in zip((190, 890), R):
            if r: late.append(lambda o, yc=yc, x=x, v=f(r): tx(o, x, yc, v, AN(40), YEL))
    yc = y0 + 32 + 3 * 51; ImageDraw.Draw(im).line([s(60), s(yc - 25), s(1020), s(yc - 25)], fill=grad(_dark(lg), WHITE, .22), width=2)
    late.append(lambda o: tx(o, 540, yc + 3, "LAST 5", PO(24)))
    for cx, sd in ((190, h), (890, a)):
        fm = form.get(sd["tid"]) or []
        for j, r in enumerate(fm):
            x = cx + (j - (len(fm) - 1) / 2) * 48; c = {"W": (20, 168, 78), "D": (112, 120, 136)}.get(r, (222, 34, 46))
            ImageDraw.Draw(im).rounded_rectangle([s(x - 20), s(yc - 17), s(x + 20), s(yc + 23)], s(8), fill=c)
            late.append(lambda o, x=x, r=r: tx(o, x, yc + 3, r, AN(25)))
    rs = others[:9]; ty = y0 + 262
    if rs:
        t1, t2 = "ALSO THIS ", "MATCHWEEK"; x = 540 - tl(t1 + t2, AN(44)) / 2
        late += [lambda o: tx(o, x, ty, t1, AN(44), a="lm"), lambda o: tx(o, x + tl(t1, AN(44)), ty, t2, AN(44), YEL, "lm")]
        y = ty + 38; rh = min(74, (1332 - y) / len(rs))
        for m in rs:
            cy = y + rh / 2; p = Image.new("RGBA", (s(1020), s(rh - 5)), (0, 0, 0, 0)); ImageDraw.Draw(p).rounded_rectangle([0, 0, p.width - 1, p.height - 1], s(10), fill=_dark(lg, .32) + (246,))
            im.alpha_composite(p, (s(30), s(y + 2))); k = m["t"].astimezone(tz); z = rh * .5
            for cx, sd in ((70, m["h"]), (1010, m["a"])): crest(im, fetch(sd["logo"], 200) if (fetch and sd.get("logo")) else None, cx, cy, rh * .72, sd["name"])
            late += [lambda o, c=cy, t=nice(lg, m["h"]["name"]): tx(o, 104, c, t, fit(t, PO, z, 320), a="lm"), lambda o, c=cy, t=nice(lg, m["a"]["name"]): tx(o, 976, c, t, fit(t, PO, z, 320), a="rm")]
            t = f"{k:%a}".upper() + (" TBC" if m["tbd"] else f" {k:%H:%M}")
            ImageDraw.Draw(im).rounded_rectangle([s(455), s(cy - rh * .33), s(625), s(cy + rh * .33)], s(8), fill=YEL)
            late.append(lambda o, c=cy, t=t: ImageDraw.Draw(o).text((s(540), s(c)), t, font=fit(t, AN, rh * .46, 156), fill=(12, 12, 20), anchor="mm"))
            y += rh
    return _finish(im, late)
