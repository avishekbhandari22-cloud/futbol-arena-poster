"""One match's full-time score + scorers + top-10 table on Futbol Arena (Amisha, 26 Dec 2026), in the page's own look.
python fa_result.py --lg eng.1 --team Liverpool [--after 17] [--test]      --test: latest finished match, pictures only
Posts once per match (state/result_posts.json); places 11-end go in a pinned comment picture."""
import argparse, datetime as dt, os, sys, time
import standings_post as sp, result_lib as L, fa_post as FP, fa_pro as FA, fa_manual as FM, cups


def wait_final(L, lg, team, after, max_wait, test):
    """Wait for full time, then until `after` min later with a table that already counts the match. -> (event, rows)"""
    ev = L.find(lg, team, test)
    if not ev: sys.exit(f"no {team} match found on ESPN for {lg}")
    L.log("match:", ev["name"], ev["date"], ev["id"])
    if test: return ev, L.table(lg)
    tids = [str(c["team"]["id"]) for c in ev["competitions"][0]["competitors"]]; pre = {}; start = L.NOW()
    if not ev["competitions"][0]["status"]["type"].get("completed"):
        r0 = L.table(lg); pre = {t: L.mp_of(r0, t) for t in tids}; L.log("games played before:", pre)
    while not ev["competitions"][0]["status"]["type"].get("completed"):
        if (L.NOW() - start).total_seconds() > max_wait * 60: sys.exit("match not finished in time - nothing posted")
        L.log("status:", ev["competitions"][0]["status"]["type"].get("shortDetail")); time.sleep(60); ev = L.refresh(lg, ev)
    seen = L.NOW(); goal = seen + dt.timedelta(minutes=after if pre else 0); L.log("FULL TIME seen")
    for i in range(60):
        r1 = L.table(lg); time.sleep(20); r2 = L.table(lg); k = lambda rs: [(r["tid"], r["mp"], r["pts"]) for r in rs]
        ok = k(r1) == k(r2) and all(pre.get(t) is None or (L.mp_of(r2, t) or 0) > pre[t] for t in tids)
        if ok and L.NOW() >= goal: return L.refresh(lg, ev), r2
        L.log(f"waiting (table counts the match: {ok}), posting at {goal:%H:%M} UTC"); time.sleep(20 if L.NOW() >= goal else max(5, min(60, (goal - L.NOW()).total_seconds() - 20)))
    sys.exit("table never updated - nothing posted")


def caption(lg, m, rows, others):
    n = lambda t: L.RC.nice(lg, t); h, a = n(m["home"]), n(m["away"]); by = {r["tid"]: r for r in rows}
    out = [f"⚽ FT: {h} {m['hs']}-{m['as_']} {a} | {FP.NICE[lg]}", ""]
    out += [f"🎯 {t}: {', '.join(g)}" for t, g in ((h, m["hgoals"]), (a, m["agoals"])) if g]
    if m["hgoals"] or m["agoals"]: out.append("")
    for t, i in ((h, m["hid"]), (a, m["aid"])):
        r = by.get(i)
        if r: out.append(f"• {t}: {L.ordn(r['pos'])}, {r['pts']} pts from {r['mp']} games")
    if others: out += ["", "Other results today:"] + [f"• {x}" for x in others]
    out += ["", "🏆 Top 3: " + " | ".join(f"{r['team']} {r['pts']}" for r in rows[:3]), f"📋 Places 11-{len(rows)} are in the comments.", "",
            "Your man of the match? 👇", "", f"#FutbolArena #{FP.TAG[lg]} #Football"]
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--lg", required=True); ap.add_argument("--team", required=True)
    ap.add_argument("--after", type=int, default=17); ap.add_argument("--max-wait", type=int, default=240); ap.add_argument("--test", action="store_true")
    a = ap.parse_args(); lg = a.lg
    ev, rows = wait_final(L, lg, a.team, a.after, a.max_wait, a.test)
    m = FM.match_info(lg, ev["id"], dt.datetime.now(dt.timezone.utc)) or L.match_info(lg, ev)
    mw = max(r["mp"] for r in rows); img = FA.render_fa(lg, rows, m, sp.fetch_logo, mw); rest = FA.render_fa_rest(lg, rows, sp.fetch_logo, 11, mw)
    cap = caption(lg, m, rows, L.other_results(lg, ev, m)); os.makedirs("out", exist_ok=True)
    img.save("out/fa_result.png"); rest.save("out/fa_result_rest.png"); open("out/fa_result.txt", "w").write(cap); print(cap)
    page, tok = os.environ.get("FB_PAGE_ID"), os.environ.get("FB_PAGE_TOKEN")
    if a.test: L.log("test only - nothing posted; page key present:", bool(page and tok)); return
    if not (page and tok): sys.exit("NOT POSTED: no page key")
    if "fa" in L.state_load().get(ev["id"], []): L.log("already posted - nothing to do"); return
    res = L.post_with_retry("fa", page, tok, img, cap)
    if not res: sys.exit("NOT POSTED on Futbol Arena")
    pid = res.get("post_id") or res.get("id"); L.log(f"[fa] posted {pid}"); L.confirm("fa", pid, tok)
    L.push_files({L.STATE: {ev["id"]: ["fa"]}}, f"result posted: {lg} {ev['id']}")
    try:
        c = cups.fb_photo_comment(pid, tok, sp.to_png(rest), f"📋 {FP.NICE[lg]} table: places 11-{len(rows)}"); cups.fb_pin_comment(c["id"], tok); L.log("table comment pinned")
    except Exception as e: L.log("table comment failed:", str(e)[:120])
    try: sp.fb_like(pid, tok); L.log("liked")
    except Exception as e: L.log("like failed:", str(e)[:120])


if __name__ == "__main__":
    main()
