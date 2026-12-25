"""Save the live data behind Futbol Arena's pictures (tables, last match, fixtures, preview form, crests), so the
designs can be tested offline. Only writes files to out/; never posts. Used by fa_manual.py --only dump:all"""
import datetime as dt, hashlib, json
import standings_post as sp, fa_post as FP, fixtures as FX, fa_preview as PV, stadium as ST

LG = ["eng.1", "esp.1", "ita.1", "ger.1", "fra.1", "tur.1", "ksa.1", "uefa.champions", "uefa.europa", "uefa.europa.conf"]


def build(now):
    urls, data = set(), {}
    def u(x):
        if x: urls.add(x)
        return x
    for lg in LG:
        e = data[lg] = {}
        try:
            rows = sp.parse_standings(sp.http_json(sp.ESPN.format(lg=lg)))[0]["rows"]; e["rows"] = rows
            [u(r["logo"]) for r in rows]; u(ST.LEAGUE_LOGO.format(id=ST.STYLE[lg]["emblem"]))
            e["match"], _ = FP.pick_match(lg, rows, now)
        except Exception as x: print(lg, "table", x)
        if lg in FX.TZ:
            for k, f in (("fixtures", lambda: FX.fixtures(lg, now)), ("progress", lambda: FX.progress_round(lg, now - dt.timedelta(days=3)))):
                try:
                    e[k] = f(); [(u(m["hl"]), u(m["al"])) for m in e[k]]
                except Exception as x: print(lg, k, x)
        if lg in PV.TZ:
            try:
                e["round"] = PV.next_round(lg, now); e["form"] = {}
                for m in e["round"]:
                    u(m["h"]["logo"]); u(m["a"]["logo"])
                pos = {r["tid"]: r["pos"] for r in e["rows"]}
                if e["round"]:
                    b = min(e["round"], key=lambda m: pos.get(m["h"]["tid"], 30) + pos.get(m["a"]["tid"], 30)); e["big"] = b["ev"]
                    for sd in (b["h"], b["a"]): e["form"][sd["tid"]] = PV.last5(lg, sd["tid"], b["t"]) or []
            except Exception as x: print(lg, "round", x)
    n = 0
    for x in urls:
        i = sp.fetch_logo(x, 500)
        if i: i.save(f"out/z_fam_{hashlib.md5(x.encode()).hexdigest()}.png"); n += 1
    json.dump(data, open("out/a_fam_dump.json", "w"), default=lambda o: o.isoformat(), ensure_ascii=False)
    print("crests", n, "of", len(urls))
