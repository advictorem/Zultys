#!/usr/bin/env python3
"""Build the Blog & News hub and every article / press page.

Usage: python3 tools/build_news_pages.py

Inputs
- tools/news-data.json      posts, as fetched from WordPress (tools/fetch_news_content.py)
- tools/news-taxonomy.json  proposed topics / news categories and featured picks

Outputs
- news-blog/index.html                     the hub (tabs, featured, search, filters, pagination)
- news-blog/articles/<slug>/index.html     authored article template (image-led)
- news-blog/press/<slug>/index.html        press / company news template (text-first)
- assets/news/data/search.json             body text for full-text search, loaded on demand

Nothing about an individual post is written in this file. Header and footer
come from the Z 23W staging shell through the light variant made for /bundles.
"""
import datetime, html, json, os, re, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bs4 import BeautifulSoup
from build_bundles_page import shell_parts

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
A = "/assets/news"
SITE = "https://zultysredesdev.wpenginepowered.com"
QUOTE, DEMO = SITE + "/get-a-quote/", SITE + "/request-demo/"
OG_FALLBACK = "https://www.zultys.com/wp-content/uploads/2023/11/Logo_Tag.png"
PAGE_SIZE = {"article": 9, "press": 10}
TYPE = {"article": {"param": "articles", "label": "Authored Articles", "dir": "articles", "crumb": "Articles"},
        "press": {"param": "press", "label": "Press & Company News", "dir": "press", "crumb": "Press & Company News"}}

I = lambda d, cls="znews-i": f'<svg class="{cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{d}</svg>'
F = lambda d, cls="znews-i": f'<svg class="{cls}" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">{d}</svg>'
ICON = {
    "search": I('<circle cx="11" cy="11" r="6.5"/><path d="M16 16l4.500 4.500"/>'),
    "arrow": I('<path d="M4.500 12h14.500M13.200 6.200l5.800 5.800-5.800 5.800"/>', "znews-i znews-i--arrow"),
    "back": I('<path d="M19.500 12H5M10.800 6.200L5 12l5.800 5.800"/>'),
    "chev": I('<path d="M6 9l6 6 6-6"/>', "znews-i znews-i--chev"),
    "linkedin": F('<path d="M6.300 8.900H3.200V20h3.100zM4.750 3.600a1.850 1.850 0 1 0 0 3.700 1.850 1.850 0 0 0 0-3.700zM20.800 13.600c0-3.300-1.760-4.940-4.200-4.940a3.620 3.620 0 0 0-3.260 1.800V8.900h-3.100V20h3.100v-5.800c0-1.560.700-2.600 2.100-2.600 1.340 0 2.200.940 2.200 2.600V20h3.160z"/>'),
    "facebook": F('<path d="M13.600 21v-7.700h2.600l.400-3.100h-3V8.300c0-.900.250-1.500 1.540-1.500h1.600V4.100a21 21 0 0 0-2.360-.120c-2.340 0-3.940 1.420-3.940 4.040v2.200H7.800v3.100h2.640V21z"/>'),
    "x": F('<path d="M17.300 3.500h3l-6.600 7.500L21.400 20.500h-6l-4.200-5.500-4.800 5.500h-3l7-8L3 3.500h6.200l3.800 5.050zm-1.050 15.200h1.660L8.200 5.200H6.400z"/>'),
    "email": I('<rect x="3" y="5.500" width="18" height="13" rx="2.200"/><path d="M3.800 7.200l8.200 6.200 8.200-6.200"/>'),
    "link": I('<path d="M10.200 13.800a4 4 0 0 0 5.660 0l3-3a4 4 0 0 0-5.660-5.660l-1.100 1.100"/><path d="M13.800 10.200a4 4 0 0 0-5.660 0l-3 3a4 4 0 0 0 5.660 5.660l1.100-1.100"/>'),
    "check": I('<path d="M5 12.500l4.500 4.500L19 7.500"/>'),
    "print": I('<path d="M7 9V3.800h10V9"/><rect x="3.200" y="9" width="17.600" height="8" rx="1.800"/><path d="M7 14.200h10v6H7z"/>'),
}


def esc(t):
    return html.escape(t or "", quote=True)


def slugify(t):
    return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")


def fdate(iso):
    d = datetime.datetime.fromisoformat(iso)
    return f"{d.strftime('%B')} {d.day}, {d.year}"


