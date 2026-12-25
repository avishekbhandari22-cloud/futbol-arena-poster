"""Futbol Arena MATCH PREVIEW picture + caption (Dec 24 2026), built for posting by hand. Never posts.

Called from fa_manual.py with --only preview:eng.1
The next matchweek (every scheduled game within 4 days of the first upcoming kick-off), the big match = the
fixture whose two teams sit highest in the table. Same approved look as fa_lazio.py: stadium lights, league badge,
big crests, flat pure white text, club names on brush banners in club colours.
Writes out/<lg>_fam_preview.png, out/<lg>_fam_preview_caption.txt, out/<lg>_fam_preview_data.json."""
import datetime as dt, json, sys
from zoneinfo import ZoneInfo
from PIL import Image, ImageDraw, ImageFilter
import standings_post as sp
import fa_result_card as RC
import fa_lazio as LZ
from fa_lazio import s, PO, IN, BC, D, WHITE, grad, paste_logo

TZ = {"eng.1": ("Europe/London", "UK time"), "esp.1": ("Europe/Madrid", "Spain time"),
      "ita.1": ("Europe/Rome", "Italy time"), "ger.1": ("Europe/Berlin", "Germany time"),
      "fra.1": ("Europe/Paris", "France time"), "tur.1": ("Europe/Istanbul", "Turkey time"),
      "ksa.1": ("Asia/Riyadh", "Saudi time")}
HASH = {"eng.1": "#PremierLeague", "esp.1": "#LaLiga", "ita.1": "#SerieA", "ger.1": "#Bundesliga",
        "fra.1": "#Ligue1", "tur.1": "#SuperLig", "ksa.1": "#RSL"}
SCHED = "https://site.api.espn.com/apis/site/v2/sports/soccer/{lg}/teams/{tid}/schedule"
W_, D_, L_ = (22, 170, 80), (120, 128, 140), (214, 40, 50)
DETAIL = {}


def _ord(n):
    return f"{n}{'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"


def next_round(lg, now):
    evs, seen = [], set()
    for k in range(9):
        day = (now + dt.timedelta(days=k)).strftime("%Y%m%d")
        try:
            for ev in sp.http_json(sp.ESPN_SB.format(lg=lg, d=day)).get("events", []):
                if ev["id"] not in seen:
                    seen.add(ev["id"]); evs.append(ev)
        except Exception as e:
            print(f"[{lg}] {day}: {e}", file=sys.stderr)
    ms = []
    for ev in evs:
        c = ev["competitions"][0]
        if c["status"]["type"]["state"] != "pre":
            continue
        t = dt.datetime.fromisoformat(ev["date"].replace("Z", "+00:00"))
        if t < now:
            continue
        hc = next(x for x in c["competitors"] if x["homeAway"] == "home")
        ac = next(x for x in c["competitors"] if x["homeAway"] == "away")
        def side(x):
            tm = x["team"]
            return dict(name=tm.get("shortDisplayName") or tm.get("displayName"), full=tm.get("displayName"),
                        tid=str(tm.get("id", "")), logo=tm.get("logo"), col=RC.hexcol(tm.get("color"), None),
                        col2=RC.hexcol(tm.get("alternateColor"), None), form=x.get("form") or "")
        ms.append(dict(ev=ev["id"], t=t, h=side(hc), a=side(ac), venue=((c.get("venue") or {}).get("fullName") or ""),
                       tbd=c["status"]["type"].get("detail", "").upper().startswith("TBD")))
    ms.sort(key=lambda m: m["t"])
    if not ms:
        return []
    end = ms[0]["t"] + dt.timedelta(days=4)
    out, used = [], set()
    for m in ms:
        if m["t"] > end:
            break
        ids = {m["h"]["tid"], m["a"]["tid"]}
        if ids & used:      # a team playing again belongs to the next matchweek
            continue
        used |= ids; out.append(m)
    return out


