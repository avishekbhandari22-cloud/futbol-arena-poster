"""Futbol Arena FULL LEAGUE TABLE picture + caption (Dec 24 2026), for posting by hand. Never posts.

Called from fa_manual.py with --only table:tur.1
Same approved look as fa_lazio.py (stadium lights, league badge, glossy table, flat white text, yellow points).
Writes out/<lg>_fam_table.png, out/<lg>_fam_table_caption.txt, out/<lg>_fam_table_data.json."""
import datetime as dt, json
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
import standings_post as sp
import fa_result_card as RC
import fa_lazio as LZ
from fa_lazio import s, PO, IN, D, WHITE, grad, paste_logo

HASH = {"eng.1": "#PremierLeague", "esp.1": "#LaLiga", "ita.1": "#SerieA", "ger.1": "#Bundesliga",
        "fra.1": "#Ligue1", "tur.1": "#SuperLig", "ksa.1": "#RSL"}


def _ord(n):
    return f"{n}{'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"


def render(lg, rows, mw, fetch):
    pal = LZ.PAL.get(lg, LZ.PAL["ita.1"])
    im = LZ.stadium(lg, pal)
    LZ.ribbons(im, pal, 70)
    LZ.badge(im, lg, fetch, pal)
    LZ.fa_mark(im)
    late = []
    n = len(rows)
    rh = 52 if n > 18 else 54 if n > 16 else 58
    hh = 44
    hy = 192
    late.append(lambda o: LZ.white_text(o, (540, hy), "LEAGUE TABLE", IN(52)))
    sub = f"AFTER MATCHWEEK {mw}" if mw else ""
    if sub:
        late.append(lambda o: LZ.text_sh(o, (540, hy + 42), sub, PO(26), LZ.PTS, sh=2))
    px0, px1 = 42, 1038
    ty0 = hy + 70
    yh = ty0 + 8
    ty1 = yh + hh + rh * n + 10
    pan = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(pan).rounded_rectangle([s(px0), s(ty0), s(px1), s(ty1)], s(22), fill=pal["panel"] + (238,))
    im.alpha_composite(pan)
    gl = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(gl).rounded_rectangle([s(px0 - 3), s(ty0 - 3), s(px1 + 3), s(ty1 + 3)], s(24), outline=pal["edge"] + (255,), width=s(3))
    im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(s(5))))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([s(px0), s(ty0), s(px1), s(ty1)], s(22), outline=pal["edge"], width=s(2))
    cols = dict(pos=92, logo=172, team=212, p=640, w=716, gd=820, pts=956)
    for k, t in (("pos", "#"), ("p", "P"), ("w", "W"), ("gd", "GD"), ("pts", "PTS")):
        late.append(lambda o, k=k, t=t: LZ.white_text(o, (cols[k], yh + hh / 2), t, PO(26)))
    late.append(lambda o: LZ.white_text(o, (cols["team"], yh + hh / 2), "TEAM", PO(26), anchor="lm"))
    d.line([(s(px0 + 14), s(yh + hh)), (s(px1 - 14), s(yh + hh))], fill=pal["edge"], width=s(1.5))
    y = yh + hh + 4
    for i, r in enumerate(rows):
        if i == 0:
            lr = Image.new("RGBA", (s(px1 - px0 - 16), s(rh - 4)))
            ld = ImageDraw.Draw(lr)
            for yy in range(lr.height):
                ld.line([(0, yy), (lr.width, yy)], fill=grad(pal["lead"][0], pal["lead"][1], yy / lr.height) + (255,))
            mk = Image.new("L", lr.size, 0); ImageDraw.Draw(mk).rounded_rectangle([0, 0, lr.width - 1, lr.height - 1], s(10), fill=255)
            lr.putalpha(mk)
            glw = Image.new("RGBA", im.size, (0, 0, 0, 0))
            ImageDraw.Draw(glw).rounded_rectangle([s(px0 + 8), s(y + 2), s(px1 - 8), s(y + rh - 2)], s(12), fill=pal["glow"] + (200,))
            im.alpha_composite(glw.filter(ImageFilter.GaussianBlur(s(8))))
            im.alpha_composite(lr, (s(px0 + 8), s(y + 2)))
            d = ImageDraw.Draw(im)
            d.rounded_rectangle([s(px0 + 8), s(y + 2), s(px1 - 8), s(y + rh - 2)], s(10), outline=(255, 255, 255), width=s(1.5))
        else:
            d.rounded_rectangle([s(px0 + 8), s(y + 3), s(px1 - 8), s(y + rh - 3)], s(8), fill=pal["row"] if i % 2 else pal["row2"])
        cyr = y + rh / 2
        logo = fetch(r.get("logo"), 160) if (fetch and r.get("logo")) else None
        if not paste_logo(im, logo, cols["logo"], cyr, rh - 18, shadow=True):
            RC.initials(D(im), cols["logo"], cyr, r["team"], rh - 22, (90, 90, 100))
        d = ImageDraw.Draw(im)
        nm = RC.nice(lg, r["team"])
        fz = 30 if rh >= 54 else 28
        late.append(lambda o, c=cyr, v=str(r["pos"]): LZ.white_text(o, (cols["pos"], c), v, PO(fz)))
        late.append(lambda o, c=cyr, v=nm: LZ.white_text(o, (cols["team"], c), v, D(im).fit(v, lambda z: PO(z), fz, 380), anchor="lm"))
        late.append(lambda o, c=cyr, v=str(r["mp"]): LZ.white_text(o, (cols["p"], c), v, PO(fz)))
        late.append(lambda o, c=cyr, v=str(r["w"]): LZ.white_text(o, (cols["w"], c), v, PO(fz)))
        gd = r.get("gd", 0)
        late.append(lambda o, c=cyr, v=(f"+{gd}" if gd > 0 else str(gd)): LZ.white_text(o, (cols["gd"], c), v, PO(fz)))
        late.append(lambda o, c=cyr, v=str(r["pts"]): LZ.text_sh(o, (cols["pts"], c), v, IN(fz + 6), LZ.PTS, sh=2))
        y += rh
    if ty1 < 1250:
        LZ.bottom_flag(im, pal)
    out = ImageEnhance.Color(im.convert("RGB")).enhance(1.32)
    out = ImageEnhance.Contrast(out).enhance(1.08)
    out = ImageEnhance.Sharpness(out).enhance(1.15).convert("RGBA")
    for fn in late:
        fn(out)
    return out.convert("RGB")


