#!/usr/bin/env python3
"""Content adapter for the Blog & News hub.

Usage: python3 tools/fetch_news_content.py [--images]

Reads published posts from the Zultys WordPress REST API
(https://www.zultys.com/wp-json/wp/v2/posts, public, read-only) and writes
tools/news-data.json in the hub's content model. Nothing is rewritten:
titles, dates, body copy, links and images are WordPress's. The body HTML is
only cleaned of page-builder wrappers (Elementor) so it can be re-styled.

This is a snapshot taken when the script runs, not a live connection. Run it
again to pick up new posts, then rebuild with tools/build_news_pages.py.
With --images it also downloads each featured image into assets/news/img/
as WebP (two widths).

What WordPress provides today: two categories (Blog, News), no tags, and no
public author field. Authors are therefore taken only from an explicit
"By Name, Title" line at the top of a post; topics and press subcategories
come from tools/news-taxonomy.json (a proposed mapping awaiting approval).
"""
import html, io, json, os, re, sys, urllib.request
from bs4 import BeautifulSoup, NavigableString

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
API = "https://www.zultys.com/wp-json/wp/v2/posts?per_page=100&_embed=wp:featuredmedia,wp:term&page={}"
KEEP = {"p", "h2", "h3", "h4", "ul", "ol", "li", "a", "strong", "b", "em", "i", "u", "br", "img", "blockquote",
        "table", "thead", "tbody", "tr", "th", "td", "figure", "figcaption", "sup", "sub", "iframe", "hr"}
ATTRS = {"a": ["href"], "img": ["src", "alt", "width", "height"], "iframe": ["src", "title", "width", "height", "allowfullscreen"],
         "td": ["colspan", "rowspan"], "th": ["colspan", "rowspan", "scope"]}


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "zultys-news-adapter"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read(), r.headers


def text_of(markup):
    return re.sub(r"\s+", " ", BeautifulSoup(markup, "html.parser").get_text(" ")).strip()


def clean_body(markup):
    soup = BeautifulSoup(markup, "html.parser")
    for t in soup(["script", "style", "noscript", "form", "svg"]):
        t.decompose()
    for t in soup.find_all(True):
        if t.name == "h1":
            t.name = "h2"  # the page already has one h1
        elif t.name in ("h5", "h6"):
            t.name = "h4"
    for t in list(soup.find_all(True)):
        if t.name not in KEEP:
            t.unwrap()
            continue
        allowed = ATTRS.get(t.name, [])
        t.attrs = {k: v for k, v in t.attrs.items() if k in allowed}
        if t.name == "img":
            t["loading"] = "lazy"; t["decoding"] = "async"
            if not t.get("alt"):
                t["alt"] = ""
    # Loose text left behind by unwrapped builder widgets becomes paragraphs.
    for node in list(soup.children):
        if isinstance(node, NavigableString) and node.strip():
            p = soup.new_tag("p"); node.replace_with(p); p.string = node.strip()
    for t in soup.find_all(["p", "h2", "h3", "h4", "li"]):
        if not t.get_text(strip=True) and not t.find(["img", "iframe"]):
            t.decompose()
    out = re.sub(r"\n{2,}", "\n", str(soup)).strip()
    return out


def byline(body):
    """('Name', 'Title', body without that line) when the post opens with "By Name, Title"."""
    soup = BeautifulSoup(body, "html.parser")
    first = soup.find("p")
    if first is None:
        return None, None, body
    line = re.sub(r"\s+", " ", first.get_text(" ")).strip()
    line = re.sub(r"\s+,", ",", line)
    m = re.match(r"^By ([A-Z][\w.'’-]+(?: [A-Z][\w.'’-]+){1,3}),\s*(.{3,90})$", line)
    if not m or len(first.find_all(["a", "img"])):
        return None, None, body
    first.decompose()
    return m.group(1), m.group(2).strip(), str(soup).strip()


def external_source(body):
    """Name and link when a post says it was first published elsewhere."""
    soup = BeautifulSoup(body, "html.parser")
    for p in soup.find_all("p")[:3]:
        t = p.get_text(" ")
        m = re.search(r"(?:first|originally) (?:published|appeared) (?:by|in|on) ([^.]+)\.", t)
        if m:
            a = p.find("a")
            return {"name": m.group(1).strip(), "url": a["href"] if a else None}
    return None


