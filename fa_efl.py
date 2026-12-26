"""EFL Championship table on Futbol Arena (Amisha, 26 Dec 2026). Run by hand from efl.yml.
House format: latest top match + places 1-10 as the post, places 11-24 as a pinned picture comment.
The Championship settings are added only while this runs; the automatic posts are not changed.
  python fa_efl.py [--dry-run]"""
import argparse, datetime as dt, os, re, sys, time
from PIL import Image, ImageChops, ImageDraw, ImageFilter
import standings_post as sp, stadium as ST, fa_post as FP, fa_manual as FM, fa_pro as FA, fa_result_card as RC, cups

LG = "eng.2"
ALIAS = {"Sheff Utd": "Sheffield Utd", "Sheffield United": "Sheffield Utd", "Preston North End": "Preston", "Boro": "Middlesbrough", "Norwich City": "Norwich", "Lincoln City": "Lincoln"}
ST.STYLE[LG] = dict(emblem=24); FA.LABEL[LG] = "CHAMPIONSHIP"; FA.NAME[LG] = "EFL CHAMPIONSHIP"; FA.COL[LG] = (14, 128, 214); FA.TY[LG] = 440
FA.ZONES[LG] = (2, 8, 0, 22); FA.LEGEND[LG] = ("Promotion", "Play-offs", "", "Relegation"); FP.NICE[LG] = "Championship"; FP.TAG[LG] = "EFLChampionship"
_nice = RC.nice; RC.nice = lambda lg, n: ALIAS.get(n, n) if lg == LG else _nice(lg, n)
_photo = FA._photo


DAY = os.environ.get("EFL_DATE") or ""   # e.g. 20261226 for the scheduled 4 am post


def fresh_rows(load, tries=7):
    """Scheduled post: wait until the table already includes the day's finished games, otherwise do not post."""
    for i in range(tries):
        rows, evs = load(); done = sum(bool(e["competitions"][0]["status"]["type"].get("completed")) for e in evs)
        if not DAY or (done and sum(r["mp"] for r in rows) >= 24 * 22 + 2 * done): return rows, evs
        print(f"table not updated yet ({done} finished, {sum(r['mp'] for r in rows)} games counted)")
        if i < tries - 1: time.sleep(300)
    sys.exit("table still not updated - not posting")


def already(page, tok):
    """True when a Championship post is on the page since 21:00 UTC on the day (so a backup run never posts twice)."""
    if not DAY: return False
    import urllib.parse, urllib.request, json
    since = f"{DAY[:4]}-{DAY[4:6]}-{DAY[6:]}T21:00:00"
    try:
        q = urllib.parse.urlencode(dict(fields="message,created_time", limit=15, access_token=tok))
        with urllib.request.urlopen(f"https://graph.facebook.com/v21.0/{page}/posts?{q}", timeout=30) as r: data = json.load(r)["data"]
        return any("Championship" in (p.get("message") or "") and p["created_time"][:19] >= since for p in data)
    except Exception as e:
        print("could not check earlier posts:", type(e).__name__); return os.environ.get("BACKUP") == "true"


def load():
    d = DAY or dt.datetime.now(dt.timezone.utc).strftime("%Y%m%d")
    return sp.parse_standings(sp.http_json(sp.ESPN.format(lg=LG)))[0]["rows"], sp.http_json(sp.ESPN_SB.format(lg=LG, d=d)).get("events", [])


def photo(lg):
    """No trophy photo for this league: stadium light beams with the league logo instead."""
    if lg != LG: return _photo(lg)
    w, h = 640, 2700; im = Image.new("RGB", (w, h)); d = ImageDraw.Draw(im)
    for y in range(h): d.line([(0, y), (w, y)], fill=FA.grad((8, 60, 120), (4, 24, 60), y / h))
    l = Image.new("RGB", (w, h)); ld = ImageDraw.Draw(l)
    for x0, x1 in ((-60, 90), (90, 250), (320, 400), (470, 560), (600, 760)):
        ld.polygon([(x0 + 40, 800), (x0 + 110, 800), (x1 + 40, 2100), (x0 - 60, 2100)], fill=(40, 96, 150))
    im = ImageChops.add(im, l.filter(ImageFilter.GaussianBlur(26))).convert("RGBA")
    return im.convert("RGB")
FA._photo = photo
_crest = FA.crest


def crest(im, logo, cx, cy, box, name="?"):
    """White cut-out edge for the dark blue crests that disappear on the navy rows."""
    if logo is not None and name in ("QPR", "Millwall", "Preston", "Queens Park Rangers"): FA.sticker(im, logo, cx, cy, box * .93, 2.4, name)
    else: _crest(im, logo, cx, cy, box, name)
