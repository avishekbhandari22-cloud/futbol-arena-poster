"""Futbol Arena (facebook.com/futbolarena.tables) picture - Dec 2026.
Look modelled on the "match result + league table" graphic Amisha sent: deep-blue stadium night, the day's top
match on top (crests, big score, FULL TIME, scorers), then a framed LEAGUE TABLE (# / crest / team / P W D L / PTS).
No other page's logo on it: only a small Futbol Arena mark top right.
render_fa(lg, rows, match, fetch, mw, start=1, n=10) -> RGB 2160x2700 (layout in 1080x1350 units, drawn at 2x).
render_fa_rest(lg, rows, fetch, start, mw) -> the remaining places (for the comment)."""
import math, random
from PIL import Image, ImageDraw, ImageFilter, ImageChops
import poster as P

K = 2
W, H = 1080, 1350
def s(v): return int(round(v * K))
def FT(name, size): return P.F(name, max(6, s(size)))

BLACK = "InterDisplay-Black.otf"; COND = "BarlowCondensed-ExtraBold.ttf"; CONDB = "BarlowCondensed-Bold.ttf"; POP = "Poppins-Bold.ttf"
GOLD = (255, 214, 64); WHITE = (255, 255, 255); SILVER = (214, 222, 240)
NAVY = (8, 20, 74); ROW = (14, 32, 104); ROW2 = (10, 25, 86); HEAD = (22, 52, 150); HI = (34, 76, 190)
PTS = (255, 222, 0)   # bright yellow points, like the reference
HOME_C = (192, 28, 72); AWAY_C = (38, 104, 225)

NAME = {"eng.1": "PREMIER LEAGUE", "esp.1": "LALIGA", "ita.1": "SERIE A", "ger.1": "BUNDESLIGA", "fra.1": "LIGUE 1",
        "ksa.1": "SAUDI PRO LEAGUE", "tur.1": "SÜPER LIG", "uefa.champions": "UEFA CHAMPIONS LEAGUE",
        "uefa.europa": "UEFA EUROPA LEAGUE", "uefa.europa.conf": "UEFA CONFERENCE LEAGUE"}
# per-league glow colour so the pages don't all look the same
GLOW = {"eng.1": (120, 60, 220), "esp.1": (230, 70, 90), "ita.1": (40, 140, 255), "ger.1": (235, 50, 50),
        "fra.1": (60, 120, 255), "ksa.1": (40, 190, 120), "tur.1": (255, 90, 40), "uefa.champions": (60, 120, 255),
        "uefa.europa": (255, 140, 30), "uefa.europa.conf": (40, 200, 120)}
ZONES = {"eng.1": (4, 5, 3), "esp.1": (4, 5, 3), "ita.1": (4, 5, 3), "ger.1": (4, 5, 3), "fra.1": (3, 4, 2),
         "ksa.1": (3, 0, 3), "tur.1": (2, 3, 3), "uefa.champions": (8, 24, 0), "uefa.europa": (8, 24, 0), "uefa.europa.conf": (8, 24, 0)}