def build(lg, now):
    rows = sp.parse_standings(sp.http_json(sp.ESPN.format(lg=lg)))[0]["rows"]
    mps = [r["mp"] for r in rows]
    mw = max(set(mps), key=mps.count) if mps else None
    import fa_pro
    fa_pro.render_fa_rest(lg, rows, sp.fetch_logo, 1, mw).save(f"out/{lg}_fam_table.png")
    name = sp.LEAGUES.get(lg, {}).get("name") or lg
    r1, r2, r3 = rows[0], rows[1], rows[2]
    gap = r1["pts"] - r2["pts"]
    lead = (f"{r1['team']} lead by {gap} point{'s' if gap != 1 else ''}." if gap > 0
            else f"{r1['team']} and {r2['team']} are level on {r1['pts']} points.")
    bottom = rows[-3:]
    cap = (f"🏆 {name} table" + (f" after Matchweek {mw}" if mw else "") + "\n\n"
           f"🥇 {r1['team']} – {r1['pts']} pts\n🥈 {r2['team']} – {r2['pts']} pts\n🥉 {r3['team']} – {r3['pts']} pts\n\n"
           f"{lead}\n"
           f"⬇️ Bottom three: " + ", ".join(f"{r['team']} ({r['pts']})" for r in bottom) + "\n\n"
           f"Who finishes top this season? 👇\n\n#FutbolArena {HASH.get(lg, '')} #Football #Soccer")
    open(f"out/{lg}_fam_table_caption.txt", "w").write(cap)
    json.dump(dict(mw=mw, built=now.isoformat(), rows=[{k: r[k] for k in ("pos", "team", "mp", "w", "d", "l", "gf", "ga", "gd", "pts")} for r in rows]),
              open(f"out/{lg}_fam_table_data.json", "w"), indent=1)
    print(cap)
    return True