def last5(lg, tid, before):
    """Last five league results, oldest first, as 'W'/'D'/'L' (from the team's ESPN schedule)."""
    try:
        js = sp.http_json(SCHED.format(lg=lg, tid=tid))
    except Exception as e:
        print(f"[{lg}] schedule {tid}: {e}", file=sys.stderr)
        return None
    out = []
    for ev in js.get("events", []):
        c = (ev.get("competitions") or [{}])[0]
        st = ((c.get("status") or {}).get("type") or {})
        if not st.get("completed"):
            continue
        t = dt.datetime.fromisoformat(ev["date"].replace("Z", "+00:00"))
        if t >= before:
            continue
        me = next((x for x in c.get("competitors", []) if str(x.get("id") or x.get("team", {}).get("id")) == tid), None)
        op = next((x for x in c.get("competitors", []) if x is not me), None)
        if not me or not op:
            continue
        def sc(x):
            v = x.get("score")
            return float(v.get("value", 0)) if isinstance(v, dict) else float(v or 0)
        a, b = sc(me), sc(op)
        opn = (op.get("team") or {}).get("shortDisplayName") or (op.get("team") or {}).get("displayName") or "?"
        out.append((t, "W" if a > b else "L" if a < b else "D", f"{t:%d %b} {'H' if me.get('homeAway') == 'home' else 'A'} {opn} {a:g}-{b:g}"))
    out.sort(key=lambda x: x[0])
    DETAIL[tid] = [x[2] + " " + x[1] for x in out[-6:]]
    return [x[1] for x in out][-5:] or None


def _panel(im, pal, y0, y1, title):
    pan = Image.new("RGBA", im.size, (0, 0, 0, 0)); pd = ImageDraw.Draw(pan)
    pd.rounded_rectangle([s(42), s(y0), s(1038), s(y1)], s(22), fill=pal["panel"] + (238,))
    im.alpha_composite(pan)
    gl = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(gl).rounded_rectangle([s(39), s(y0 - 3), s(1041), s(y1 + 3)], s(24), outline=pal["edge"] + (255,), width=s(3))
    im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(s(5))))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([s(42), s(y0), s(1038), s(y1)], s(22), outline=pal["edge"], width=s(2))
    d.rounded_rectangle([s(44), s(y0 + 2), s(1036), s(y0 + 48)], s(20), fill=pal["head"])
    f = PO(32); w = d.textlength(title, font=f) / 2
    for sgn in (-1, 1):
        x0 = 540 + sgn * (w / 2 + 24)
        for i, c in enumerate(pal["flag"]):
            xa = x0 + sgn * i * 30
            d.rectangle([s(min(xa, xa + sgn * 28)), s(y0 + 21), s(max(xa, xa + sgn * 28)), s(y0 + 29)], fill=c)
    return (540, y0 + 25), title, f