def dateline(body):
    t = text_of(body)[:160]
    m = re.match(r"^([A-Z][A-Za-z .]+,\s*[A-Za-z.]+)\s*[—–-]\s*[A-Z][a-z]+\.? \d{1,2}, \d{4}\s*[—–-]", t)
    return m.group(1).strip() if m else None


def main():
    posts, page = [], 1
    while True:
        raw, headers = get(API.format(page))
        posts += json.loads(raw)
        if page >= int(headers.get("X-WP-TotalPages", 1)):
            break
        page += 1
    out = []
    for p in posts:
        cats = [t["slug"] for g in p["_embedded"].get("wp:term", []) for t in g if t["taxonomy"] == "category"]
        kind = "article" if "blog" in cats else "press"
        body = clean_body(p["content"]["rendered"])
        author, author_title, body = byline(body) if kind == "article" else (None, None, body)
        source = external_source(body)
        plain = text_of(body)
        # Excerpt: the opening paragraphs of the post itself (headings, any byline
        # and any "first published by" note skipped), cut at a sentence end.
        paras = [re.sub(r"\s+", " ", t.get_text("")).strip() for t in BeautifulSoup(body, "html.parser").find_all("p")]
        paras = [t for t in paras if len(t) > 40 and not re.search(r"(first|originally) (published|appeared)", t)]
        lead = " ".join(paras) or plain
        if kind == "press":
            lead = re.sub(r"^[A-Z][A-Za-z .]+,\s*[A-Za-z.]+\s*[—–-]\s*[A-Z][a-z]+\.? \d{1,2}, \d{4}\s*[—–-]\s*", "", lead)
        cut = lead[:230]
        end = max(cut.rfind(". "), cut.rfind("? "), cut.rfind("! "))
        excerpt = cut[:end + 1] if end > 90 else cut.rsplit(" ", 1)[0] + "…"
        media = (p["_embedded"].get("wp:featuredmedia") or [None])[0]
        image = None
        if media and media.get("source_url"):
            md = media.get("media_details", {})
            image = {"source": media["source_url"], "alt": media.get("alt_text", ""),
                     "width": md.get("width"), "height": md.get("height")}
        out.append({
            "id": p["id"], "slug": p["slug"], "type": kind, "wp_categories": cats,
            "title": html.unescape(BeautifulSoup(p["title"]["rendered"], "html.parser").get_text()),
            "date": p["date"], "modified": p["modified"],
            "author": author, "author_title": author_title,
            "excerpt": excerpt, "body": body, "words": len(plain.split()),
            "image": image, "canonical": p["link"], "external_source": source,
            "dateline": dateline(body) if kind == "press" else None,
        })
    out.sort(key=lambda x: x["date"], reverse=True)
    if "--images" in sys.argv:
        from PIL import Image
        dest = os.path.join(ROOT, "assets/news/img")
        os.makedirs(dest, exist_ok=True)
        for item in out:
            if not item["image"]:
                continue
            raw, _ = get(item["image"]["source"])
            im = Image.open(io.BytesIO(raw)).convert("RGB")
            files = []
            for w in (640, 1280):
                w = min(w, im.width)
                o = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
                name = f"{item['slug'][:60]}-{w}.webp"
                o.save(os.path.join(dest, name), quality=80, method=6)
                files.append({"file": name, "width": w, "height": o.height})
            item["image"]["files"] = files
            print("image", item["slug"][:50], [f["width"] for f in files])
    else:
        old = {x["slug"]: x for x in json.load(open(os.path.join(HERE, "news-data.json")))["posts"]} if os.path.exists(os.path.join(HERE, "news-data.json")) else {}
        for item in out:
            if item["image"] and item["slug"] in old and old[item["slug"]].get("image"):
                item["image"]["files"] = old[item["slug"]]["image"].get("files", [])
    data = {"_about": "Snapshot of published Zultys posts from the WordPress REST API. Regenerate with tools/fetch_news_content.py; do not edit by hand.",
            "source": "https://www.zultys.com/wp-json/wp/v2/posts", "fetched": __import__("datetime").date.today().isoformat(), "posts": out}
    json.dump(data, open(os.path.join(HERE, "news-data.json"), "w"), indent=1, ensure_ascii=False)
    print(len(out), "posts:", sum(x["type"] == "article" for x in out), "articles,", sum(x["type"] == "press" for x in out), "press")


if __name__ == "__main__":
    main()