def url(p):
    return f"/news-blog/{TYPE[p['type']]['dir']}/{p['slug']}/"


def picture(p, sizes, cls="", lazy=True, alt=None):
    f = p["image"]["files"]
    srcset = ", ".join(f"{A}/img/{x['file']} {x['width']}w" for x in f)
    a = p["image"]["alt"] if alt is None else alt
    return (f'<img class="{cls}" src="{A}/img/{f[-1]["file"]}" srcset="{srcset}" sizes="{sizes}" width="{f[-1]["width"]}" height="{f[-1]["height"]}" '
            f'alt="{esc(a)}" {"loading=\"lazy\" " if lazy else "fetchpriority=\"high\" "}decoding="async">')


# ---------------------------------------------------------------- shared page chrome
def page(title, description, canonical, body, og_image=None, og_type="website", jsonld=None, head_extra="", page_class=""):
    header, footer = shell_parts()
    ld = f'\n<script type="application/ld+json">{json.dumps(jsonld, ensure_ascii=False)}</script>' if jsonld else ""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">
<meta name="robots" content="noindex, nofollow">
<link rel="canonical" href="{esc(canonical)}">
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="Zultys">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:url" content="{esc(canonical)}">
<meta property="og:image" content="{esc(og_image or OG_FALLBACK)}">
<meta name="twitter:card" content="{'summary_large_image' if og_image else 'summary'}">{ld}
<link rel="icon" href="/assets/z23w/icons/favicon.svg" type="image/svg+xml">
<script>document.documentElement.classList.add('znews-js')</script>{head_extra}
<link rel="preconnect" href="https://use.typekit.net" crossorigin>
<!-- Proxima Nova: the same Adobe Fonts kit the Zultys site loads -->
<link rel="stylesheet" href="https://use.typekit.net/gid7nhu.css">
<!-- Shared design system (tokens, type, buttons) and the staging header/footer -->
<link rel="stylesheet" href="/assets/z23w/css/z23w.css">
<link rel="stylesheet" href="/assets/z23w/css/staging-shell.css">
<!-- Blog & News only -->
<link rel="stylesheet" href="{A}/css/news.css">
</head>
<body>
<div class="z23w znews {page_class}" id="znews-page">
<a class="z23w-skip-link" href="#znews-content">Skip to main content</a>

<!-- STAGING SHELL: header, light variant (replace with the global Zultys header) -->
{header}
<!-- /STAGING SHELL -->

<main id="znews-content">
{body}
</main>