def render(lg, big, others, pos, rows_by, form, mw, fetch):
    pal = LZ.PAL.get(lg, LZ.PAL["ita.1"])
    tz, zl = ZoneInfo(TZ[lg][0]), TZ[lg][1]
    im = LZ.stadium(lg, pal)
    LZ.ribbons(im, pal, 70)
    LZ.badge(im, lg, fetch, pal)
    LZ.fa_mark(im)
    late = []
    late.append(lambda o: LZ.white_text(o, (540, 178), "MATCH PREVIEW", IN(54)))
    sub = f"MATCHWEEK {mw}  •  BIG MATCH" if mw else "BIG MATCH OF THE WEEK"
    late.append(lambda o: LZ.text_sh(o, (540, 220), sub, PO(26), LZ.PTS, sh=2))
    h, a = big["h"], big["a"]
    hn, an = RC.nice(lg, h["name"]), RC.nice(lg, a["name"])
    cy = 330
    crest = {}
    for cx, sd in ((205, h), (875, a)):
        img = fetch(sd["logo"], 500) if (fetch and sd.get("logo")) else None
        crest[sd["tid"]] = img
        if not paste_logo(im, img, cx, cy, 200, shadow=True):
            RC.initials(D(im), cx, cy, sd["name"], 170, sd["col"] or (90, 90, 100))
    late.append(lambda o: LZ.white_text(o, (540, cy - 18), "VS", IN(110)))
    kt = big["t"].astimezone(tz)
    LZ.silver_bar(im, 540, 405, 380, 48, ("TBC" if big["tbd"] else f"{kt:%a %d %b}  •  {kt:%H:%M} {zl.split()[0]}").upper())
    if big["venue"]:
        late.append(lambda o: LZ.white_text(o, (540, 447), big["venue"], D(im).fit(big["venue"], lambda z: PO(z), 22, 250)))
    ny = 478
    for cx, sd, nm, seed in ((205, h, hn, 5), (875, a, an, 9)):
        c = LZ.CLUB_BANNER.get(nm) or LZ.banner_colour(sd["col"] or (60, 60, 70), sd["col2"], crest.get(sd["tid"]))
        mx = max(c)
        if 0 < mx < 225 and LZ.lum(c) > 40:
            c = tuple(min(255, int(v * 225 / mx)) for v in c)
        c = LZ.separate_from_background(c, pal)
        LZ.brush(im, cx, ny, 280, 64, c, seed=seed)
        f = D(im).fit(nm, lambda z: PO(z), 42, 262)
        late.append(lambda o, cx=cx, nm=nm, f=f: LZ.name_text(o, cx, ny + 3, nm, f))
    # ---- form guide
    y0 = 528
    late.append(lambda o, t=_panel(im, pal, y0, y0 + 56 + 4 * 52 + 8, "FORM GUIDE"): LZ.white_text(o, t[0], t[1], t[2]))
    rh, hr, ar = 52, rows_by.get(h["tid"]), rows_by.get(a["tid"])
    stats = [("POSITION", _ord(hr["pos"]) if hr else "–", _ord(ar["pos"]) if ar else "–"),
             ("POINTS", str(hr["pts"]) if hr else "–", str(ar["pts"]) if ar else "–"),
             ("GOAL DIFFERENCE", (f"+{hr['gd']}" if hr["gd"] > 0 else str(hr["gd"])) if hr else "–",
              (f"+{ar['gd']}" if ar["gd"] > 0 else str(ar["gd"])) if ar else "–")]
    d = ImageDraw.Draw(im)
    y = y0 + 56
    for i in range(4):
        d.rounded_rectangle([s(50), s(y + 3), s(1030), s(y + rh - 3)], s(8), fill=pal["row"] if i % 2 else pal["row2"])
        y += rh
    y = y0 + 56
    for lab, hv, av in stats:
        yc = y + rh / 2
        late.append(lambda o, yc=yc, lab=lab: LZ.white_text(o, (540, yc), lab, PO(24)))
        late.append(lambda o, yc=yc, hv=hv: LZ.text_sh(o, (205, yc), hv, IN(36), LZ.PTS, sh=2))
        late.append(lambda o, yc=yc, av=av: LZ.text_sh(o, (875, yc), av, IN(36), LZ.PTS, sh=2))
        y += rh
    yc = y + rh / 2
    late.append(lambda o, yc=yc: LZ.white_text(o, (540, yc), "LAST 5", PO(24)))
    for cx, sd in ((205, h), (875, a)):
        fm = form.get(sd["tid"]) or []
        for k, r in enumerate(fm):
            x = cx + (k - (len(fm) - 1) / 2) * 38
            col = W_ if r == "W" else D_ if r == "D" else L_
            d = ImageDraw.Draw(im)
            d.ellipse([s(x - 16), s(yc - 16), s(x + 16), s(yc + 16)], fill=col, outline=(255, 255, 255), width=s(1.5))
            late.append(lambda o, x=x, yc=yc, r=r: LZ.white_text(o, (x, yc + 1), r, PO(20)))
        if not fm:
            late.append(lambda o, cx=cx, yc=yc: LZ.white_text(o, (cx, yc), "–", PO(26)))
    # ---- the rest of the matchweek
    fy0 = y0 + 56 + 4 * 52 + 8 + 24
    rows = others[:9]
    rh2 = 42
    late.append(lambda o, t=_panel(im, pal, fy0, fy0 + 56 + len(rows) * rh2 + 8, "ALSO THIS MATCHWEEK"): LZ.white_text(o, t[0], t[1], t[2]))
    d = ImageDraw.Draw(im)
    y = fy0 + 56
    for i, m in enumerate(rows):
        d.rounded_rectangle([s(50), s(y + 2), s(1030), s(y + rh2 - 2)], s(8), fill=pal["row"] if i % 2 else pal["row2"])
        yc = y + rh2 / 2
        t = m["t"].astimezone(tz)
        when = "TBC" if m["tbd"] else f"{t:%a %H:%M}".upper()
        late.append(lambda o, yc=yc, when=when: LZ.text_sh(o, (66, yc), when, PO(22), LZ.PTS, anchor="lm", sh=2))
        hn2, an2 = RC.nice(lg, m["h"]["name"]), RC.nice(lg, m["a"]["name"])
        for x, sd in ((448, m["h"]), (632, m["a"])):
            img = fetch(sd["logo"], 120) if (fetch and sd.get("logo")) else None
            if not paste_logo(im, img, x, yc, 32, shadow=False):
                RC.initials(D(im), x, yc, sd["name"], 28, (90, 90, 100))
        late.append(lambda o, yc=yc, n=hn2: LZ.white_text(o, (424, yc), n, D(im).fit(n, lambda z: PO(z), 25, 220), anchor="rm"))
        late.append(lambda o, yc=yc: LZ.white_text(o, (540, yc), "vs", PO(22)))
        late.append(lambda o, yc=yc, n=an2: LZ.white_text(o, (656, yc), n, D(im).fit(n, lambda z: PO(z), 25, 220), anchor="lm"))
        y += rh2
    LZ.bottom_flag(im, pal)
    from PIL import ImageEnhance
    out = ImageEnhance.Color(im.convert("RGB")).enhance(1.32)
    out = ImageEnhance.Contrast(out).enhance(1.08)
    out = ImageEnhance.Sharpness(out).enhance(1.15).convert("RGBA")
    for fn in late:
        fn(out)
    return out.convert("RGB")


