"""Erzeugt feed.xml aus der ModHub-Crossplay-Liste (FS25)."""
import html, json, pathlib, re, urllib.request
from email.utils import formatdate

BASE = "https://www.farming-simulator.com/"
LIST = BASE + "mods.php?lang=en&country=de&title=fs2025&filter=crossplay&page={}"
# <h4>Name</h4> ... "By: Autor" ... erster Link mit mod_id danach
ENTRY = re.compile(r"<h4[^>]*>((?:(?!<h4).)*?)</h4>((?:(?!<h[34]).)*?)mod_id=(\d+)", re.S)
SKIP = ("FEATURED", "FAVOURITE", "RECOMMEND")

def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "replace")


def clean(text):
    # entfernt auch ein am Ende abgeschnittenes Tag
    return " ".join(html.unescape(re.sub(r"<[^>]*>?", " ", text)).split())


def parse_mods(pages):
    found = {}
    for page in pages:
        for name, details, mod_id in ENTRY.findall(page):
            name = clean(name)
            if name and not any(s in name.upper() for s in SKIP):
                author = re.search(r"By:\s*(.+)", clean(details))
                found.setdefault(mod_id, f"{name} ({author[1]})" if author else name)
    return found


def build_feed(items):
    xml = "".join(
        f"<item><title>{html.escape(x['name'])}</title>"
        f"<link>{BASE}mod.php?lang=de&amp;country=de&amp;mod_id={x['id']}&amp;title=fs2025</link>"
        f"<guid isPermaLink=\"false\">{x['id']}-{x['date']}</guid>"
        f"<pubDate>{x['date']}</pubDate></item>" for x in items)
    return (
        '<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel>'
        f"<title>FS25 ModHub Crossplay</title><link>{BASE}mods.php</link>"
        f"<description>Neue Crossplay-Mods</description>{xml}</channel></rss>"
    )


def update_feed(pages, state_file=pathlib.Path("state.json"),
                feed_file=pathlib.Path("feed.xml"), now=None):
    found = parse_mods(pages)
    if not found:
        raise SystemExit("Keine Mods gefunden - Seitenaufbau pruefen")

    state_file = pathlib.Path(state_file)
    feed_file = pathlib.Path(feed_file)
    state = json.loads(state_file.read_text()) if state_file.exists() else {"seen": [], "items": []}
    date = now or formatdate()
    new = [{"id": i, "name": n, "date": date}
           for i, n in found.items() if i not in state["seen"]]
    items = (new + state["items"])[:200]
    for x in items:  # vorhandene Titel ergaenzen
        x["name"] = found.get(x["id"], x["name"])
    state_file.write_text(json.dumps({"seen": list(found), "items": items}))
    feed_file.write_text(build_feed(items), encoding="utf-8")
    return len(found), len(new)


def main():
    pages = [fetch(LIST.format(page)) for page in (0, 1, 2)]
    found_count, new_count = update_feed(pages)
    print(f"{found_count} Mods gelesen, {new_count} neu")


if __name__ == "__main__":
    main()