<!-- STAGING SHELL: footer (replace with the global Zultys footer) -->
{footer}
<!-- /STAGING SHELL -->
</div>
<script src="{A}/js/news.js" defer></script>
</body>
</html>
"""


# ---------------------------------------------------------------- cards and rows
def data_attrs(p):
    hay = " ".join([p["title"], p["excerpt"], p["topic"], p.get("author") or ""]).lower()
    return (f'data-znews-item data-slug="{p["slug"]}" data-topic="{slugify(p["topic"])}" data-year="{p["date"][:4]}" '
            f'data-date="{p["date"]}" data-search="{esc(hay)}"')


def article_card(p):
    by = f'<span>{esc(p["author"])}</span>' if p["author"] else ""
    return f"""				<article class="znews-card" {data_attrs(p)}>
					<a class="znews-card__media" href="{url(p)}" tabindex="-1" aria-hidden="true">{picture(p, "(max-width: 700px) 100vw, (max-width: 1000px) 50vw, 350px", alt="")}</a>
					<p class="znews-label">{esc(p["topic"])}</p>
					<h3 class="znews-card__title"><a href="{url(p)}">{esc(p["title"])}</a></h3>
					<p class="znews-card__excerpt">{esc(p["excerpt"])}</p>
					<p class="znews-meta">{by}<time datetime="{p["date"][:10]}">{fdate(p["date"])}</time></p>
				</article>"""


def press_row(p, tag="h3", attrs=True):
    return f"""				<article class="znews-row" {data_attrs(p) if attrs else ""}>
					<time class="znews-row__date" datetime="{p["date"][:10]}">{fdate(p["date"])}</time>
					<div class="znews-row__body">
						<p class="znews-label">{esc(p["topic"])}</p>
						<{tag} class="znews-row__title"><a href="{url(p)}">{esc(p["title"])}</a></{tag}>
						<p class="znews-row__excerpt">{esc(p["excerpt"])}</p>
						<a class="znews-more" href="{url(p)}" aria-label="Read more: {esc(p["title"])}">Read More{ICON["arrow"]}</a>
					</div>
				</article>"""


def toolbar(kind, posts, topics):
    years = sorted({p["date"][:4] for p in posts}, reverse=True)
    all_label = "All Topics" if kind == "article" else "All News"
    chips = f'<button class="znews-chip" type="button" data-znews-topic="" aria-pressed="true">{all_label}</button>' + "".join(
        f'<button class="znews-chip" type="button" data-znews-topic="{slugify(t)}" aria-pressed="false">{esc(t)}</button>' for t in topics)
    yopts = '<option value="">All Years</option>' + "".join(f'<option value="{y}">{y}</option>' for y in years)
    k = TYPE[kind]["param"]
    return f"""			<div class="znews-toolbar" data-znews-toolbar>
				<div class="znews-toolbar__row">
					<div class="znews-search">
						<label class="z23w-visually-hidden" for="znews-q-{k}">Search articles and news</label>
						{ICON["search"]}
						<input type="search" id="znews-q-{k}" placeholder="Search articles and news..." autocomplete="off" data-znews-q>
					</div>
					<div class="znews-select">
						<label for="znews-year-{k}">Year</label>
						<select id="znews-year-{k}" data-znews-year>{yopts}</select>
					</div>
					<div class="znews-select">
						<label for="znews-sort-{k}">Sort By</label>
						<select id="znews-sort-{k}" data-znews-sort><option value="new">Newest First</option><option value="old">Oldest First</option></select>
					</div>
				</div>
				<div class="znews-chips" role="group" aria-label="{'Topics' if kind == 'article' else 'News categories'}">{chips}</div>
				<div class="znews-toolbar__status">
					<p class="znews-count" role="status" aria-live="polite" data-znews-count></p>
					<button class="znews-clear" type="button" data-znews-clear hidden>Clear Filters</button>
				</div>
			</div>"""


# ---------------------------------------------------------------- index
def build_index(posts, tax):
    arts = [p for p in posts if p["type"] == "article"]
    press = [p for p in posts if p["type"] == "press"]
    by_slug = {p["slug"]: p for p in posts}
    featured = [by_slug[s] for s in tax["featured"] if s in by_slug] or [p for p in arts if p["image"]][:3]
    lead, minor = featured[0], featured[1:3]
    lead_by = f'<span>{esc(lead["author"])}</span>' if lead["author"] else ""
    minors = "\n".join(f"""					<article class="znews-feature znews-feature--minor">
						<a class="znews-feature__media" href="{url(p)}" tabindex="-1" aria-hidden="true">{picture(p, "(max-width: 900px) 100vw, 220px", alt="")}</a>
						<div>
							<p class="znews-label">{esc(p["topic"])}</p>
							<h3 class="znews-feature__title"><a href="{url(p)}">{esc(p["title"])}</a></h3>
							<p class="znews-meta"><time datetime="{p["date"][:10]}">{fdate(p["date"])}</time></p>
						</div>
					</article>""" for p in minor)
    a_topics = [t for t in tax["article_topics"] if any(p["topic"] == t for p in arts)]
    p_topics = [t for t in tax["press_categories"] if any(p["topic"] == t for p in press)]
    top = press[0]
    body = f"""
<section class="znews-intro">
	<div class="z23w-container">
		<h1 class="z23w-type-section">Blog &amp; News</h1>
		<p class="znews-intro__lead">Explore expert perspectives, practical insights, product innovations, and the latest news from Zultys.</p>
		<div class="znews-tabs" role="tablist" aria-label="Content type" data-znews-tabs>
			<button class="znews-tab" type="button" role="tab" id="znews-tab-articles" aria-controls="znews-panel-articles" aria-selected="true" data-znews-tab="articles">Authored Articles</button>
			<button class="znews-tab" type="button" role="tab" id="znews-tab-press" aria-controls="znews-panel-press" aria-selected="false" tabindex="-1" data-znews-tab="press">Press &amp; Company News</button>
		</div>
	</div>
</section>

<!-- =====================================================================
     AUTHORED ARTICLES (image-led)
     ===================================================================== -->