FA.crest = crest
nm = lambda r: ALIAS.get(r["team"], r["team"])


def scorers(c, tid):
    """Goalscorers of one club, e.g. "Hardie 79', Smith 12', 40' pen"."""
    out = {}
    for d in c.get("details") or []:
        if not d.get("scoringPlay") or d.get("shootout") or str((d.get("team") or {}).get("id")) != tid: continue
        p = (d.get("athletesInvolved") or [{}])[0]; n = p.get("shortName") or p.get("displayName") or ""; n = re.sub(r"^[A-Z]\. ", "", n)
        if n: out.setdefault(n, []).append((d.get("clock") or {}).get("displayValue", "") + (" og" if d.get("ownGoal") else " pen" if d.get("penaltyKick") else ""))
    return ", ".join(f"{n} {', '.join(t)}" for n, t in out.items())


def results(evs):
    out = []
    for e in evs:
        c = e["competitions"][0]
        if not c["status"]["type"].get("completed"): continue
        h, a = (next(x for x in c["competitors"] if x["homeAway"] == q) for q in ("home", "away")); n = lambda t: ALIAS.get(t["team"].get("shortDisplayName"), t["team"].get("shortDisplayName"))
        out.append(f"{n(h)} {h['score']}-{a['score']} {n(a)}"); g = " / ".join(x for x in (scorers(c, str(h["team"]["id"])), scorers(c, str(a["team"]["id"]))) if x)
        if g: out.append(f"   ⚽ {g}")
    return ["🔔 Full-time today", *out, ""] if out else []


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--dry-run", action="store_true"); a = ap.parse_args()
    rows, evs = fresh_rows(load); now = dt.datetime.now(dt.timezone.utc)
    if len(rows) != 24: sys.exit(f"expected 24 clubs, got {len(rows)} - not posting")
    mw = max(r["mp"] for r in rows); top, ms = FP.pick_match(LG, rows, now)
    m = (FM.match_info(LG, top["ev"], now) if top and top.get("ev") else None) or top
    print("match:", m and (m["home"], m["hs"], m["as_"], m["away"]), "finished today:", len(ms))
    for x in ms: x["home"], x["away"] = ALIAS.get(x["home"], x["home"]), ALIAS.get(x["away"], x["away"])
    n = len(evs); done = sum(bool(e["competitions"][0]["status"]["type"].get("completed")) for e in evs)
    note = "" if not n else (f"Table before today's {n} Boxing Day games." if not done else f"Table after {'all ' + str(n) if done == n else str(done) + ' of ' + str(n)} Boxing Day games.")
    img = FA.render_fa_rest(LG, rows, sp.fetch_logo, 1, mw); cap = []      # all 24 clubs in one picture, results in the caption (Amisha, 26 Dec)
    gap = rows[7]["pts"] - rows[8]["pts"]
    cap += [f"📊 EFL Championship: who is going up?", "", f"1️⃣ {nm(rows[0])} – {rows[0]['pts']} pts", f"2️⃣ {nm(rows[1])} – {rows[1]['pts']} pts",
            f"3️⃣ {nm(rows[2])} – {rows[2]['pts']} pts", "", f"{nm(rows[7])} hold the last play-off place, " + (f"{gap} point{'s' if gap != 1 else ''} ahead of {nm(rows[8])}." if gap else f"level on points with {nm(rows[8])}."),
            note, ""] + results(evs) + [ "Which two clubs go up automatically? 👇", "", "#FutbolArena #EFLChampionship #Football"]
    cap = "\n".join(cap); print(cap); os.makedirs("out", exist_ok=True); p1 = sp.to_png(img)
    open("out/efl_fa_main.png", "wb").write(p1); open("out/efl_fa.txt", "w").write(cap)
    if a.dry_run: return
    page, tok = os.environ["FB_PAGE_ID"], os.environ["FB_PAGE_TOKEN"]
    if already(page, tok): print("[fa] already posted - skipped"); return
    try: res = sp.fb_post_photo(page, tok, p1, cap)
    except Exception as e: sys.exit(f"[fa] ERROR posting: {e} {e.read().decode('utf-8', 'replace')[:400] if hasattr(e, 'read') else ''}")
    pid = res.get("post_id") or res["id"]; print(f"[fa] posted {pid}"); time.sleep(5)
    try: sp.fb_like(pid, tok); print("[fa] liked")
    except Exception as e: print("[fa] like failed:", e)


if __name__ == "__main__": main()
