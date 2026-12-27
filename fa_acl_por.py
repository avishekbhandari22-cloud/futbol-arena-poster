"""AFC Champions League Elite + Liga Portugal tables on Futbol Arena (Amisha, 28 Dec 2026, about 12 am Nepal). One-off, run from acl_por.yml.
House format: tonight's match + places 1-10 as the post, the other places as a pinned picture comment (AFC: the East Region too).
  python fa_acl_por.py [--test]"""
import argparse, os, sys, time
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter
import standings_post as sp, stadium as ST, fa_pro as FA, acl_por_data as X

LG = {"afc": "uefa.afc", "por": "por.1"}; A, P = LG["afc"], LG["por"]
ST.STYLE[A] = dict(emblem=2200); ST.STYLE[P] = dict(emblem=14)
FA.LABEL.update({A: "AFC CHAMPIONS LEAGUE ELITE WEST", P: "LIGA PORTUGAL"}); FA.COL.update({A: (20, 104, 232), P: (0, 140, 78)}); FA.TY.update({A: 440, P: 440})
FA.ZONES.update({A: (8, 8, 0, 99), P: (2, 3, 16, 17)})
FA.CLUB.update({"Al Wasl": (214, 158, 0), "Santa Clara": (200, 20, 36), "Estrela Amadora": (24, 70, 160)})
_photo = FA._photo


def photo(lg):
    if lg not in (A, P): return _photo(lg)
    w, h = 640, 2700
    if lg == P:      # the page's own Liga Portugal trophy picture, confetti specks removed
        im = Image.open(os.path.join(FA.HERE, "trophies", "por.1.jpg")).convert("RGB")
        im = im.resize((w, int(im.height * w / im.width)), Image.LANCZOS); o = Image.new("RGB", (w, h)); o.paste(im, (0, 0)); return o
    im = Image.new("RGB", (w, h)); d = ImageDraw.Draw(im)
    for y in range(h): d.line([(0, y), (w, y)], fill=FA.grad((10, 74, 190), (5, 24, 80), min(1, y / 1800)))
    l = Image.new("RGB", (w, h)); ld = ImageDraw.Draw(l)
    for x0, x1 in ((-60, 90), (90, 250), (320, 400), (470, 560), (600, 760)): ld.polygon([(x0 + 40, 800), (x0 + 110, 800), (x1 + 40, 2100), (x0 - 60, 2100)], fill=(40, 90, 170))
    return ImageChops.add(im, l.filter(ImageFilter.GaussianBlur(26)))
FA._photo = photo


def build(k, t, m):
    lg = LG[k]; r = t["main"]; mw = max(x["mp"] for x in r); top = "\n".join(f"{q} {x['team']} – {x['pts']} pts" for q, x in zip("🥇🥈🥉", r[:3]))
    img = FA.render_fa(lg, [dict(x) for x in r], m, sp.fetch_logo, mw)
    if k == "afc":
        FA.LABEL[lg] = "AFC CHAMPIONS LEAGUE ELITE · WEST"; pics = [(FA.render_fa_rest(lg, r, sp.fetch_logo, 11, mw), "📋 West Region: places 11-16")]
        FA.LABEL[lg] = "AFC CHAMPIONS LEAGUE ELITE · EAST"; pics.append((FA.render_fa_rest(lg, t["east"], sp.fetch_logo, 1, max(x["mp"] for x in t["east"])), "📋 The full East Region table"))
        n = next(x for x in r if x["tid"] == "817")
        cap = X.result(m) + ["", "🏆 AFC Champions League Elite table · West Region", "", top, "", X.lead(r), f"⭐ Cristiano Ronaldo's Al Nassr are {X.ordn(n['pos'])} on {n['pts']} points.",
                             "✅ The top 8 go to the Round of 16.", "", "📋 Places 11-16 and the East Region table are in the comments.", "", "Who wins Asia's biggest club trophy? 👇", "",
                             "#FutbolArena #ACLElite #AlNassr #Football"]
        txt = [f"{X.lead(r)} Can anyone from the West Region stop them? 🔥", "من سيفوز بدوري أبطال آسيا للنخبة هذا الموسم؟ 👇"]
    else:
        pics = [(FA.render_fa_rest(lg, r, sp.fetch_logo, 11, mw), "📋 Liga Portugal table: places 11-18")]
        cap = X.result(m) + ["", f"🏆 Liga Portugal table · Matchweek {mw}", "", top, "", X.lead(r), f"🔻 Bottom two: {r[16]['team']}, {r[17]['team']}", "", "📋 Places 11-18 are in the comments.", "",
                             "Porto, Benfica or Sporting: who finishes first? 👇", "", "#FutbolArena #LigaPortugal #Football #Soccer"]
        txt = [f"{X.lead(r)} Is the title race still open? 🔥", "Quem vai ser campeão esta época? 👇"]
    return img, "\n".join(cap), pics, txt


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--test", action="store_true"); a = ap.parse_args(); os.makedirs("out", exist_ok=True); bad = []
    page, tok = os.environ.get("FB_PAGE_ID"), os.environ.get("FB_PAGE_TOKEN")
    if a.test and page and tok: print("page can be read:", X.up("afc", page, tok) or "yes, nothing posted tonight yet")
    for i, k in enumerate(("afc", "por")):
        t, m = X.ready(k, a.test); img, cap, pics, txt = build(k, t, m)
        img.save(f"out/ap_fa_{k}.png"); [q.save(f"out/ap_fa_{k}_c{j}.png") for j, (q, _) in enumerate(pics, 1)]
        open(f"out/ap_fa_{k}.txt", "w").write(cap + "\n\n--- comments ---\n" + "\n".join([c for _, c in pics] + txt)); print(cap, "\n")
        if a.test: continue
        if i: time.sleep(180)
        if not X.publish("fa", k, page, tok, img, cap, pics, txt): bad.append(k)
    if bad: sys.exit(f"NOT POSTED: {bad}")


if __name__ == "__main__": main()
