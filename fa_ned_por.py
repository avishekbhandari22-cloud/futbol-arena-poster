"""Liga Portugal update + Eredivisie table on Futbol Arena (Amisha, 29 Dec 2026): match + places 1-10 as the post, 11-18 as the pinned comment. Run from ned_por.yml.
  python fa_ned_por.py [--test]"""
import argparse, os, sys, time
from PIL import Image
import standings_post as sp, stadium as ST, fa_pro as FA, acl_por_data as X, ned_por_data as N

ST.STYLE["por.1"] = dict(emblem=14); ST.STYLE["ned.1"] = dict(emblem=11)
FA.LABEL.update({"por.1": "LIGA PORTUGAL", "ned.1": "EREDIVISIE"}); FA.COL.update({"por.1": (0, 140, 78), "ned.1": (240, 104, 0)}); FA.TY.update({"por.1": 440, "ned.1": 440})
FA.ZONES.update({"por.1": (2, 3, 16, 17), "ned.1": (3, 4, 16, 17)})
FA.CLUB.update({"FC Porto": (0, 84, 170), "Nacional": (34, 34, 38), "PSV": (222, 16, 28), "PSV Eindhoven": (222, 16, 28), "PEC Zwolle": (0, 88, 176)})
_photo = FA._photo


def photo(lg):
    if lg not in ("por.1", "ned.1"): return _photo(lg)
    im = Image.open(os.path.join(FA.HERE, "trophies", lg + ".jpg")).convert("RGB"); im = im.resize((640, int(im.height * 640 / im.width)), Image.LANCZOS)
    o = Image.new("RGB", (640, 2700)); o.paste(im, (0, 0)); return o
FA._photo = photo


def build(k, r, m, oth):
    lg = N.C[k]["lg"]; mw = max(x["mp"] for x in r); g = r[0]["pts"] - r[1]["pts"]; top = [f"{q} {x['team']} – {x['pts']} pts" for q, x in zip("🥇🥈🥉", r[:3])]
    img = FA.render_fa(lg, [dict(x) for x in r], m, sp.fetch_logo, mw); rest = FA.render_fa_rest(lg, r, sp.fetch_logo, 11, mw)
    if k == "por":
        cap = X.result(m) + ["", "Other results:"] + [f"• {o}" for o in oth] + ["", f"🏆 Liga Portugal table · Matchweek {mw}", "", *top, "", X.lead(r), "📋 Places 11-18 are in the comments.", "",
                             "Benfica vs Sporting is next. Your score prediction? 👇", "", "#FutbolArena #LigaPortugal #FCPorto #Football"]
        txt = [f"{r[0]['team']} are still unbeaten in the league. Who will beat them first? 🔥" if r[0]["l"] == 0 else f"{X.lead(r)} Is the title race over? 🔥", "Qual é o teu prognóstico para o Benfica - Sporting? 👇"]
    else:
        cap = [f"🏆 Eredivisie table at the winter break · Matchweek {mw}", "", *top, "", X.lead(r), "", "⚽ Leaders' last game: " + f"{m['home']} {m['hs']}-{m['as_']} {m['away']}", "📅 The league returns on 8 January.",
               "📋 Places 11-18 are in the comments.", "", "PSV, Ajax or someone else: who wins the title? 👇", "", "#FutbolArena #Eredivisie #PSV #Football"]
        txt = ["Which Eredivisie club has impressed you most so far? 👇", "Wie pakt de titel dit seizoen? 👇"]
    return img, "\n".join(cap), [(rest, f"📋 {'Liga Portugal' if k == 'por' else 'Eredivisie'} table: places 11-18")], txt


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--test", action="store_true"); a = ap.parse_args(); os.makedirs("out", exist_ok=True); bad = []
    page, tok = os.environ.get("FB_PAGE_ID"), os.environ.get("FB_PAGE_TOKEN")
    if a.test: N.check("fa", page, tok)
    for i, k in enumerate(("por", "ned")):
        r, m, oth = N.load(k); x = build(k, r, m, oth); x[0].save(f"out/np_fa_{k}.png"); x[2][0][0].save(f"out/np_fa_{k}_c.png")
        open(f"out/np_fa_{k}.txt", "w").write(x[1]); print(x[1], "\n--", x[3], "\n")
        if a.test: continue
        if i: time.sleep(120)
        if not X.publish("fa", k, page, tok, *x): bad.append(k)
    if bad: sys.exit(f"NOT POSTED: {bad}")


if __name__ == "__main__": main()
