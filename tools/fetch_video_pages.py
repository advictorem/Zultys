#!/usr/bin/env python3
"""Read the existing zultys.com video pages into tools/video-pages.json.

For every video in tools/video-tutorials.json: the page's own copy (paragraphs and lists,
unchanged), its "Download the Video" link where it has one, and its Related Videos list.
Nothing is rewritten. Pages are read from a local cache folder if given (VT_CACHE, files
named <slug>.html), otherwise fetched from https://www.zultys.com/videos/<slug>/.
Usage: python3 tools/fetch_video_pages.py
"""
import json, os, re, urllib.request
from bs4 import BeautifulSoup

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.environ.get("VT_CACHE", "")
SITE = "https://www.zultys.com/videos/"


def html_for(slug):
    f = os.path.join(CACHE, slug + ".html") if CACHE else ""
    if f and os.path.exists(f):
        return open(f, errors="ignore").read()
    req = urllib.request.Request(SITE + slug + "/", headers={"User-Agent": "Mozilla/5.0 Chrome/131"})
    return urllib.request.urlopen(req, timeout=40).read().decode("utf-8", "ignore")


def clean(el):
    """Keep the element's text and inline emphasis and links; drop every attribute but href."""
    for t in el.find_all(True):
        if t.name not in ("a", "strong", "b", "em", "i", "br", "li", "ul", "ol"):
            t.unwrap()
            continue
        href = t.get("href")
        t.attrs = {"href": href} if t.name == "a" and href else {}
    el.attrs = {}
    return re.sub(r"\s+", " ", str(el)).strip()


def main():
    d = json.load(open(os.path.join(ROOT, "tools/video-tutorials.json"), encoding="utf-8"))
    items = d["featured"]["items"] + [v for s in d["sections"] for v in s["items"]] + d["tips"]["items"]
    out = {}
    for v in items:
        b = BeautifulSoup(html_for(v["slug"]), "html.parser")
        for t in b(["script", "style", "svg", "header", "footer", "nav", "noscript"]):
            t.decompose()
        m = b.select_one("main") or b.select_one('[data-elementor-type="single-post"]') or b.body
        frame = m.find("iframe", src=re.compile("player.vimeo.com"))
        h2 = m.find("h2", string=re.compile("Related Videos"))
        related = []
        if h2:
            sec = h2.find_parent("section")
            related = [a["href"].rstrip("/").split("/")[-1] for a in sec.select("h3 a[href]")]
            sec.decompose()
        body, download = [], None
        for el in (frame.find_parent("section") if frame else m).find_all(["p", "ul", "ol"]):
            if el.find_parent(["ul", "ol"]) or (el.name == "p" and el.find_parent("li")):
                continue
            a = el.find("a", href=re.compile(r"\.mp4$"))
            if a:
                download = a["href"]
                continue
            if not el.get_text(strip=True) or "Connecting with agent" in el.get_text() or "introduce yourself" in el.get_text():
                continue
            body.append(clean(el))
        out[v["slug"]] = {"title": m.find("h1").get_text(strip=True), "body": body, "download": download, "related": related}
        print(v["slug"], len(body), "blocks,", "download" if download else "no download", related)
    json.dump(out, open(os.path.join(ROOT, "tools/video-pages.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)


if __name__ == "__main__":
    main()
