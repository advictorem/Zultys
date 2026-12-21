#!/usr/bin/env python3
"""Snapshot the Zultys software releases from WordPress into tools/releases-data.json.

Sources (read only, nothing is written back to WordPress):
  - /wp-json/wp/v2/release            the 'release' post type behind zultys.com/release
  - /wp-json/wp/v2/product            its 'product' taxonomy (ZAC, Mobile ZAC, MX Release ...)
  - /wp-json/wp/v2/media              featured images
  - zultys.com/release/ (HTML)        the 'Other Release Notes' list and the archived ZAC link,
                                      which are page content, not release posts
  - /wp-json/wp/v2/posts?slug=...     body text of those older posts, for search

Usage: python3 tools/fetch_releases.py
Then:  python3 tools/build_release_page.py

Titles, dates, excerpts and body text are copied as published. Images are downloaded
to /tmp/relsrc and converted by build_release_page.py.
"""
import datetime, html, json, os, re, subprocess, sys
from bs4 import BeautifulSoup
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fetch_news_content import clean_body

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "tools", "releases-data.json")
SRC = "/tmp/relsrc"
WP = "https://www.zultys.com"
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131 Safari/537.36"


def get(url, binary=False):
    r = subprocess.run(["curl", "-sfL", "-A", UA, url], capture_output=True)
    if r.returncode:
        raise SystemExit(f"fetch failed: {url}")
    return r.stdout if binary else r.stdout.decode("utf-8", "replace")


def text(h):
    s = BeautifulSoup(h or "", "html.parser").get_text(" ")
    return re.sub(r"\s+", " ", html.unescape(s)).strip()


VERSION_RE = re.compile(r"(Mobile ZAC|Enterprise Release|System Release|MX Release|MX System Release|Release|ZAC)\s+(\d+(?:\.\d+)*)", re.I)


def versions(title):
    out = []
    for m in VERSION_RE.finditer(title):
        v = f"{m.group(1)} {m.group(2)}"
        if v not in out:
            out.append(v)
    return out


def release_body(markup, title):
    """Release text for the detail page: same cleaning as Blog & News (builder wrappers
    removed, text and images kept as published). A leading heading that repeats the page
    title is dropped because the page prints the title itself."""
    soup = BeautifulSoup(clean_body(markup), "html.parser")
    first = soup.find(True)
    norm = lambda t: re.sub(r"\W+", "", t).lower()
    if first is not None and first.name in ("h2", "h3") and norm(first.get_text()) == norm(title):
        first.decompose()
    for li in soup.find_all("li"):  # list wrappers left by the editor: <li><ul>…</ul></li>
        kids = [c for c in li.children if getattr(c, "name", None) or str(c).strip()]
        if len(kids) == 1 and getattr(kids[0], "name", None) in ("ul", "ol") and li.parent.name in ("ul", "ol") and len(li.parent.find_all("li", recursive=False)) == 1:
            li.parent.replace_with(kids[0])
    return str(soup).strip()