def _bg(lg):
    """Night stadium like the reference: lit crowd, floodlights, magenta side beams, pitch + ball at the bottom."""
    Wp, Hp = s(W), s(H)
    im = Image.new("RGB", (Wp, Hp)); d = ImageDraw.Draw(im)
    for y in range(Hp):
        t = y / Hp
        d.line([(0, y), (Wp, y)], fill=(int(8 + 14 * t), int(22 + 26 * t), int(78 + 60 * (1 - abs(t - .5)))))
    lay = Image.new("RGB", (Wp // 2, Hp // 2), (0, 0, 0)); ld = ImageDraw.Draw(lay)
    rnd = random.Random(11)
    for _ in range(2600):  # crowd in the stands
        x = rnd.randint(0, Wp // 2); y = rnd.randint(0, int(Hp * .62) // 2); r = rnd.choice((1, 1, 2, 2, 3))
        v = rnd.randint(40, 150); ld.ellipse([x - r, y - r, x + r, y + r], fill=(v // 3, v // 2 + 10, v + 50))
    for x, y, r in ((30, 150, 16), (110, 96, 14), (970, 96, 14), (1050, 150, 16), (300, 30, 9), (780, 30, 9)):
        ld.ellipse([s(x) // 2 - s(r), s(y) // 2 - s(r) // 2, s(x) // 2 + s(r), s(y) // 2 + s(r) // 2], fill=(235, 245, 255))
    for cx, sg in ((s(60) // 2, 1), (s(1020) // 2, -1)):  # light beams down from the floodlights
        for k in range(4):
            a = math.radians(62 + k * 8); ln = s(1600) // 2
            ld.polygon([(cx, s(90) // 2), (cx + sg * ln * math.cos(a) - s(30) // 2, ln * math.sin(a)), (cx + sg * ln * math.cos(a) + s(30) // 2, ln * math.sin(a))], fill=(26, 48, 110))
    lay = lay.filter(ImageFilter.GaussianBlur(s(3))).resize((Wp, Hp), Image.BILINEAR)
    im = ImageChops.add(im, lay)
    g = Image.new("RGB", (Wp // 4, Hp // 4), (0, 0, 0)); gd = ImageDraw.Draw(g)
    gd.ellipse([s(260) // 4, s(160) // 4, s(820) // 4, s(560) // 4], fill=(40, 70, 170))          # glow behind the score
    for x0 in (-s(90), s(1010)):                                                                 # magenta side beams
        gd.polygon([((x0) // 4, s(520) // 4), ((x0 + s(160)) // 4, s(560) // 4), ((x0 + s(160)) // 4, s(980) // 4), (x0 // 4, s(1020) // 4)], fill=(190, 40, 170))
    g = g.filter(ImageFilter.GaussianBlur(s(40) // 4)).resize((Wp, Hp), Image.BILINEAR)
    im = ImageChops.add(im, g)
    pd = ImageDraw.Draw(im)
    for y in range(s(1290), Hp):  # pitch
        t = (y - s(1290)) / max(1, Hp - s(1290)); pd.line([(0, y), (Wp, y)], fill=(int(20 + 30 * t), int(90 + 60 * t), int(40 + 10 * t)))
    im = im.convert("RGBA")
    _ball(im, 540, 1395, 95)
    return im


def _shadow_text(im, xy, txt, f, fill, anchor="mm", sh=6, blur=6, grad=None):
    x, y = xy
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).text((x, y + s(sh)), txt, font=f, anchor=anchor, fill=200)
    im.paste((0, 0, 20), (0, 0), m.filter(ImageFilter.GaussianBlur(s(blur))))
    if grad:  # vertical silver gradient fill (the big score)
        tm = Image.new("L", im.size, 0); ImageDraw.Draw(tm).text((x, y), txt, font=f, anchor=anchor, fill=255)
        bb = tm.getbbox() or (0, 0, 1, 1)
        gi = Image.new("RGB", im.size, grad[1]); gd = ImageDraw.Draw(gi)
        for yy in range(bb[1], bb[3]):
            t = (yy - bb[1]) / max(1, bb[3] - bb[1])
            c = tuple(int(grad[0][i] * (1 - t) + grad[1][i] * t) for i in range(3)) if t < .55 else tuple(int(grad[1][i] * (1 - (t - .55)) + grad[0][i] * (t - .55)) for i in range(3))
            gd.line([(bb[0], yy), (bb[2], yy)], fill=c)
        im.paste(gi, (0, 0), tm)
    else:
        ImageDraw.Draw(im).text((x, y), txt, font=f, anchor=anchor, fill=fill)


def _brush(im, cx, cy, w, h, col, label):
    """Painted name banner under each crest."""
    b = Image.new("RGBA", (s(w + 40), s(h + 20)), (0, 0, 0, 0)); bd = ImageDraw.Draw(b)
    rnd = random.Random(label)
    for k in range(9):
        y0 = s(10 + k * h / 9); y1 = s(10 + (k + 1.4) * h / 9)
        x0 = s(rnd.randint(0, 26)); x1 = s(w + 40 - rnd.randint(0, 26))
        bd.rectangle([x0, y0, x1, y1], fill=col + (255,))
    b = b.filter(ImageFilter.GaussianBlur(1))
    im.alpha_composite(b, (s(cx - (w + 40) / 2), s(cy - (h + 20) / 2)))
    f = FT(POP, 34)
    while ImageDraw.Draw(im).textlength(label, font=f) > s(w - 10) and f.size > s(20):
        f = P.F(POP, f.size - 2)
    _shadow_text(im, (s(cx), s(cy + 2)), label, f, WHITE, sh=2, blur=2)


def _crest(im, fetch, url, cx, cy, size, name=""):
    lg = fetch(url, s(size)) if url else None
    if lg is None:
        lg = Image.new("RGBA", (s(size), s(size)), (0, 0, 0, 0)); d = ImageDraw.Draw(lg)
        d.ellipse([0, 0, s(size) - 1, s(size) - 1], fill=(40, 70, 160, 255), outline=WHITE, width=s(3))
        t = "".join(w[0] for w in name.split()[:2]).upper() or "?"
        d.text((s(size) / 2, s(size) / 2), t, font=FT(BLACK, size * .36), anchor="mm", fill=WHITE)
    lg = lg.convert("RGBA")
    # soft white halo so dark crests still read on navy
    lg.putalpha(lg.split()[3].point(lambda v: 0 if v < 24 else v))   # drop the near-invisible box some ESPN logos carry
    a = lg.split()[3].point(lambda v: 255 if v > 120 else 0).filter(ImageFilter.GaussianBlur(max(1, s(size) * .035)))
    shd = Image.new("RGBA", lg.size, (0, 6, 30, 0)); shd.putalpha(a.point(lambda v: int(v * .6)))
    x, y = s(cx) - lg.width // 2, s(cy) - lg.height // 2
    from PIL import ImageStat
    al = lg.split()[3].point(lambda v: 255 if v > 128 else 0)
    lum = ImageStat.Stat(lg.convert("L"), al).mean[0] if al.getbbox() else 255
    if lum < 75:   # dark crest (e.g. Spurs navy): soft white glow so it stays visible on blue
        g = Image.new("RGBA", lg.size, (255, 255, 255, 0))
        g.putalpha(al.filter(ImageFilter.MaxFilter(11)).filter(ImageFilter.GaussianBlur(max(2, s(size) * .07))).point(lambda v: min(255, int(v * 1.3))))
        im.alpha_composite(g, (x, y))
    else:
        im.alpha_composite(shd, (x, y + int(max(1, s(size) * .03))))
    im.alpha_composite(lg, (x, y))


def _top(im, lg, fetch):
    """League emblem + name at the top centre (like the Champions League logo on the reference)."""
    import stadium as ST
    em = ST.STYLE.get(lg, {}).get("emblem")
    logo = fetch(ST.LEAGUE_LOGO.format(id=em), s(118)) if (fetch and em) else None
    if logo is not None:   # all-white emblem like the Champions League logo on the reference
        al = logo.convert("RGBA").split()[3].point(lambda v: 0 if v < 24 else v)
        white = Image.new("RGBA", al.size, (255, 255, 255, 0)); white.putalpha(al)
        sh = Image.new("RGBA", al.size, (0, 0, 30, 0)); sh.putalpha(al.filter(ImageFilter.GaussianBlur(s(4))).point(lambda v: int(v * .7)))
        x = s(540) - al.width // 2; y = s(78) - al.height // 2
        im.alpha_composite(sh, (x, y + s(4))); im.alpha_composite(white, (x, y))
    else:
        _ball(im, 540, 78, 50)
    _shadow_text(im, (s(540), s(162)), NAME.get(lg, ""), FT(BLACK, 38), WHITE, sh=3, blur=3)


def _match(im, lg, m, fetch, mw):
    d = ImageDraw.Draw(im)
    if not m:
        _shadow_text(im, (s(540), s(330)), f"MATCHWEEK {mw}", FT(COND, 96), GOLD)
        return 470
    cy = 318
    _crest(im, fetch, m.get("hlogo"), 205, cy, 200, m["home"]); _crest(im, fetch, m.get("alogo"), 875, cy, 200, m["away"])
    sc_txt = f"{m['hs']} - {m['as_']}"; fsc = FT(BLACK, 176)
    gm = Image.new("L", im.size, 0); ImageDraw.Draw(gm).text((s(540), s(cy + 6)), sc_txt, font=fsc, anchor="mm", fill=255)
    im.paste((90, 150, 255), (0, 0), gm.filter(ImageFilter.GaussianBlur(s(18))).point(lambda v: int(v * .8)))
    _shadow_text(im, (s(540), s(cy + 6)), sc_txt, fsc, WHITE, sh=6, blur=6, grad=((255, 255, 255), (228, 235, 248)))
    pl = Image.new("RGBA", (s(250), s(60)), (0, 0, 0, 0)); pd = ImageDraw.Draw(pl)
    pd.polygon([(s(18), 0), (s(232), 0), (s(250), s(60)), (0, s(60))], fill=(236, 240, 248, 255))
    im.alpha_composite(pl, (s(540 - 125), s(442)))
    d.text((s(540), s(473)), "Finished", font=FT(POP, 36), anchor="mm", fill=(12, 22, 60))
    _brush(im, 205, 474, 300, 64, HOME_C, m["home"]); _brush(im, 875, 474, 300, 64, AWAY_C, m["away"])
    sc = {m["hid"]: [], m["aid"]: []}
    for g in m.get("goals", []):
        if not g.get("player"): continue
        side = g["tid"] if g["tid"] in sc else m["hid"]
        if g.get("own"): side = m["aid"] if side == m["hid"] else m["hid"]
        sc[side].append(f"{_short(g['player'])}{' (OG)' if g.get('own') else ' (P)' if g.get('pen') else ''} {g.get('minute', '')}".strip())
    f = FT(CONDB, 36); y0 = 540; hl, al = sc[m["hid"]][:3], sc[m["aid"]][:3]
    for i, t in enumerate(hl): _shadow_text(im, (s(488), s(y0 + i * 38)), t, f, WHITE, anchor="rm", sh=2, blur=2)
    for i, t in enumerate(al): _shadow_text(im, (s(592), s(y0 + i * 38)), t, f, WHITE, anchor="lm", sh=2, blur=2)
    n = max(len(hl), len(al), 1)
    for x in (512, 568): d.line([(s(x), s(y0 - 22)), (s(x), s(y0 + n * 38 - 14))], fill=(220, 228, 245), width=s(2))
    _ball(im, 540, y0 + (n - 1) * 19, 17)
    return y0 + n * 38


def _short(name):
    parts = name.split()
    return name if len(parts) < 2 else f"{parts[0][0]}. {' '.join(parts[1:])}" if len(name) > 13 else name


def _ball(im, cx, cy, r):
    d = ImageDraw.Draw(im)
    d.ellipse([s(cx - r), s(cy - r), s(cx + r), s(cy + r)], fill=WHITE, outline=(20, 30, 70), width=s(1.5))
    pts = [(s(cx + r * .45 * math.cos(-math.pi / 2 + k * 2 * math.pi / 5)), s(cy + r * .45 * math.sin(-math.pi / 2 + k * 2 * math.pi / 5))) for k in range(5)]
    d.polygon(pts, fill=(20, 30, 70))


def _mark(im):
    """Futbol Arena mark, top right (in place of the other page's logo)."""
    d = ImageDraw.Draw(im)
    _ball(im, 905, 52, 20)
    _shadow_text(im, (s(935), s(46)), "FUTBOL", FT(COND, 34), WHITE, anchor="lm", sh=2, blur=2)
    _shadow_text(im, (s(935), s(76)), "ARENA", FT(COND, 26), GOLD, anchor="lm", sh=2, blur=2)


def _league_head(im, lg, y):
    d = ImageDraw.Draw(im)
    _shadow_text(im, (s(540), s(y)), NAME.get(lg, ""), FT(BLACK, 40), WHITE, sh=2, blur=2)
    f = FT(COND, 40); txt = "LEAGUE TABLE" if not lg.startswith("uefa") else "LEAGUE PHASE TABLE"
    tw = d.textlength(txt, font=f) / K
    _shadow_text(im, (s(540), s(y + 44)), txt, f, PTS, sh=2, blur=2)
    for x0, x1 in ((540 - tw / 2 - 90, 540 - tw / 2 - 20), (540 + tw / 2 + 20, 540 + tw / 2 + 90)):
        d.line([(s(x0), s(y + 46)), (s(x1), s(y + 46))], fill=PTS, width=s(4))


def _table(im, lg, rows, fetch, top, bottom, start=1):
    d = ImageDraw.Draw(im)
    x0, x1 = 40, 1040
    gl = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(gl).rounded_rectangle([s(x0 - 4), s(top - 4), s(x1 + 4), s(bottom + 4)], radius=s(30), outline=(120, 175, 255, 255), width=s(6))
    im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(s(9))))
    pan = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(pan).rounded_rectangle([s(x0), s(top), s(x1), s(bottom)], radius=s(26), fill=(14, 34, 108, 232))
    im.alpha_composite(pan)
    d.rounded_rectangle([s(x0), s(top), s(x1), s(bottom)], radius=s(26), outline=(140, 185, 255), width=s(3))
    _league_head(im, lg, top + 34)
    hy = top + 106
    d.rectangle([s(x0 + 3), s(hy), s(x1 - 3), s(hy + 54)], fill=(34, 68, 175))
    cols = {"#": 100, "P": 640, "W": 735, "D": 828, "L": 912, "PTS": 990}
    fh = FT(CONDB, 38)
    for k, x in cols.items(): d.text((s(x), s(hy + 28)), k, font=fh, anchor="mm", fill=WHITE)
    d.text((s(240), s(hy + 28)), "TEAM", font=fh, anchor="lm", fill=WHITE)
    ry = hy + 58; rh = (bottom - 8 - ry) / max(1, len(rows))
    fn = FT(CONDB, min(44, rh * .7)); fpts = FT(COND, min(48, rh * .76))
    for i, r in enumerate(rows):
        y = ry + i * rh; cy = y + rh / 2; pos = r["pos"]
        fill = (54, 100, 220, 235) if pos == 1 else ((22, 48, 138, 215) if i % 2 == 0 else (17, 40, 120, 215))
        rl = Image.new("RGBA", (s(x1 - x0 - 6), s(rh - 2)), fill); im.alpha_composite(rl, (s(x0 + 3), s(y)))
        d = ImageDraw.Draw(im)
        d.line([(s(x0 + 3), s(y + rh - 1)), (s(x1 - 3), s(y + rh - 1))], fill=(70, 112, 210), width=s(1.5))
        d.text((s(cols["#"]), s(cy)), str(pos), font=fn, anchor="mm", fill=WHITE)
        _crest(im, fetch, r.get("logo"), 172, cy, min(50, rh * .8), r["team"])
        name = r["team"]; f = fn
        while d.textlength(name, font=f) > s(340) and f.size > s(20): f = P.F(CONDB, f.size - 2)
        d.text((s(240), s(cy)), name, font=f, anchor="lm", fill=WHITE)
        for k, v in (("P", r["mp"]), ("W", r["w"]), ("D", r["d"]), ("L", r["l"])):
            d.text((s(cols[k]), s(cy)), str(v), font=fn, anchor="mm", fill=WHITE)
        d.text((s(cols["PTS"]), s(cy)), str(r["pts"]), font=fpts, anchor="mm", fill=PTS)


def render_fa(lg, rows, match, fetch, mw, n=10):
    for r in rows: r["total"] = len(rows)
    im = _bg(lg)
    _mark(im)
    _top(im, lg, fetch)
    _match(im, lg, match, fetch, mw)
    _table(im, lg, rows[:n], fetch, 640, 1318)
    return im.convert("RGB")


def render_fa_rest(lg, rows, fetch, start, mw):
    """Places start..end (for the pinned comment), same look, table only."""
    for r in rows: r["total"] = len(rows)
    im = _bg(lg); _mark(im); _top(im, lg, fetch)
    _shadow_text(im, (s(540), s(228)), f"PLACES {start}-{len(rows)}", FT(COND, 60), GOLD)
    _table(im, lg, rows[start - 1:], fetch, 280, 1318, start)
    return im.convert("RGB")


# ---------------- Futbol Arena fixtures / scores / results picture (Dec 2026) ----------------
def render_fa_fixtures(lg, ms, mw, mode, tzinfo, zone):
    """mode: 'fixtures' (Friday preview / Champions League preview), 'progress' (matchweek so far: scores for
    finished games, kick-off times for the rest) or 'results' (full-time results). Same look as the table picture."""
    im = _bg(lg); _mark(im); _top(im, lg, None if False else _FETCH[0])
    d = ImageDraw.Draw(im)
    allplayed = all(m.get("score") for m in ms)
    kind = {"fixtures": "FIXTURES", "results": "RESULTS"}.get(mode, "RESULTS" if allplayed else "RESULTS SO FAR")
    title = f"MATCHWEEK {mw}" if mw else ("KNOCKOUT ROUND" if lg.startswith("uefa") else "MATCHWEEK")
    _shadow_text(im, (s(540), s(222)), title, FT(COND, 62), WHITE, sh=3, blur=3)
    f = FT(COND, 46); tw = d.textlength(kind, font=f) / K
    _shadow_text(im, (s(540), s(274)), kind, f, PTS, sh=2, blur=2)
    for x0, x1 in ((540 - tw / 2 - 90, 540 - tw / 2 - 20), (540 + tw / 2 + 20, 540 + tw / 2 + 90)):
        d.line([(s(x0), s(276)), (s(x1), s(276))], fill=PTS, width=s(4))
    top, bottom, x0, x1 = 318, 1326, 40, 1040
    gl = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(gl).rounded_rectangle([s(x0 - 4), s(top - 4), s(x1 + 4), s(bottom + 4)], radius=s(30), outline=(120, 175, 255, 255), width=s(6))
    im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(s(9))))
    pan = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(pan).rounded_rectangle([s(x0), s(top), s(x1), s(bottom)], radius=s(26), fill=(14, 34, 108, 232))
    im.alpha_composite(pan); d = ImageDraw.Draw(im)
    d.rounded_rectangle([s(x0), s(top), s(x1), s(bottom)], radius=s(26), outline=(140, 185, 255), width=s(3))
    note = f"Dates in {zone}" if mode == "results" else f"Kick-off times: {zone}"
    d.text((s(540), s(top + 30)), note, font=FT(CONDB, 30), anchor="mm", fill=(200, 215, 245))
    days = []
    for m in ms:
        k = m["t"].astimezone(tzinfo).date()
        if not days or days[-1][0] != k: days.append((k, []))
        days[-1][1].append(m)
    DH = 46; y = top + 58
    rh = min(92, (bottom - 10 - y - DH * len(days)) / max(1, len(ms)))
    fn = FT(CONDB, min(44, rh * .58)); fbox = FT(COND, min(46, rh * .62)); cr = min(60, rh * .78)
    i = 0
    for k, lst in days:
        lab = f"{k:%A}, {k.day} {k:%B}".upper()
        d.rectangle([s(x0 + 3), s(y), s(x1 - 3), s(y + DH - 2)], fill=(34, 68, 175))
        d.text((s(540), s(y + DH / 2)), lab, font=FT(COND, 32), anchor="mm", fill=PTS)
        y += DH
        for m in lst:
            fill = (22, 48, 138, 215) if i % 2 == 0 else (17, 40, 120, 215); i += 1
            im.alpha_composite(Image.new("RGBA", (s(x1 - x0 - 6), s(rh - 2)), fill), (s(x0 + 3), s(y)))
            d = ImageDraw.Draw(im); cy = y + rh / 2
            d.line([(s(x0 + 3), s(y + rh - 1)), (s(x1 - 3), s(y + rh - 1))], fill=(70, 112, 210), width=s(1.5))
            _crest(im, _FETCH[0], m.get("hl"), 92, cy, cr, m["h"]); _crest(im, _FETCH[0], m.get("al"), 988, cy, cr, m["a"])
            d = ImageDraw.Draw(im)
            for name, x, anc in ((m["h"], 442, "rm"), (m["a"], 638, "lm")):
                ff = fn
                while d.textlength(name, font=ff) > s(300) and ff.size > s(18): ff = P.F(CONDB, ff.size - 2)
                d.text((s(x), s(cy)), name, font=ff, anchor=anc, fill=WHITE)
            if m.get("score"):
                txt, bg, fg = m["score"].replace(" ", ""), (240, 244, 252), (12, 22, 60)
                txt = txt.replace("-", " - ")
            else:
                txt = "TBD" if m.get("tbd") else m["t"].astimezone(tzinfo).strftime("%H:%M")
                bg, fg = (255, 214, 64), (12, 22, 60)
            bh = min(56, rh * .72)
            d.rounded_rectangle([s(470), s(cy - bh / 2), s(610), s(cy + bh / 2)], radius=s(10), fill=bg)
            d.text((s(540), s(cy + 1)), txt, font=fbox, anchor="mm", fill=fg)
            y += rh
    return im.convert("RGB")


_FETCH = [None]   # set by fixtures.py (sp.fetch_logo)
