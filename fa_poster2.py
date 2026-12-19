"""Futbol Arena "match result + league table" picture, version 2 (Dec 19 2026 redesign).

Why a new version (Amisha, Dec 19: "not the level I expect", table OK at 10 rows but must not be cramped):
- The league emblem was turned into a plain white shape. ESPN's Serie A and Bundesliga logos sit on an opaque
  plate, so that shape came out as a blank white box. Now: a logo on an opaque plate is drawn in full colour as a
  rounded badge; a see-through logo is drawn white; if the logo can't be loaded at all, no box is drawn.
- Scorers were cut at 3 per team (Inter won 5-1 and only 3 Inter goals showed). Now every goal is listed,
  grouped per player ("N. Barella 17', 43'"), with (P) for penalties and (OG) for own goals.
- The score block took most of the height and squeezed the table. Now: slim header, compact match card,
  and the 10-row table gets about 68 px per row (was about 50).

render_fa(lg, rows, match, fetch, mw, n=10) -> RGB 2160x2700 (layout in 1080x1350 units, drawn at 2x)
render_fa_rest(lg, rows, fetch, start, mw) -> places start..end, same look (for the pinned comment)
Same signatures as fa_poster.render_fa / render_fa_rest, so switching is a one-line change in fa_post.py."""
import math
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageStat
import poster as P

K = 2
W, H = 1080, 1350
def s(v): return int(round(v * K))
def FT(name, size): return P.F(name, max(6, s(size)))

BLACK = "InterDisplay-Black.otf"; COND = "BarlowCondensed-ExtraBold.ttf"; CONDB = "BarlowCondensed-Bold.ttf"

WHITE = (255, 255, 255); GOLD = (255, 204, 51); PTS = (255, 222, 0)
BG0 = (5, 8, 17); BG1 = (12, 18, 34)
CARD = (17, 25, 45, 235); PANEL = (12, 18, 33, 245); EDGE = (44, 58, 92)
HEADBAR = (22, 31, 55); RA = (19, 27, 47, 255); RB = (14, 21, 38, 255); RLEAD = (30, 41, 70, 255)
LINE = (31, 41, 66); MUTED = (148, 162, 194); SOFT = (196, 206, 228); LOSER = (150, 164, 196)
ZC = {"ucl": (64, 140, 255), "uel": (255, 140, 40), "rel": (235, 64, 72)}

NAME = {"eng.1": "PREMIER LEAGUE", "esp.1": "LALIGA", "ita.1": "SERIE A", "ger.1": "BUNDESLIGA", "fra.1": "LIGUE 1",
        "ksa.1": "SAUDI PRO LEAGUE", "tur.1": "SÜPER LIG", "uefa.champions": "UEFA CHAMPIONS LEAGUE",
        "uefa.europa": "UEFA EUROPA LEAGUE", "uefa.europa.conf": "UEFA CONFERENCE LEAGUE"}
ACCENT = {"eng.1": (140, 90, 255), "esp.1": (255, 75, 95), "ita.1": (0, 170, 255), "ger.1": (240, 60, 60),
          "fra.1": (70, 130, 255), "ksa.1": (255, 185, 30), "tur.1": (255, 100, 50), "uefa.champions": (70, 130, 255),
          "uefa.europa": (255, 140, 30), "uefa.europa.conf": (40, 210, 130)}
# Dec 19 2026 (Amisha): Saudi Pro League in a rich yellow/gold theme - stronger glow and gold panel edges
GLOWK = {"ksa.1": .55}
GOLD_EDGE = {"ksa.1": (150, 112, 30)}
def _edge(lg): return GOLD_EDGE.get(lg, EDGE)
# (last Champions League place, last Europa League place, relegation places) - same numbers as fa_poster.ZONES
ZONES = {"eng.1": (4, 5, 3), "esp.1": (4, 5, 3), "ita.1": (4, 5, 3), "ger.1": (4, 5, 3), "fra.1": (3, 4, 2),
         "ksa.1": (3, 0, 3), "tur.1": (2, 3, 3), "uefa.champions": (8, 24, 0), "uefa.europa": (8, 24, 0),
         "uefa.europa.conf": (8, 24, 0)}