def main():
    os.makedirs(SRC, exist_ok=True)
    products = {t["id"]: t["name"] for t in json.loads(get(f"{WP}/wp-json/wp/v2/product?per_page=100"))}
    posts = json.loads(get(f"{WP}/wp-json/wp/v2/release?per_page=100"))
    page = get(f"{WP}/release/")
    soup = BeautifulSoup(page, "html.parser")

    # Featured image per release: the media endpoint, or the image shown on /release when the
    # media item is not public (one release).
    ids = ",".join(str(p["featured_media"]) for p in posts if p["featured_media"])
    media = {m["id"]: m for m in json.loads(get(f"{WP}/wp-json/wp/v2/media?include={ids}&per_page=100"))}
    page_imgs = [i.get("src") for i in soup.select("img") if "/wp-content/uploads/" in (i.get("src") or "")]

    releases = []
    for p in posts:
        title = html.unescape(p["title"]["rendered"])
        m = media.get(p["featured_media"])
        img = None
        if m:
            src, alt = m["source_url"], m.get("alt_text") or ""
        else:
            og = (p.get("yoast_head_json") or {}).get("og_image") or []
            stem = og[0]["url"].rsplit("/", 1)[-1].rsplit(".", 1)[0] if og else None
            src = next((u for u in page_imgs if stem and stem in u), None)
            alt = ""
        if src:
            fn = f"{p['featured_media']}-{src.rsplit('/', 1)[-1]}"
            path = os.path.join(SRC, fn)
            if not os.path.exists(path):
                open(path, "wb").write(get(src, binary=True))
            img = {"source_url": src, "file": fn, "alt": alt}
        releases.append({
            "id": f"r{p['id']}",
            "wp_id": p["id"],
            "source": "wp-release",
            "title": title,
            "slug": p["slug"],
            "url": p["link"],
            "date": p["date"][:10],
            "modified": p["modified"][:10],
            "products": [products.get(i, str(i)) for i in p["product"]],
            "versions": versions(title),
            "excerpt": text(p["excerpt"]["rendered"]),
            "body": text(p["content"]["rendered"]),
            "body_html": release_body(p["content"]["rendered"], title),
            "image": img,
        })

    # 'Other Release Notes': title, date as printed ('15-Oct-21') and link, in page order.
    start = page.find("Other Release Notes")
    end = page.find("View and download archived")
    block = BeautifulSoup(page[start:end], "html.parser")
    lines = [l.strip() for l in block.get_text("\n").split("\n") if l.strip()]
    links = [a["href"] for a in block.select("a[href]") if a.get_text(strip=True) == "Release Notes"]
    entries, i = [], 1
    while i + 1 < len(lines) and len(entries) < len(links):
        t, d = lines[i], lines[i + 1]
        if re.fullmatch(r"\d{1,2}-[A-Z][a-z]{2}-\d{2}", d):
            entries.append((t, d)); i += 3
        else:
            i += 1
    legacy = []
    for (t, d), url in zip(entries, links):
        slug = url.rstrip("/").rsplit("/", 1)[-1]
        post = json.loads(get(f"{WP}/wp-json/wp/v2/posts?slug={slug}&_fields=id,date,excerpt,content"))
        post = post[0] if post else {}
        printed = datetime.datetime.strptime(d, "%d-%b-%y").date().isoformat()
        legacy.append({
            "id": f"p{post.get('id', slug)}",
            "wp_id": post.get("id"),
            "source": "other-release-notes",
            "title": html.unescape(t),
            "slug": slug,
            "url": url,
            "date": printed,
            "date_as_printed": d,
            "products": [],
            "versions": versions(html.unescape(t)),
            "excerpt": text(post.get("excerpt", {}).get("rendered", "")),
            "body": text(post.get("content", {}).get("rendered", "")),
            "image": None,
        })

    zp = json.loads(get(f"{WP}/wp-json/wp/v2/pages?slug=archived-versions-of-zac"))[0]
    zbody = BeautifulSoup(release_body(zp["content"]["rendered"], html.unescape(zp["title"]["rendered"])), "html.parser")
    lead = zbody.find("h4")
    if lead is not None:  # the intro sentence is marked up as a heading on the source page
        lead.name = "p"
    zac_page = {"title": html.unescape(zp["title"]["rendered"]), "url": zp["link"], "date": zp["date"][:10],
                "modified": zp["modified"][:10], "body_html": str(zbody).strip()}
    zac = next((a["href"] for a in soup.select("a[href]") if a.get_text(strip=True) == "ZAC Versions"), None)
    data = {
        "_about": "Snapshot of zultys.com/release written by tools/fetch_releases.py. Do not edit by hand: re-run the fetch. "
                  "'products' are the WordPress product terms, kept as source metadata; filter categories come from tools/release-taxonomy.json.",
        "source": f"{WP}/wp-json/wp/v2/release and {WP}/release/",
        "fetched": datetime.date.today().isoformat(),
        "archived_zac_url": zac,
        "archived_zac_page": zac_page,
        "rss_url": f"{WP}/release/feed/",
        "releases": releases,
        "other_release_notes": legacy,
    }
    json.dump(data, open(OUT, "w"), indent=1, ensure_ascii=False)
    print(f"{len(releases)} releases, {len(legacy)} other release notes, ZAC versions: {zac}")


if __name__ == "__main__":
    main()
