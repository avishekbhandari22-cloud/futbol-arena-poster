"""Futbol Arena pictures for posting BY HAND (Dec 21 2026), while the page's Facebook key is refused.

python fa_manual.py --only eng.1,esp.1 [--hours 30]

For each league with games finished in the last `--hours` hours: the day's top match (same pick as fa_post.py)
drawn to match Amisha's Lazio 2-1 Roma standard (fa_lazio.py, Dec 21), the usual caption
(fa_post.caption) and places 11-end (fa_poster2.render_fa_rest) for the comment.
Writes out/<lg>_fam_main.png, out/<lg>_fam_rest.png, out/<lg>_fam_caption.txt. Never posts anything."""
import argparse, datetime as dt, os, sys
import standings_post as sp
import fa_post as FP
import fa_poster2 as FA2
import fa_result_card as RC
import fa_premium as PR
import fa_lazio as LZ


def scorers(comp, tid):
    order, by = [], {}
    for det in comp.get("details", []) or []:
        if not det.get("scoringPlay") or str(det.get("team", {}).get("id", "")) != tid:
            continue
        ath = (det.get("athletesInvolved") or [{}])[0]
        nm = ath.get("displayName") or ath.get("shortName") or "Goal"
        tag = " (OG)" if det.get("ownGoal") else (" (P)" if det.get("penaltyKick") else "")
        if nm not in by:
            by[nm] = []; order.append(nm)
        mn = ((det.get("clock") or {}).get("displayValue", "") or "").replace("'", "").strip()
        by[nm].append((f"{mn}'" if mn else "") + tag)
    # one line per player: "Bruno Fernandes 45+4' (P), 52'"
    return [f"{nm} {', '.join(x.strip() for x in by[nm] if x.strip())}".strip() for nm in order]


def match_info(lg, ev_id, now):
    for back in (0, 1, 2, 3):
        d = (now - dt.timedelta(days=back)).strftime("%Y%m%d")
        try:
            evs = sp.http_json(sp.ESPN_SB.format(lg=lg, d=d), tries=3).get("events", [])
        except Exception:
            continue
        for ev in evs:
            if str(ev["id"]) != str(ev_id):
                continue
            comp = ev["competitions"][0]
            h = next(c for c in comp["competitors"] if c["homeAway"] == "home")
            a = next(c for c in comp["competitors"] if c["homeAway"] == "away")
            def logo(c):
                t = c["team"]; return t.get("logo") or ((t.get("logos") or [{}])[0].get("href"))
            return dict(home=h["team"]["shortDisplayName"], away=a["team"]["shortDisplayName"],
                        hid=str(h["team"]["id"]), aid=str(a["team"]["id"]), hs=int(h["score"]), as_=int(a["score"]),
                        hlogo=logo(h), alogo=logo(a), hcol=RC.hexcol(h["team"].get("color"), (200, 30, 40)),
                        acol=RC.hexcol(a["team"].get("color"), (30, 80, 200)),
                        hcol2=RC.hexcol(h["team"].get("alternateColor"), None),
                        acol2=RC.hexcol(a["team"].get("alternateColor"), None),
                        hgoals=scorers(comp, str(h["team"]["id"])), agoals=scorers(comp, str(a["team"]["id"])))
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default="eng.1,esp.1,ita.1,ger.1,fra.1,ksa.1,tur.1")
    ap.add_argument("--hours", type=int, default=30)
    a = ap.parse_args()
    now = dt.datetime.now(dt.timezone.utc)
    os.makedirs("out", exist_ok=True)
    for lg in [x.strip() for x in a.only.split(",") if x.strip()]:
        if lg.startswith("table:"):     # full league table picture (fa_table.py), e.g. --only table:tur.1
            try:
                import fa_table
                fa_table.build(lg.split(":", 1)[1], now)
            except Exception as e:
                import traceback; traceback.print_exc()
                print(f"[{lg}] ERROR: {e}", file=sys.stderr)
            continue
        if lg.startswith("dump:"):      # save live data + crests for testing designs (fa_dump.py)
            import fa_dump
            fa_dump.build(now)
            continue
        if lg.startswith("leaders:"):   # one picture with the leaders of all 7 leagues (fa_leaders.py)
            try:
                import fa_leaders
                fa_leaders.build(now)
            except Exception as e:
                import traceback; traceback.print_exc()
                print(f"[{lg}] ERROR: {e}", file=sys.stderr)
            continue
        if lg.startswith("preview:"):   # match preview picture (fa_preview.py), e.g. --only preview:eng.1
            try:
                import fa_preview
                fa_preview.build(lg.split(":", 1)[1], now)
            except Exception as e:
                import traceback; traceback.print_exc()
                print(f"[{lg}] ERROR: {e}", file=sys.stderr)
            continue
        try:
            groups = sp.parse_standings(sp.http_json(sp.ESPN.format(lg=lg))); rows = groups[0]["rows"]
            mw = max(r["mp"] for r in rows)
            ms = sp.completed_results(lg, now, hours=a.hours)
            if not ms:
                print(f"[{lg}] no finished games in the last {a.hours} h - skipped"); continue
            top, ms = FP.pick_match(lg, rows, now)
            m = match_info(lg, top["ev"], now)
            if not m:
                print(f"[{lg}] match {top['ev']} not found on the scoreboard - skipped"); continue
            LZ.render(lg, m, [dict(r) for r in rows], sp.fetch_logo, mw).save(f"out/{lg}_fam_main.png")
            if len(rows) > 10:
                FA2.render_fa_rest(lg, rows, sp.fetch_logo, 11, mw).save(f"out/{lg}_fam_rest.png")
            cap = FP.caption(lg, rows, mw, False, ms)
            open(f"out/{lg}_fam_caption.txt", "w").write(cap)
            print(f"[{lg}] built: {m['home']} {m['hs']}-{m['as_']} {m['away']}\n{cap}\n")
        except Exception as e:
            import traceback; traceback.print_exc()
            print(f"[{lg}] ERROR: {e}", file=sys.stderr)


if __name__ == "__main__":
    main()
