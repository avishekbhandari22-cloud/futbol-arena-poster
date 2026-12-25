"""Futbol Arena "TOP AT CHRISTMAS" picture (Dec 25 2026), for posting by hand. Never posts.

One picture for all 7 leagues: a band per league in its own colour with the league badge, the leader big
(crest, name, points, lead) and 2nd / 3rd on the right. New format, not another top-10 table.
Called from fa_manual.py with --only leaders:all
Writes out/all_fam_leaders.png, out/all_fam_leaders_caption.txt, out/all_fam_leaders_data.json."""
import datetime as dt, json
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
import standings_post as sp
import fa_result_card as RC
import fa_lazio as LZ
from fa_lazio import s, PO, IN, BC, D, grad, paste_logo, W

ORDER = ["eng.1", "esp.1", "ita.1", "ger.1", "fra.1", "tur.1", "ksa.1"]
NICE = {"eng.1": "Premier League", "esp.1": "LaLiga", "ita.1": "Serie A", "ger.1": "Bundesliga", "fra.1": "Ligue 1",
        "ksa.1": "Saudi Pro League", "tur.1": "Süper Lig"}
FLAG = {"eng.1": "🏴󠁧󠁢󠁥󠁮󠁧󠁿", "esp.1": "🇪🇸", "ita.1": "🇮🇹", "ger.1": "🇩🇪", "fra.1": "🇫🇷", "tur.1": "🇹🇷", "ksa.1": "🇸🇦"}
BAND = {"eng.1": ((132, 40, 220), (62, 10, 120)), "esp.1": ((232, 44, 58), (120, 10, 28)), "ita.1": ((30, 110, 240), (8, 40, 130)),
        "ger.1": ((205, 20, 30), (72, 4, 10)), "fra.1": ((20, 150, 190), (4, 62, 96)), "tur.1": ((245, 120, 20), (140, 48, 4)),
        "ksa.1": ((20, 160, 86), (4, 74, 38))}
BG = dict(LZ.PAL["ita.1"], sky=(6, 18, 70), deep=(2, 8, 34), glow=(60, 110, 230))


def lead_txt(rows):
    g = rows[0]["pts"] - rows[1]["pts"]
    return f"{g} PT{'S' if g != 1 else ''} CLEAR" if g > 0 else "LEVEL ON POINTS"


