"""Futbol Arena: Liga Portugal table, 31 Dec 2026: match + places 1-10, places 11-18 as the pinned comment (see p31_data.py).  python p31.py [--test]"""
import os, sys
import standings_post as sp, fa_pro as FA, fa_ned_por, acl_por_data as X, p31_data as P      # fa_ned_por brings the Portuguese league colours

FA.CLUB.setdefault("Estoril", (0, 82, 165)); FA.CLUB.setdefault("Alverca", (200, 16, 46))


def build(p, r, m, where):
    mw = max(x["mp"] for x in r); img = FA.render_fa("por.1", [dict(x) for x in r], m, sp.fetch_logo, mw); rest = FA.render_fa_rest("por.1", r, sp.fetch_logo, 11, mw)
    cap = X.result(m) + ["", where, "", "🏆 Liga Portugal table (updated)", "", *[f"{q} {x['team']} – {x['pts']} pts" for q, x in zip("🥇🥈🥉", r[:3])], "", X.lead(r), "📋 Places 11-18 are in the comments.", "", "Who will be champions of Portugal? 👇", "", "#FutbolArena #LigaPortugal #Football"]
    return img, "\n".join(cap), [(rest, "📋 Liga Portugal table: places 11-18")], ["Quem vai ser campeão? 👇"]


P.run({"fa": (os.environ["FB_PAGE_ID"], os.environ["FB_PAGE_TOKEN"])}, build, "--test" in sys.argv)
