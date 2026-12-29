"""Futbol Arena: Liga Portugal and Championship tables, 30 Dec 2026 (see m30_data.py).  python fa_m30.py [--test]
Liga Portugal: match + places 1-10 as the post, 11-18 as the pinned comment. Championship: all 24 clubs in one picture."""
import os, sys
import standings_post as sp, fa_pro as FA, fa_efl as F, fa_ned_por as P, acl_por_data as X, m30_data as M

FA.CLUB.setdefault("Benfica", (214, 10, 24)); FA.CLUB.setdefault("Sporting CP", (0, 118, 66))


def build(p, k, r, ev):
    mw = max(x["mp"] for x in r)
    if k == "efl":
        n = F.nm; g = r[7]["pts"] - r[8]["pts"]; res = F.results(ev)
        cap = ["📊 EFL Championship: who is going up?", ""] + [f"{q} {n(x)} – {x['pts']} pts" for q, x in zip(("1️⃣", "2️⃣", "3️⃣"), r)] + ["", f"{n(r[7])} hold the last play-off place, " + (f"{g} point{'s' if g != 1 else ''} ahead of {n(r[8])}." if g else f"level on points with {n(r[8])}."),
               f"Table after all {len(ev)} of Tuesday's games.", ""] + [x.replace("Full-time today", "Tuesday's results") for x in res] + ["Which two clubs go up automatically? 👇", "", "#FutbolArena #EFLChampionship #Football"]
        return FA.render_fa_rest(F.LG, r, sp.fetch_logo, 1, mw), "\n".join(cap), [], [f"Can anyone stop {n(r[0])}? 👇"]
    m, oth = M.derby(r, ev); img = FA.render_fa("por.1", [dict(x) for x in r], m, sp.fetch_logo, mw); rest = FA.render_fa_rest("por.1", r, sp.fetch_logo, 11, mw)
    cap = X.result(m) + (["", "Other result:"] + [f"• {o}" for o in oth] if oth else []) + ["", "🏆 Liga Portugal table after the Lisbon derby", "", *[f"{q} {x['team']} – {x['pts']} pts" for q, x in zip("🥇🥈🥉", r[:3])], "", X.lead(r), "📋 Places 11-18 are in the comments.", "",
                       "Benfica or Sporting: who finishes higher this season? 👇", "", "#FutbolArena #LigaPortugal #DerbyDeLisboa #Football"]
    return img, "\n".join(cap), [(rest, "📋 Liga Portugal table: places 11-18")], ["Quem foi o homem do jogo? 👇"]


M.run({"fa": (os.environ["FB_PAGE_ID"], os.environ["FB_PAGE_TOKEN"])}, build, "--test" in sys.argv)