<div class="znews-panel" id="znews-panel-articles" role="tabpanel" aria-labelledby="znews-tab-articles" data-znews-panel="articles" data-page-size="{PAGE_SIZE['article']}">
	<section class="znews-featured" aria-labelledby="znews-featured-title" data-znews-featured>
		<div class="z23w-container">
			<h2 class="znews-h2" id="znews-featured-title">Featured Articles</h2>
			<div class="znews-featured__grid">
				<article class="znews-feature znews-feature--lead">
					<a class="znews-feature__media" href="{url(lead)}" tabindex="-1" aria-hidden="true">{picture(lead, "(max-width: 900px) 100vw, 640px", lazy=False, alt="")}</a>
					<p class="znews-label">{esc(lead["topic"])}</p>
					<h3 class="znews-feature__title"><a href="{url(lead)}">{esc(lead["title"])}</a></h3>
					<p class="znews-feature__excerpt">{esc(lead["excerpt"])}</p>
					<p class="znews-meta">{lead_by}<time datetime="{lead["date"][:10]}">{fdate(lead["date"])}</time></p>
					<a class="znews-more" href="{url(lead)}" aria-label="Read article: {esc(lead["title"])}">Read Article{ICON["arrow"]}</a>
				</article>
				<div class="znews-featured__side">
{minors}
				</div>
			</div>
		</div>
	</section>

	<section class="znews-results" aria-labelledby="znews-latest-title">
		<div class="z23w-container">
			<h2 class="znews-h2" id="znews-latest-title">Latest Articles</h2>
{toolbar("article", arts, a_topics)}
			<div class="znews-grid" data-znews-list>
{chr(10).join(article_card(p) for p in arts)}
			</div>
			<p class="znews-empty" data-znews-empty hidden>No articles match your search. Try a different term or <button type="button" data-znews-clear>clear the filters</button>.</p>
			<nav class="znews-pages" aria-label="Article pages" data-znews-pages hidden></nav>
		</div>
	</section>

	<section class="znews-preview" aria-labelledby="znews-preview-title">
		<div class="z23w-container">
			<div class="znews-preview__head">
				<h2 class="znews-h2" id="znews-preview-title">Latest Press &amp; Company News</h2>
				<a class="znews-more" href="/news-blog/?type=press" data-znews-goto="press">Explore all press &amp; company news{ICON["arrow"]}</a>
			</div>
			<div class="znews-list">
{chr(10).join(press_row(p, attrs=False) for p in press[:3])}
			</div>
		</div>
	</section>
</div>

<!-- =====================================================================
     PRESS & COMPANY NEWS (text-first)
     ===================================================================== -->
<div class="znews-panel" id="znews-panel-press" role="tabpanel" aria-labelledby="znews-tab-press" data-znews-panel="press" data-page-size="{PAGE_SIZE['press']}" hidden>
	<section class="znews-topstory" aria-label="Latest announcement" data-znews-featured>
		<div class="z23w-container">
			<article class="znews-topstory__card">
				<p class="znews-label">{esc(top["topic"])} <span aria-hidden="true">·</span> <time datetime="{top["date"][:10]}">{fdate(top["date"])}</time></p>
				<h2 class="znews-topstory__title"><a href="{url(top)}">{esc(top["title"])}</a></h2>
				<p class="znews-topstory__excerpt">{esc(top["excerpt"])}</p>
				<a class="znews-more" href="{url(top)}" aria-label="Read more: {esc(top["title"])}">Read More{ICON["arrow"]}</a>
			</article>
		</div>
	</section>

	<section class="znews-results" aria-labelledby="znews-press-title">
		<div class="z23w-container">
			<h2 class="znews-h2" id="znews-press-title">Press &amp; Company News</h2>
{toolbar("press", press, p_topics)}
			<div class="znews-list" data-znews-list>
{chr(10).join(press_row(p) for p in press)}
			</div>
			<p class="znews-empty" data-znews-empty hidden>No news matches your search. Try a different term or <button type="button" data-znews-clear>clear the filters</button>.</p>
			<nav class="znews-pages" aria-label="News pages" data-znews-pages hidden></nav>
		</div>
	</section>