ZLABEL = {"uefa": ("Round of 16", "Knockout play-off", "Eliminated"), "ksa.1": ("AFC Champions League", "", "Relegation"),
          "_": ("Champions League", "Europa League", "Relegation")}


# ------------------------------------------------------------------ pieces
def _bg(lg):
    Wp, Hp = s(W), s(H)
    im = Image.new("RGB", (Wp, Hp)); d = ImageDraw.Draw(im)
    for y in range(Hp):
        t = y / Hp
        d.line([(0, y), (Wp, y)], fill=tuple(int(BG1[i] * (1 - t) + BG0[i] * t) for i in range(3)))
    a = ACCENT.get(lg, (60, 120, 255))
    g = Image.new("RGB", (Wp // 4, Hp // 4), (0, 0, 0)); gd = ImageDraw.Draw(g)
    gd.ellipse([s(60) // 4, -s(340) // 4, s(1020) // 4, s(420) // 4], fill=tuple(int(c * GLOWK.get(lg, .36)) for c in a))
    g = g.filter(ImageFilter.GaussianBlur(s(70) // 4)).resize((Wp, Hp), Image.BILINEAR)
    im = ImageChops.add(im, g).convert("RGBA")
    # faint pitch lines behind the match card
    ln = Image.new("RGBA", (Wp, Hp), (0, 0, 0, 0)); ld = ImageDraw.Draw(ln); c = (255, 255, 255, 9)
    ld.ellipse([s(540 - 210), s(300 - 210), s(540 + 210), s(300 + 210)], outline=c, width=s(3))
    ld.line([(s(540), s(110)), (s(540), s(500))], fill=c, width=s(3))
    im.alpha_composite(ln)
    return im


def _text(im, xy, txt, f, fill, anchor="mm", sh=2):
    x, y = xy
    if sh:
        m = Image.new("L", im.size, 0); ImageDraw.Draw(m).text((x, y + s(sh)), txt, font=f, anchor=anchor, fill=170)
        im.paste((0, 0, 12), (0, 0), m.filter(ImageFilter.GaussianBlur(s(sh) * 1.5)))
    ImageDraw.Draw(im).text((x, y), txt, font=f, anchor=anchor, fill=fill)


def _fit(d, txt, name, size, maxw, minsize=18):
    f = FT(name, size)
    while d.textlength(txt, font=f) > s(maxw) and f.size > s(minsize):
        f = P.F(name, f.size - 2)
    return f


def _ball(im, cx, cy, r, fill=WHITE, ink=(14, 22, 48)):
    d = ImageDraw.Draw(im)
    d.ellipse([s(cx - r), s(cy - r), s(cx + r), s(cy + r)], fill=fill, outline=ink, width=max(1, s(1.2)))
    pts = [(s(cx + r * .45 * math.cos(-math.pi / 2 + k * 2 * math.pi / 5)), s(cy + r * .45 * math.sin(-math.pi / 2 + k * 2 * math.pi / 5))) for k in range(5)]
    d.polygon(pts, fill=ink)


def _crest(im, fetch, url, cx, cy, size, name=""):
    """Club crest, fitted in a size x size box; a monogram badge if the crest can't be loaded."""
    lg = fetch(url, s(size)) if (fetch and url) else None
    if lg is None:
        lg = Image.new("RGBA", (s(size), s(size)), (0, 0, 0, 0)); d = ImageDraw.Draw(lg)
        d.ellipse([0, 0, s(size) - 1, s(size) - 1], fill=(36, 50, 86, 255), outline=(200, 210, 230), width=max(1, s(2)))
        t = "".join(w[0] for w in name.split()[:2]).upper() or "?"
        d.text((s(size) / 2, s(size) / 2), t, font=FT(BLACK, size * .36), anchor="mm", fill=WHITE)
    lg = lg.convert("RGBA")
    lg.putalpha(lg.split()[3].point(lambda v: 0 if v < 24 else v))
    al = lg.split()[3].point(lambda v: 255 if v > 128 else 0)
    x, y = s(cx) - lg.width // 2, s(cy) - lg.height // 2
    lum = ImageStat.Stat(lg.convert("L"), al).mean[0] if al.getbbox() else 255
    if lum < 70:   # very dark crest: soft light rim so it doesn't vanish on navy
        g = Image.new("RGBA", lg.size, (255, 255, 255, 0))
        g.putalpha(al.filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(max(1, s(size) * .03))).point(lambda v: int(v * .7)))
        im.alpha_composite(g, (x, y))
    else:
        sh = Image.new("RGBA", lg.size, (0, 0, 10, 0))
        sh.putalpha(al.filter(ImageFilter.GaussianBlur(max(1, s(size) * .04))).point(lambda v: int(v * .55)))
        im.alpha_composite(sh, (x, y + max(1, int(s(size) * .03))))
    im.alpha_composite(lg, (x, y))


def _emblem(im, lg, fetch, cx, cy, box):
    """League logo. Opaque plate -> full-colour rounded badge; see-through logo -> white; nothing -> False."""
    import stadium as ST
    em = ST.STYLE.get(lg, {}).get("emblem")
    try:
        logo = fetch(ST.LEAGUE_LOGO.format(id=em), s(box)) if (fetch and em) else None
    except Exception:
        logo = None
    if logo is None:
        return False
    logo = logo.convert("RGBA"); a = logo.split()[3]
    bb = a.point(lambda v: 255 if v > 24 else 0).getbbox()
    if not bb:
        return False
    logo = logo.crop(bb); a = logo.split()[3]
    cover = sum(1 for v in a.getdata() if v > 200) / max(1, logo.width * logo.height)
    if cover > .6:   # logo on its own opaque plate (ESPN's Serie A / Bundesliga): show it as it is, rounded
        logo.thumbnail((s(box), s(box)), Image.LANCZOS)
        m = Image.new("L", logo.size, 0)
        ImageDraw.Draw(m).rounded_rectangle([0, 0, logo.width - 1, logo.height - 1], radius=int(min(logo.size) * .18), fill=255)
        logo.putalpha(ImageChops.multiply(logo.split()[3], m))
        sh = Image.new("RGBA", (logo.width + s(24), logo.height + s(24)), (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle([s(12), s(16), s(12) + logo.width, s(16) + logo.height], radius=int(min(logo.size) * .18), fill=(0, 0, 8, 150))
        sh = sh.filter(ImageFilter.GaussianBlur(s(6)))
        im.alpha_composite(sh, (s(cx) - sh.width // 2, s(cy) - sh.height // 2))
    else:            # see-through logo: all-white version reads best on navy
        white = Image.new("RGBA", logo.size, (255, 255, 255, 0)); white.putalpha(a)
        logo = white; logo.thumbnail((s(box), s(box)), Image.LANCZOS)
    im.alpha_composite(logo, (s(cx) - logo.width // 2, s(cy) - logo.height // 2))
    return True


def _mark(im):
    """Futbol Arena mark, top right (no other page's logo)."""
    _ball(im, 916, 52, 19)
    _text(im, (s(944), s(42)), "FUTBOL", FT(COND, 32), WHITE, anchor="lm", sh=1)
    _text(im, (s(944), s(70)), "ARENA", FT(COND, 24), GOLD, anchor="lm", sh=1)


def _header(im, lg, fetch, mw, sub=None):
    """Slim top bar: league logo + league name + matchweek on the left, Futbol Arena on the right."""
    has = _emblem(im, lg, fetch, 92, 60, 84)
    x = 156 if has else 48
    if not has:   # no logo: small accent block so the header never looks empty
        d = ImageDraw.Draw(im); a = ACCENT.get(lg, GOLD)
        d.rounded_rectangle([s(48), s(30), s(56), s(90)], radius=s(3), fill=a); x = 72
    d = ImageDraw.Draw(im)
    nm = NAME.get(lg, "")
    _text(im, (s(x), s(46)), nm, _fit(d, nm, BLACK, 40, 860 - x, 24), WHITE, anchor="lm")
    sub = sub or (f"{'MATCHDAY' if lg.startswith('uefa') else 'MATCHWEEK'} {mw}" if mw else "")
    if sub: _text(im, (s(x + 2), s(84)), sub, FT(COND, 28), GOLD, anchor="lm", sh=1)
    _mark(im)
    a = ACCENT.get(lg, GOLD)
    ln = Image.new("RGBA", im.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(ln)
    for i in range(0, s(1000), 4):   # accent line that fades out to the right
        t = i / s(1000); ld.line([(s(40) + i, s(114)), (s(40) + i + 4, s(114))], fill=a + (int(255 * (1 - t) ** 1.1),), width=s(3))
    im.alpha_composite(ln)


def _short(name):
    """'Nicolò Barella' -> 'N. Barella' (one-word names stay as they are)."""
    parts = (name or "").split()
    return name if len(parts) < 2 else f"{parts[0][0]}. {' '.join(parts[1:])}"


def _scorer_lines(m):
    """Every goal, grouped per player in match order: "N. Barella 17', 43'", "(P)" after a penalty minute,
    "(OG)" after an own goal. Own goals: ESPN's team id may be the team credited or the player's own team, so we
    take whichever reading matches the final score (the old reading - the player's own team - if neither does)."""
    hid, aid = m["hid"], m["aid"]
    gs = [g for g in m.get("goals", []) if g.get("player")]
    def assign(flip):
        out = []
        for g in gs:
            side = g["tid"] if g["tid"] in (hid, aid) else hid
            if g.get("own") and flip: side = aid if side == hid else hid
            out.append(side)
        return out
    a, b = assign(False), assign(True)
    def fits(x): return x.count(hid) == m["hs"] and x.count(aid) == m["as_"]
    sides_of = a if (fits(a) and not fits(b)) else b
    lines = {hid: [], aid: []}; idx = {}
    for g, side in zip(gs, sides_of):
        key = (side, g["player"], bool(g.get("own")))
        mi = (g.get("minute") or "").strip()
        if g.get("pen") and not g.get("own"): mi = (mi + " (P)").strip()
        if key not in idx:
            idx[key] = len(lines[side]); lines[side].append([_short(g["player"]), [], bool(g.get("own"))])
        if mi: lines[side][idx[key]][1].append(mi)
    def fmt(e):
        name, mins, own = e
        return (name + (" " + ", ".join(mins) if mins else "") + (" (OG)" if own else "")).strip()
    return [fmt(e) for e in lines[hid]], [fmt(e) for e in lines[aid]]


def _match(im, lg, m, fetch, mw, top=132):
    """Compact match card. Returns the y where it ends."""
    d = ImageDraw.Draw(im); x0, x1 = 40, 1040
    if not m:
        return top
    hl, al = _scorer_lines(m)
    def cols(lst):   # more than 3 lines: two columns, so the card stays compact
        if len(lst) <= 3: return [lst]
        k = (len(lst) + 1) // 2
        return [lst[:k], lst[k:]]
    hc_, ac_ = cols(hl), cols(al)
    n = max(max(len(c) for c in hc_), max(len(c) for c in ac_)) if (hl or al) else 0
    lh = 30
    bottom = top + 228 + (n * lh + 30 if n else 6)
    card = Image.new("RGBA", im.size, (0, 0, 0, 0)); cd = ImageDraw.Draw(card)
    cd.rounded_rectangle([s(x0), s(top), s(x1), s(bottom)], radius=s(24), fill=CARD)
    im.alpha_composite(card)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([s(x0), s(top), s(x1), s(bottom)], radius=s(24), outline=_edge(lg), width=s(2))
    # FULL TIME pill on the top edge
    d.rounded_rectangle([s(540 - 78), s(top - 17), s(540 + 78), s(top + 17)], radius=s(17), fill=GOLD)
    d.text((s(540), s(top + 1)), "FULL TIME", font=FT(COND, 26), anchor="mm", fill=(12, 16, 28))
    cy = top + 100
    _crest(im, fetch, m.get("hlogo"), 190, cy, 132, m["home"]); _crest(im, fetch, m.get("alogo"), 890, cy, 132, m["away"])
    d = ImageDraw.Draw(im)
    for nm, x in ((m["home"], 190), (m["away"], 890)):
        _text(im, (s(x), s(top + 196)), nm.upper(), _fit(d, nm.upper(), COND, 36, 290, 22), WHITE, sh=1)
    hs, as_ = m["hs"], m["as_"]
    fsc = FT(BLACK, 128)
    hc = WHITE if hs >= as_ else LOSER; ac = WHITE if as_ >= hs else LOSER
    _text(im, (s(470), s(cy + 6)), str(hs), fsc, hc, anchor="rm", sh=4)
    _text(im, (s(610), s(cy + 6)), str(as_), fsc, ac, anchor="lm", sh=4)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([s(516), s(cy - 1), s(564), s(cy + 13)], radius=s(5), fill=SOFT)
    if n:
        ys = top + 236
        d.line([(s(x0 + 40), s(ys - 8)), (s(x1 - 40), s(ys - 8))], fill=LINE, width=s(2))
        f = FT(CONDB, 28)
        hx = [500] if len(hc_) == 1 else [292, 500]    # home: right-aligned towards the centre
        ax = [580] if len(ac_) == 1 else [580, 788]    # away: left-aligned from the centre
        for col, x in zip(hc_, hx):
            for i, t in enumerate(col):
                _text(im, (s(x), s(ys + 18 + i * lh)), t, _fit(d, t, CONDB, 28, 196 if len(hc_) > 1 else 400, 20), SOFT, anchor="rm", sh=0)
        for col, x in zip(ac_, ax):
            for i, t in enumerate(col):
                _text(im, (s(x), s(ys + 18 + i * lh)), t, _fit(d, t, CONDB, 28, 196 if len(ac_) > 1 else 400, 20), SOFT, anchor="lm", sh=0)
        _ball(im, 540, ys + 18, 11, fill=SOFT)
    return bottom


def _zone(lg, pos, total):
    z = ZONES.get(lg, (0, 0, 0))
    if z[0] and pos <= z[0]: return "ucl"
    if z[1] and pos <= z[1]: return "uel"
    if z[2] and pos > total - z[2]: return "rel"
    return None


def _table(im, lg, rows, fetch, top, bottom, featured=(), title="LEAGUE TABLE", note="Full table in the comments", maxrh=80):
    d = ImageDraw.Draw(im); x0, x1 = 40, 1040
    pan = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(pan).rounded_rectangle([s(x0), s(top), s(x1), s(bottom)], radius=s(24), fill=PANEL)
    im.alpha_composite(pan); d = ImageDraw.Draw(im)
    d.rounded_rectangle([s(x0), s(top), s(x1), s(bottom)], radius=s(24), outline=_edge(lg), width=s(2))
    # title row
    ty = top + 34
    d.rounded_rectangle([s(x0 + 32), s(ty - 13), s(x0 + 40), s(ty + 13)], radius=s(2), fill=PTS)
    _text(im, (s(x0 + 54), s(ty)), title, FT(COND, 36), WHITE, anchor="lm", sh=1)
    if note: d.text((s(x1 - 32), s(ty + 2)), note, font=FT(CONDB, 24), anchor="rm", fill=MUTED)
    # column header
    hy = top + 66; hh = 40
    d.rectangle([s(x0 + 2), s(hy), s(x1 - 2), s(hy + hh)], fill=HEADBAR)
    cols = {"P": 640, "W": 724, "D": 806, "L": 888}; PX = 978
    fh = FT(CONDB, 26)
    d.text((s(92), s(hy + hh / 2)), "#", font=fh, anchor="mm", fill=MUTED)
    d.text((s(214), s(hy + hh / 2)), "TEAM", font=fh, anchor="lm", fill=MUTED)
    for k, x in cols.items(): d.text((s(x), s(hy + hh / 2)), k, font=fh, anchor="mm", fill=MUTED)
    d.text((s(PX), s(hy + hh / 2)), "PTS", font=fh, anchor="mm", fill=PTS)
    # legend at the bottom
    total = rows[0].get("total", len(rows)) if rows else 0
    zs = [z for z in ("ucl", "uel", "rel") if any(_zone(lg, r["pos"], total) == z for r in rows)]
    lab = ZLABEL["uefa"] if lg.startswith("uefa") else ZLABEL.get(lg, ZLABEL["_"])
    lab = dict(zip(("ucl", "uel", "rel"), lab))
    leg_h = 40 if zs else 14
    ry = hy + hh + 4; rh = min(maxrh, (bottom - leg_h - ry) / max(1, len(rows)))
    fn = FT(CONDB, min(38, rh * .54)); fnum = FT(COND, min(36, rh * .5)); fpts = FT(COND, min(42, rh * .6))
    for i, r in enumerate(rows):
        y = ry + i * rh; cy = y + rh / 2; pos = r["pos"]
        fill = RLEAD if pos == 1 else (RA if i % 2 == 0 else RB)
        im.alpha_composite(Image.new("RGBA", (s(x1 - x0 - 4), s(rh - 2)), fill), (s(x0 + 2), s(y)))
        d = ImageDraw.Draw(im)
        z = _zone(lg, pos, total)
        if z: d.rectangle([s(x0 + 2), s(y), s(x0 + 8), s(y + rh - 2)], fill=ZC[z])
        if r.get("tid") in featured:   # the two teams from the match on top
            d.rectangle([s(x0 + 2), s(y), s(x1 - 2), s(y + rh - 2)], outline=(255, 222, 0), width=s(2))
        d.text((s(92), s(cy)), str(pos), font=fnum, anchor="mm", fill=WHITE)
        _crest(im, fetch, r.get("logo"), 162, cy, min(46, rh * .66), r["team"])
        d = ImageDraw.Draw(im)
        name = r["team"]
        d.text((s(214), s(cy)), name, font=_fit(d, name, CONDB, min(38, rh * .54), 360, 20), anchor="lm", fill=WHITE)
        for k, v in (("P", r["mp"]), ("W", r["w"]), ("D", r["d"]), ("L", r["l"])):
            d.text((s(cols[k]), s(cy)), str(v), font=fn, anchor="mm", fill=SOFT)
        # points in their own chip
        d.rounded_rectangle([s(PX - 40), s(cy - rh * .32), s(PX + 40), s(cy + rh * .32)], radius=s(10), fill=(40, 36, 12))
        d.text((s(PX), s(cy + 1)), str(r["pts"]), font=fpts, anchor="mm", fill=PTS)
    if zs:
        ly = bottom - 21; f = FT(CONDB, 22); x = x0 + 32
        for z in zs:
            if not lab.get(z): continue
            d.rounded_rectangle([s(x), s(ly - 7), s(x + 14), s(ly + 7)], radius=s(3), fill=ZC[z])
            d.text((s(x + 22), s(ly)), lab[z], font=f, anchor="lm", fill=MUTED)
            x += 22 + d.textlength(lab[z], font=f) / K + 30


# ------------------------------------------------------------------ public
def render_fa(lg, rows, match, fetch, mw, n=10):
    for r in rows: r["total"] = len(rows)
    im = _bg(lg)
    _header(im, lg, fetch, mw)
    end = _match(im, lg, match, fetch, mw, top=142)
    feat = (match["hid"], match["aid"]) if match else ()
    _table(im, lg, rows[:n], fetch, end + 22 if match else 140, 1326, featured=feat,
           note="Full table in the comments" if len(rows) > n else "")
    return im.convert("RGB")


def render_fa_rest(lg, rows, fetch, start, mw):
    for r in rows: r["total"] = len(rows)
    im = _bg(lg)
    _header(im, lg, fetch, mw)
    _table(im, lg, rows[start - 1:], fetch, 140, 1326, title=f"PLACES {start}–{len(rows)}", note="", maxrh=104)
    return im.convert("RGB")
