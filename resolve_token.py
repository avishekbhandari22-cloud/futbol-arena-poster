"""Turn whatever key is saved as FB_PAGE_TOKEN into the Futbol Arena *page* key for this run.
If the saved key is a personal (user) key, the page key is looked up through /me/accounts.
The key is never printed: it is masked in the log and handed to later steps through GITHUB_ENV."""
import json, os, sys, time, urllib.parse, urllib.request

G = "https://graph.facebook.com/v21.0/"


def get(path, **q):
    with urllib.request.urlopen(G + path + "?" + urllib.parse.urlencode(q), timeout=30) as r:
        return json.load(r)


def why(e):
    """Facebook's reason as numbers only (its message can contain the key, so it is never printed)."""
    try:
        x = json.loads(e.read().decode("utf-8", "replace")).get("error", {})
        c, sc = x.get("code"), x.get("error_subcode")
        hint = {463: "key expired", 460: "password changed", 458: "app removed", 467: "key no longer valid", 459: "account needs a check on facebook.com",
                464: "account not confirmed"}.get(sc) or {190: "not a valid key", 200: "missing permission", 10: "missing permission"}.get(c, "")
        return f"{e} [code {c}, subcode {sc}] {hint}"
    except Exception:
        return str(e)


def export(k):
    print(f"::add-mask::{k}")
    with open(os.environ["GITHUB_ENV"], "a") as f:
        f.write(f"FB_PAGE_TOKEN={k}\n")


def main():
    tok, page = os.environ.get("FB_PAGE_TOKEN", ""), os.environ.get("FB_PAGE_ID", "")
    # shape only, never the key itself: helps spot a bad paste
    odd = any(c.isspace() or ord(c) in (34, 39) for c in tok)
    print(f"saved key: {len(tok)} characters, starts like a Facebook key: {tok.startswith('EAA')}, has spaces or quotes: {odd}")
    if not tok or not page:
        print("no FB_PAGE_TOKEN / FB_PAGE_ID - nothing to resolve"); return
    try:
        info = get("debug_token", input_token=tok, access_token=tok).get("data", {})
        kind = info.get("type", "?"); exp = info.get("expires_at", 0)
        print(f"saved key type: {kind}; expires: {'never' if not exp else time.strftime('%Y-%m-%d', time.gmtime(exp))}")
    except Exception as e:
        kind = "?"; print(f"could not check the saved key: {why(e)}")
    if kind == "PAGE":
        print("saved key is already the page key"); export(tok); return
    try:
        accs = get("me/accounts", fields="id,name,access_token", access_token=tok).get("data", [])
    except Exception as e:
        print(f"could not list Pages with the saved key: {why(e)}", file=sys.stderr); return
    hit = next((a for a in accs if a.get("id") == page), None)
    if not hit:
        print(f"Futbol Arena (page {page}) not found among {len(accs)} Pages for this key", file=sys.stderr); return
    export(hit["access_token"])
    print(f"using the page key for {hit.get('name')}")


if __name__ == "__main__":
    main()