</div>
"""
    out = page("Blog & News | Zultys",
               "Explore expert perspectives, practical insights, product innovations, and the latest news from Zultys.",
               "https://www.zultys.com/news-blog/", body, page_class="znews--index")
    write("news-blog/index.html", out)


# ---------------------------------------------------------------- detail pages
def share(p):
    u, t = p["canonical"], p["title"]
    q = lambda s: __import__("urllib.parse").parse.quote(s, safe="")
    items = [
        ("linkedin", "Share on LinkedIn", f"https://www.linkedin.com/sharing/share-offsite/?url={q(u)}", "popup"),
        ("facebook", "Share on Facebook", f"https://www.facebook.com/sharer/sharer.php?u={q(u)}", "popup"),
        ("x", "Share on X", f"https://twitter.com/intent/tweet?text={q(t)}&url={q(u)}", "popup"),
        ("email", "Share by email", f"mailto:?subject={q(t)}&body={q(u)}", ""),
    ]
    links = "".join(
        f'<li><a class="znews-share__btn" href="{esc(h)}" {"target=\"_blank\" rel=\"noopener noreferrer\" data-znews-popup " if pop else ""}aria-label="{label}" title="{label}">{ICON[k]}</a></li>'
        for k, label, h, pop in items)
    return f"""<div class="znews-share" data-znews-share data-url="{esc(u)}">
				<p class="znews-share__label" id="znews-share-label">Share</p>
				<ul aria-labelledby="znews-share-label">{links}
					<li><button class="znews-share__btn" type="button" data-znews-copy aria-label="Copy link" title="Copy link">{ICON["link"]}{ICON["check"].replace('znews-i', 'znews-i znews-i--done')}</button></li>
					<li><button class="znews-share__btn" type="button" data-znews-print aria-label="Print" title="Print">{ICON["print"]}</button></li>
				</ul>
				<p class="znews-share__status" role="status" aria-live="polite" data-znews-copy-status></p>
			</div>"""


def crumbs(p):
    t = TYPE[p["type"]]
    return f"""<nav class="znews-crumbs" aria-label="Breadcrumb">
				<ol>
					<li><a href="{SITE}/">Home</a></li>
					<li><a href="/news-blog/">Blog &amp; News</a></li>
					<li><a href="/news-blog/?type={t["param"]}">{esc(t["crumb"])}</a></li>
					<li aria-current="page">{esc(p["title"])}</li>
				</ol>
			</nav>"""


def with_toc(body):
    """Add ids to h2s; return (body, [(id, text)])."""
    soup = BeautifulSoup(body, "html.parser")
    toc, seen = [], set()
    for h in soup.find_all("h2"):
        text = re.sub(r"\s+", " ", h.get_text(" ")).strip()
        hid = slugify(text)[:60] or "section"
        while hid in seen:
            hid += "-2"
        seen.add(hid); h["id"] = hid; toc.append((hid, text))
    return str(soup), toc


def related(p, posts):
    same = [x for x in posts if x["type"] == p["type"] and x["slug"] != p["slug"]]
    by_topic = [x for x in same if x["topic"] == p["topic"]]
    rest = [x for x in same if x["topic"] != p["topic"]]
    return (by_topic + rest)[:3]


def jsonld(p):
    d = {"@context": "https://schema.org", "@type": "BlogPosting" if p["type"] == "article" else "NewsArticle",
         "headline": p["title"][:110], "datePublished": p["date"], "dateModified": p["modified"],
         "mainEntityOfPage": p["canonical"], "url": p["canonical"], "description": p["excerpt"],
         "publisher": {"@type": "Organization", "name": "Zultys", "logo": {"@type": "ImageObject", "url": OG_FALLBACK}}}
    d["author"] = {"@type": "Person", "name": p["author"]} if p["author"] else {"@type": "Organization", "name": "Zultys"}
    if p["image"]:
        d["image"] = p["image"]["source"]
    return d


def build_detail(p, posts):
    is_article = p["type"] == "article"
    body = p["body"].replace(' loading="lazy"', "")
    source = p["external_source"]
    if source:  # shown in the metadata instead of as the first paragraph
        soup = BeautifulSoup(body, "html.parser")
        first = soup.find("p")
        if first and re.search(r"(first|originally) (published|appeared)", first.get_text()):
            first.decompose(); body = str(soup).strip()
    toc = []
    if is_article:
        body, toc = with_toc(body)
        if len(toc) < 3 or p["words"] < 600:
            toc = []
    meta = []
    if p["author"]:
        meta.append(f'<span class="znews-byline"><strong>{esc(p["author"])}</strong>{", " + esc(p["author_title"]) if p["author_title"] else ""}</span>')
    if source:
        name = f'<a href="{esc(source["url"])}" rel="noopener">{esc(source["name"])}</a>' if source["url"] else esc(source["name"])
        meta.append(f'<span class="znews-byline">First published by {name}</span>')
    meta.append(f'<span>Published <time datetime="{p["date"][:10]}">{fdate(p["date"])}</time></span>')
    if p["modified"][:10] > p["date"][:10]:
        meta.append(f'<span>Updated <time datetime="{p["modified"][:10]}">{fdate(p["modified"])}</time></span>')
    if not is_article and p["dateline"]:
        meta.append(f'<span>{esc(p["dateline"])}</span>')
    if is_article:
        meta.append(f'<span>{max(1, round(p["words"] / 200))} min read</span>')
    else:
        meta.append("<span>Zultys, Inc.</span>")
    image = ""
    if p["image"]:
        image = f'\n\t\t<figure class="znews-hero-image">{picture(p, "(max-width: 1100px) 100vw, 1088px" if is_article else "(max-width: 860px) 100vw, 800px", lazy=False)}</figure>'
    toc_html = ""
    if toc:
        links = "".join(f'<li><a href="#{i}">{esc(t)}</a></li>' for i, t in toc)
        toc_html = f"""
			<aside class="znews-toc" aria-labelledby="znews-toc-title">
				<details open data-znews-toc>
					<summary id="znews-toc-title">On This Page{ICON["chev"]}</summary>
					<ol>{links}</ol>
				</details>
			</aside>"""
    rel = related(p, posts)
    if is_article:
        rel_html = f"""