def build(lg, now):
    ms = next_round(lg, now)
    if not ms:
        print(f"[{lg}] no upcoming games found - preview skipped"); return False
    rows = sp.parse_standings(sp.http_json(sp.ESPN.format(lg=lg)))[0]["rows"]
    rows_by = {r["tid"]: r for r in rows}
    pos = {r["tid"]: r["pos"] for r in rows}
    big = min(ms, key=lambda m: pos.get(m["h"]["tid"], 30) + pos.get(m["a"]["tid"], 30))
    others = [m for m in ms if m is not big]
    vals = [rows_by[x]["mp"] + 1 for m in ms for x in (m["h"]["tid"], m["a"]["tid"]) if x in rows_by]
    mw = max(set(vals), key=vals.count) if vals else None
    form = {}
    for sd in (big["h"], big["a"]):
        f5 = last5(lg, sd["tid"], big["t"])
        form[sd["tid"]] = f5 if f5 else ([c for c in sd["form"]][-5:] if sd["form"] else [])
    import fa_pro
    img = fa_pro.render_preview(lg, big, others, rows_by, form, mw, ZoneInfo(TZ[lg][0]), TZ[lg][1], sp.fetch_logo)
    img.save(f"out/{lg}_fam_preview.png")
    tz, zl = ZoneInfo(TZ[lg][0]), TZ[lg][1]
    off = big["t"].astimezone(tz).utcoffset().total_seconds() / 3600
    zone = f"{zl} (GMT{'+' if off > 0 else '-'}{abs(off):g})" if off else f"{zl} (GMT)"
    name = sp.LEAGUES.get(lg, {}).get("name") or lg
    h, a = big["h"], big["a"]
    hn, an = RC.nice(lg, h["name"]), RC.nice(lg, a["name"])
    kt = big["t"].astimezone(tz)
    def line(sd, nm):
        r = rows_by.get(sd["tid"])
        f5 = form.get(sd["tid"]) or []
        bits = [f"{_ord(r['pos'])} place, {r['pts']} pts"] if r else []
        if f5:
            bits.append("last 5: " + " ".join(f5))
        return f"📊 {nm}: " + ", ".join(bits)
    cap = (f"🔥 MATCH PREVIEW | {name}" + (f" Matchweek {mw}" if mw else "") + "\n\n"
           f"{hn} vs {an}\n"
           f"📅 {kt:%a %d %b}, {'time TBC' if big['tbd'] else kt.strftime('%H:%M')} {zone}\n"
           + (f"🏟 {big['venue']}\n" if big["venue"] else "") + "\n"
           f"{line(h, hn)}\n{line(a, an)}\n")
    if others:
        cap += "\nAlso this matchweek:\n" + "\n".join(
            f"• {RC.nice(lg, m['h']['name'])} vs {RC.nice(lg, m['a']['name'])} "
            f"({'TBC' if m['tbd'] else m['t'].astimezone(tz).strftime('%a %H:%M')})" for m in others) + f"\n(kick-off times are {zone})\n"
    cap += f"\nWho wins this one? Drop your score prediction 👇\n\n#FutbolArena {HASH.get(lg, '')} #Football #Soccer"
    open(f"out/{lg}_fam_preview_caption.txt", "w").write(cap)
    json.dump(dict(big=dict(h=hn, a=an, t=big["t"].isoformat(), venue=big["venue"], tbd=big["tbd"]),
                   others=[dict(h=m["h"]["name"], a=m["a"]["name"], t=m["t"].isoformat(), tbd=m["tbd"]) for m in others],
                   table={x: dict(pos=rows_by[x]["pos"], pts=rows_by[x]["pts"], gd=rows_by[x]["gd"], team=rows_by[x]["team"])
                          for x in (h["tid"], a["tid"]) if x in rows_by},
                   form=form, form_games=DETAIL, espn_form={h["tid"]: h["form"], a["tid"]: a["form"]}, mw=mw),
              open(f"out/{lg}_fam_preview_data.json", "w"), indent=1, default=str)
    print(cap)
    return True
