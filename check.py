"""Checks pd.json and news.json before they are saved. Prints OK or the problems found."""
import datetime as D, json, sys
from urllib.parse import urlparse
bad = []
CATS = ("conferences", "webinars", "workshops", "courses", "funding")
def date(v, w):
    try: return D.date.fromisoformat(v)
    except Exception: bad.append(f"{w}: bad date {v!r}")
def load(f, low, high, keys):
    d = json.load(open(f, encoding="utf-8"))
    date(d.get("checked"), f + " checked")
    items = d.get("items", [])
    if not low <= len(items) <= high: bad.append(f"{f}: {len(items)} entries; expected {low} to {high}")
    seen = set()
    for e in items:
        w = f"{f}: {e.get('title', '?')}"
        for k in ("region", "title", "about", "link") + keys:
            if not isinstance(e.get(k), str) or not e[k].strip(): bad.append(f"{w}: missing {k}")
        if e.get("region") not in ("turkiye", "international"): bad.append(f"{w}: bad region")
        if not str(e.get("link")).startswith("https://"): bad.append(f"{w}: link must be https")
        if len(str(e.get("about"))) > 200: bad.append(f"{w}: about is over 200 characters")
        if e.get("title") in seen: bad.append(f"{w}: listed twice")
        seen.add(e.get("title"))
    return items
for e in load("pd.json", 5, 45, ("category", "end", "dates", "place", "button")):
    date(e.get("end"), e.get("title"))
    if len(str(e.get("about"))) > 90: bad.append(f"{e.get('title')}: PD text is over 90 characters")
    if e.get("category") not in CATS: bad.append(f"{e.get('title')}: bad category")
    if "alert" in e:
        date(e["alert"].get("end"), "alert")
        if not e["alert"].get("text"): bad.append(f"{e.get('title')}: empty alert")
for e in load("news.json", 3, 9, ("date", "source")):
    d = date(e.get("date"), e.get("title"))
    if len(str(e.get("about"))) > 90: bad.append(f"{e.get('title')}: news text is over 90 characters")
    if d and d > D.date.today() + D.timedelta(days=1): bad.append(f"{e['title']}: date is in the future")
# Only websites in sources.json may be used for new entries
S = json.load(open("sources.json", encoding="utf-8"))
def listed(link):
    host = urlparse(link).netloc.lower()
    return any(host == s["site"] or host.endswith("." + s["site"]) for s in S["sources"])
for f in ("pd.json", "news.json"):
    for e in json.load(open(f, encoding="utf-8"))["items"]:
        link = str(e.get("link"))
        if not listed(link) and link not in S["kept"]: bad.append(f"{f}: {e.get('title')}: website is not in sources.json")
print("\n".join(bad) or "OK"); sys.exit(bool(bad))