<section class="znews-related" aria-labelledby="znews-related-title">
	<div class="z23w-container">
		<h2 class="znews-h2" id="znews-related-title">Related Articles</h2>
		<div class="znews-grid">
{chr(10).join(article_card(x).replace(" data-znews-item", "") for x in rel)}
		</div>
	</div>
</section>"""
    else:
        rel_html = f"""
<section class="znews-related" aria-labelledby="znews-related-title">
	<div class="z23w-container znews-container--narrow">
		<h2 class="znews-h2" id="znews-related-title">More Company News</h2>
		<div class="znews-list">
{chr(10).join(press_row(x, attrs=False) for x in rel)}
		</div>
	</div>
</section>"""
    back = "" if is_article else f'\n\t\t\t<p class="znews-back"><a href="/news-blog/?type=press">{ICON["back"]}Back to Press &amp; Company News</a></p>'
    main = f"""
<article class="znews-article znews-article--{p["type"]}{' has-toc' if toc else ''}">
	<header class="z23w-container znews-article__head">
			{crumbs(p)}
			<p class="znews-label">{esc(p["topic"])}</p>
			<h1 class="znews-article__title">{esc(p["title"])}</h1>
			<p class="znews-article__meta">{"".join(meta)}</p>
			{share(p)}
	</header>{image}
	<div class="z23w-container znews-article__layout">{toc_html}
		<div class="znews-prose">
{body}
			<p class="znews-print-source">Source: {esc(p["canonical"])}</p>{back}
		</div>
	</div>
</article>
{rel_html}
"""
    og = p["image"]["source"] if p["image"] else None
    write(url(p).strip("/") + "/index.html",
          page(f'{p["title"]} | Zultys', p["excerpt"], p["canonical"], main, og_image=og, og_type="article",
               jsonld=jsonld(p), page_class=f'znews--detail znews--{p["type"]}'))


def write(rel, text):
    path = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w", encoding="utf-8").write(text)


def main():
    posts = json.load(open(os.path.join(HERE, "news-data.json"), encoding="utf-8"))["posts"]
    tax = json.load(open(os.path.join(HERE, "news-taxonomy.json"), encoding="utf-8"))
    for p in posts:
        if p["slug"] not in tax["topics"]:
            raise SystemExit(f'No topic for "{p["slug"]}" in tools/news-taxonomy.json')
        p["topic"] = tax["topics"][p["slug"]]
    for d in ("news-blog/articles", "news-blog/press"):
        shutil.rmtree(os.path.join(ROOT, d), ignore_errors=True)
    build_index(posts, tax)
    for p in posts:
        build_detail(p, posts)
    # (search index)
    search = {p["slug"]: re.sub(r"\s+", " ", BeautifulSoup(p["body"], "html.parser").get_text(" ")).lower() for p in posts}
    write("assets/news/data/search.json", json.dumps(search, ensure_ascii=False))
    print(len(posts), "detail pages + index;", "search.json", len(json.dumps(search)) // 1024, "KB")


if __name__ == "__main__":
    main()
