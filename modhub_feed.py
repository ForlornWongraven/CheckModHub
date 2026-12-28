"""Erzeugt feed.xml aus der ModHub-Crossplay-Liste (FS25)."""
import html, json, pathlib, re, urllib.request
from email.utils import formatdate

BASE = "https://www.farming-simulator.com/"
LIST = BASE + "mods.php?lang=en&country=de&title=fs2025&filter=crossplay&page={}"
# <h4>Name</h4> ... erster Link mit mod_id danach
ENTRY = re.compile(r"<h4[^>]*>((?:(?!<h4).)*?)</h4>(?:(?!<h[34]).)*?mod_id=(\d+)", re.S)
SKIP = ("FEATURED", "FAVOURITE", "RECOMMEND")

SHOT = re.compile(r"(?:https:)?//cdn\d*\.giants-software\.com/modHub/storage/\d+/screenshot\d+\.(?:jpg|png)")

def screenshots(mod_id):
    """Die ersten drei Screenshots der Mod-Seite."""
    page = fetch(f"{BASE}mod.php?mod_id={mod_id}&title=fs2025")
    urls = ["https:" + u.removeprefix("https:") for u in SHOT.findall(page)]
    return list(dict.fromkeys(urls))[:3]

def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "replace")

found = {}
for page in (0, 1):
    for name, mod_id in ENTRY.findall(fetch(LIST.format(page))):
        name = html.unescape(re.sub(r"<[^>]+>", "", name)).strip()
        if name and not any(s in name.upper() for s in SKIP):
            found.setdefault(mod_id, name)
if not found:
    raise SystemExit("Keine Mods gefunden - Seitenaufbau pruefen")

state_file = pathlib.Path("state.json")
state = json.loads(state_file.read_text()) if state_file.exists() else {"seen": [], "items": []}
now = formatdate()
new = [{"id": i, "name": n, "date": now} for i, n in found.items() if i not in state["seen"]]
items = (new + state["items"])[:200]
for x in items:
    if not x.get("images"):
        try:
            x["images"] = screenshots(x["id"])
        except OSError as e:  # beim naechsten Lauf erneut versuchen
            print(f"Keine Bilder fuer {x['id']}: {e}")
print(f"{sum(bool(x.get('images')) for x in items)} von {len(items)} mit Bildern")
state_file.write_text(json.dumps({"seen": list(found), "items": items}))

def description(x):
    tags = "".join(f'<p><img src="{u}" alt=""></p>' for u in x.get("images", []))
    return html.escape(tags)

xml = "".join(
    f"<item><title>{html.escape(x['name'])}</title>"
    f"<link>{BASE}mod.php?lang=de&amp;country=de&amp;mod_id={x['id']}&amp;title=fs2025</link>"
    f"<guid isPermaLink=\"false\">{x['id']}-{x['date']}</guid>"
    f"<description>{description(x)}</description>"
    f"<pubDate>{x['date']}</pubDate></item>" for x in items)
pathlib.Path("feed.xml").write_text(
    '<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel>'
    f"<title>FS25 ModHub Crossplay</title><link>{BASE}mods.php</link>"
    f"<description>Neue Crossplay-Mods</description>{xml}</channel></rss>", encoding="utf-8")
print(f"{len(found)} Mods gelesen, {len(new)} neu")
