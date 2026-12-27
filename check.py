"""Checks events.json and opportunities.json before they are saved. Prints OK or the problems found."""
import datetime as D, json, sys
bad = []
def date(v, w):
    try: return D.date.fromisoformat(v)
    except Exception: bad.append(f"{w}: bad date {v!r}")
for f in ("events.json", "opportunities.json"):
    d = json.load(open(f, encoding="utf-8"))
    date(d.get("checked"), f + " checked")
    ev = d.get("events", [])
    if not 3 <= len(ev) <= 25: bad.append(f"{f}: {len(ev)} entries; expected 3 to 25")
    seen = set()
    for e in ev:
        w = e.get("title", "?")
        for k in ("region", "end", "dates", "title", "place", "about", "link", "button"):
            if not isinstance(e.get(k), str) or not e[k].strip(): bad.append(f"{w}: missing {k}")
        if e.get("region") not in ("turkiye", "international"): bad.append(f"{w}: bad region")
        if not str(e.get("link")).startswith("https://"): bad.append(f"{w}: link must be https")
        if len(str(e.get("about"))) > 200: bad.append(f"{w}: about is over 200 characters")
        date(e.get("end"), w)
        if "alert" in e:
            date(e["alert"].get("end"), w + " alert")
            if not e["alert"].get("text"): bad.append(f"{w}: empty alert")
        if w in seen: bad.append(f"{w}: listed twice")
        seen.add(w)
print("\n".join(bad) or "OK"); sys.exit(bool(bad))