def render(tables, fetch):
    im = LZ.stadium("ita.1", BG)
    LZ.fa_mark(im)
    late = [lambda o: LZ.white_text(o, (540, 126), "TOP AT CHRISTMAS", IN(82)),
            lambda o: LZ.text_sh(o, (540, 190), "WHO LEADS EACH LEAGUE  •  25 DEC 2026", PO(29), LZ.PTS, sh=2)]
    x0, x1, y, h, gap = 34, 1046, 224, 143, 8
    for lg in ORDER:
        rows = tables.get(lg)
        if not rows:
            raise RuntimeError(f"{lg}: no table")
        c1, c2 = BAND[lg]
        w = s(x1 - x0)
        b = Image.new("RGB", (w, 1)); b.putdata([grad(c1, c2, max(0, (i / w - .15)) / .6) for i in range(w)])
        b = b.resize((w, s(h))).convert("RGBA")
        mk = Image.new("L", b.size, 0); ImageDraw.Draw(mk).rounded_rectangle([0, 0, w - 1, s(h) - 1], s(20), fill=255); b.putalpha(mk)
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle([s(x0), s(y + 6), s(x1), s(y + h + 6)], s(20), fill=(0, 0, 0, 170))
        im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(s(6))))
        im.alpha_composite(b, (s(x0), s(y)))
        d = ImageDraw.Draw(im); cy = y + h / 2
        d.rounded_rectangle([s(x0), s(y), s(x1), s(y + h)], s(20), outline=grad(c1, (255, 255, 255), .45), width=s(2))
        # league badge
        d.rounded_rectangle([s(x0 + 12), s(y + 12), s(x0 + 128), s(y + h - 12)], s(16), fill=(255, 255, 255))
        logo = fetch(RC.LEAGUE_LOGO.format(id=LZ.LEAGUE[lg]["emblem"]), 400) if fetch else None
        if not paste_logo(im, logo, x0 + 70, cy, 96, shadow=False):
            ImageDraw.Draw(im).text((s(x0 + 70), s(cy)), NICE[lg][:2], font=BC("ExtraBold", 50), fill=(20, 20, 30), anchor="mm")
        # leader
        r = rows[0]; lo = fetch(r["logo"], 400) if fetch else None
        if not paste_logo(im, lo, 230, cy, 108, shadow=True, glow=(255, 255, 255)):
            RC.initials(D(im), 230, cy, r["team"], 96, (60, 60, 80))
        nm = RC.nice(lg, r["team"])
        late.append(lambda o, c=cy, v=nm: LZ.white_text(o, (300, c - 20), v, D(im).fit(v, PO, 46, 258), anchor="lm"))
        late.append(lambda o, c=cy, v=lead_txt(rows): LZ.white_text(o, (300, c + 28), v, PO(23), anchor="lm"))
        late.append(lambda o, c=cy, v=str(r["pts"]): LZ.text_sh(o, (622, c - 10), v, IN(74), LZ.PTS, sh=2))
        late.append(lambda o, c=cy: LZ.white_text(o, (622, c + 44), "PTS", PO(20)))
        # 2nd and 3rd
        pan = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ImageDraw.Draw(pan).rounded_rectangle([s(690), s(y + 10), s(x1 - 10), s(y + h - 10)], s(14), fill=(0, 0, 0, 120))
        im.alpha_composite(pan)
        for k, q in enumerate(rows[1:3]):
            yy = cy + (-30 if k == 0 else 30)
            qi = fetch(q["logo"], 200) if fetch else None
            if not paste_logo(im, qi, 758, yy, 46, shadow=False, glow=(255, 255, 255)):
                RC.initials(D(im), 758, yy, q["team"], 40, (60, 60, 80))
            late.append(lambda o, c=yy, v=str(q["pos"]): LZ.white_text(o, (714, c), v, PO(28)))
            late.append(lambda o, c=yy, v=RC.nice(lg, q["team"]): LZ.white_text(o, (792, c), v, D(im).fit(v, PO, 29, 180), anchor="lm"))
            late.append(lambda o, c=yy, v=str(q["pts"]): LZ.text_sh(o, (1002, c), v, IN(33), LZ.PTS, sh=2))
        y += h + gap
    out = ImageEnhance.Color(im.convert("RGB")).enhance(1.15).convert("RGBA")
    for fn in late:
        fn(out)
    return out.convert("RGB")


def caption(t):
    out = ["🎄 Top at Christmas! Here is who leads each league on 25 December:", ""]
    for lg in ORDER:
        a, b = t[lg][0], t[lg][1]; g = a["pts"] - b["pts"]
        out.append(f"{FLAG[lg]} {NICE[lg]}: {RC.nice(lg, a['team'])} – {a['pts']} pts " +
                   (f"({g} clear of {RC.nice(lg, b['team'])})" if g > 0 else f"(level with {RC.nice(lg, b['team'])})"))
    big = max(ORDER, key=lambda l: t[l][0]["pts"] - t[l][1]["pts"]); g = t[big][0]["pts"] - t[big][1]["pts"]
    if g > 0 and sum(t[l][0]["pts"] - t[l][1]["pts"] == g for l in ORDER) == 1:
        out += ["", f"🔥 Biggest lead: {RC.nice(big, t[big][0]['team'])}, {g} points in front."]
    out += ["", "Which of these leaders will NOT win the title? 👇", "",
            "#FutbolArena #PremierLeague #LaLiga #SerieA #Bundesliga #Ligue1 #SuperLig #RSL"]
    return "\n".join(out)


def build(now):
    t = {lg: sp.parse_standings(sp.http_json(sp.ESPN.format(lg=lg)))[0]["rows"] for lg in ORDER}
    for lg in ORDER:   # crests and league logos, so designs can be tested offline
        for k, r in enumerate(t[lg][:3]):
            i = sp.fetch_logo(r["logo"], 500)
            if i: i.save(f"out/{lg}_fam_c{k + 1}.png")
        i = sp.fetch_logo(RC.LEAGUE_LOGO.format(id=LZ.LEAGUE[lg]["emblem"]), 500)
        if i: i.save(f"out/{lg}_fam_lg.png")
    render(t, sp.fetch_logo).save("out/all_fam_leaders.png")
    cap = caption(t); open("out/all_fam_leaders_caption.txt", "w").write(cap); print(cap)
    json.dump(dict(built=now.isoformat(), tables={lg: [{k: r[k] for k in ("pos", "team", "mp", "w", "d", "l", "gd", "pts")} for r in t[lg][:5]] for lg in ORDER}),
              open("out/all_fam_leaders_data.json", "w"), indent=1, ensure_ascii=False)
