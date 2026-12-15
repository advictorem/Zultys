#!/usr/bin/env python3
"""Build the Zultys Content Hub (/content-hub/index.html).

Content sources:
  tools/news-data.json      articles and press releases (WordPress snapshot, shared with /news-blog)
  tools/news-taxonomy.json  proposed topics for those posts (awaiting approval)
  tools/content-hub.json    editorial settings: featured picks, whitepapers, case studies,
                            software-release link, Brand Center downloads

Articles and press releases link to the redesigned templates under /news-blog/, whose
canonical tags point at the existing zultys.com URLs. Case studies and whitepapers link
straight to their pages and PDFs on zultys.com. Nothing here creates a new article page.

Run: python3 tools/build_content_hub.py
"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_news_pages as bn
from build_bundles_page import shell_parts

HERE = bn.HERE
ROOT = bn.ROOT
A = "/assets/content-hub"
esc, slugify, fdate, url = bn.esc, bn.slugify, bn.fdate, bn.url
ICON = dict(bn.ICON)
I, F = bn.I, bn.F
ICON.update({
    "prev": I('<path d="M15 5.500L8.500 12 15 18.500"/>', "znews-i"),
    "next": I('<path d="M9 5.500L15.500 12 9 18.500"/>', "znews-i"),
    "download": I('<path d="M12 3.800v11.400M7 10.600l5 5 5-5M4.500 19.800h15"/>', "znews-i"),
    "doc": I('<path d="M13.800 3.200H7a2 2 0 0 0-2 2v13.600a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8.400z"/><path d="M13.600 3.400v5.200H19M8.800 13h6.400M8.800 16.400h4.400"/>', "znews-i"),
    "news": I('<rect x="3.400" y="4.600" width="17.200" height="14.800" rx="2"/><path d="M7 8.600h5.600v4.400H7zM15.200 8.600H17M15.200 11.600H17M7 16h10"/>', "znews-i"),
    "palette": I('<path d="M12 3.400a8.600 8.600 0 0 0 0 17.200c1.100 0 1.700-.700 1.700-1.500 0-1.100-.900-1.400-.900-2.400 0-.900.700-1.500 1.700-1.500h1.900a4 4 0 0 0 4-4C20.400 6.600 16.600 3.400 12 3.400z"/><circle cx="7.800" cy="11" r="1.150"/><circle cx="10.200" cy="7.300" r="1.150"/><circle cx="14.600" cy="7.600" r="1.150"/>', "znews-i"),
    "loop": I('<path d="M8 8.200c-2.300 0-4.200 1.700-4.200 3.800S5.700 15.800 8 15.800c3.300 0 4.700-7.600 8-7.600 2.300 0 4.200 1.700 4.200 3.800s-1.900 3.800-4.200 3.800c-3.300 0-4.700-7.600-8-7.600z"/>', "znews-i"),
    "image": I('<rect x="3.400" y="4.600" width="17.200" height="14.800" rx="2.400"/><circle cx="9" cy="9.800" r="1.700"/><path d="M4 17.400l5-4.600 3.400 3 3.200-2.800 4.400 4"/>', "znews-i"),
    "clock": I('<circle cx="12" cy="12" r="8.200"/><path d="M12 7.600V12l3 1.800"/>', "znews-i"),
})
TYPE_LABEL = {"article": "Article", "press": "Press Release"}
READ_LABEL = {"article": "Read Article", "press": "Read Press Release"}

JUMP = [("featured", "Featured"), ("press-releases", "Press Releases"), ("all-posts", "All Posts"),
        ("whitepapers", "Whitepapers"), ("case-studies", "Case Studies"),
        ("software-releases", "Software Releases"), ("brand-center", "Brand Center")]


def img(name, widths, height_for, sizes, alt, cls="", lazy=True):
    """WebP from assets/content-hub/img named <name>-<width>.webp."""
    w = widths[-1]
    srcset = ", ".join(f"{A}/img/{name}-{x}.webp {x}w" for x in widths)
    return (f'<img class="{cls}" src="{A}/img/{name}-{w}.webp" srcset="{srcset}" sizes="{sizes}" width="{w}" height="{height_for}" '
            f'alt="{esc(alt)}" {"loading=\"lazy\" " if lazy else "fetchpriority=\"high\" "}decoding="async">')


def meta(p, author=True):
    by = f'<span>{esc(p["author"])}</span>' if author and p.get("author") else ""
    return f'<p class="znews-meta">{by}<time datetime="{p["date"][:10]}">{fdate(p["date"])}</time></p>'


def label(p):
    return f'<p class="znews-label"><span class="zhub-type">{TYPE_LABEL[p["type"]]}</span><span class="zhub-sep" aria-hidden="true"> · </span>{esc(p["topic"])}</p>'


# ---------------------------------------------------------------- 1: featured
def featured(posts, cfg):
    by_slug = {p["slug"]: p for p in posts}
    f = cfg["featured"]
    picks = []
    if f.get("primary") and f["primary"] in by_slug:
        picks.append(by_slug[f["primary"]])
        for s in f.get("secondary", [])[:3]:
            if s in by_slug and by_slug[s] not in picks:
                picks.append(by_slug[s])
    if len(picks) < 4:   # fallback: most recent posts with a real image, never a duplicate
        for p in sorted(posts, key=lambda p: p["date"], reverse=True):
            if p["image"] and p not in picks:
                picks.append(p)
            if len(picks) == 4:
                break
    lead, side = picks[0], picks[1:4]
    side_html = "\n".join(f"""				<article class="zhub-mini" data-hub-reveal style="--hub-delay:{(i + 1) * 80}ms">
					{f'<a class="zhub-mini__media" href="{url(p)}" tabindex="-1" aria-hidden="true">{bn.picture(p, "150px", alt="")}</a>' if p["image"]
                    else f'<a class="zhub-mini__media zhub-mini__media--text" href="{url(p)}" tabindex="-1" aria-hidden="true">{ICON["news"]}<span>{TYPE_LABEL[p["type"]]}</span></a>'}
					<div class="zhub-mini__body">
						{label(p)}
						<h3 class="zhub-mini__title"><a href="{url(p)}">{esc(p["title"])}</a></h3>
						{meta(p, author=False)}
					</div>
				</article>""" for i, p in enumerate(side))
    return f"""<section class="zhub-section zhub-featured" id="featured" aria-labelledby="zhub-featured-title">
	<div class="z23w-container z23w-container--wide">
		<h2 class="zhub-h2" id="zhub-featured-title">Featured Content</h2>
		<div class="zhub-featured__grid">
			<article class="zhub-lead" data-hub-reveal>
				<a class="zhub-lead__media" href="{url(lead)}" tabindex="-1" aria-hidden="true">{bn.picture(lead, "(max-width: 900px) 100vw, 780px", alt="", lazy=False)}</a>
				{label(lead)}
				<h3 class="zhub-lead__title"><a href="{url(lead)}">{esc(lead["title"])}</a></h3>
				<p class="zhub-lead__excerpt">{esc(lead["excerpt"])}</p>
				{meta(lead)}
				<a class="znews-more" href="{url(lead)}" aria-label="{READ_LABEL[lead["type"]]}: {esc(lead["title"])}">Read More{ICON["arrow"]}</a>
			</article>
			<div class="zhub-featured__side">
{side_html}
			</div>
		</div>
	</div>
</section>"""


# ---------------------------------------------------------------- carousel chrome
def carousel_controls(name):
    return f"""<div class="zhub-arrows" data-hub-controls>
					<button class="zhub-arrow" type="button" data-hub-prev aria-label="Previous {name}" disabled>{ICON["prev"]}</button>
					<button class="zhub-arrow" type="button" data-hub-next aria-label="Next {name}">{ICON["next"]}</button>
				</div>"""


# ---------------------------------------------------------------- 2: press releases
def press(posts, cfg):
    items = sorted([p for p in posts if p["type"] == "press"], key=lambda p: p["date"], reverse=True)[:cfg["press_releases"]["count"]]
    cards = "\n".join(f"""				<li class="zhub-pr">
					<time class="zhub-pr__date" datetime="{p["date"][:10]}">{fdate(p["date"])}</time>
					<h3 class="zhub-pr__title"><a href="{url(p)}">{esc(p["title"])}</a></h3>
					<p class="zhub-pr__excerpt">{esc(p["excerpt"])}</p>
					<a class="znews-more" href="{url(p)}" aria-label="Read press release: {esc(p["title"])}">Read Press Release{ICON["arrow"]}</a>
				</li>""" for p in items)
    return f"""<section class="zhub-section zhub-press" id="press-releases" aria-labelledby="zhub-press-title">
	<div class="z23w-container z23w-container--wide" data-hub-carousel>
		<div class="zhub-head">
			<h2 class="zhub-h2" id="zhub-press-title">Recent Press Releases</h2>
			<div class="zhub-head__tools">
				<a class="znews-more" href="{cfg["press_releases"]["archive_url"]}">View All Press Releases{ICON["arrow"]}</a>
				{carousel_controls("press releases")}
			</div>
		</div>
		<ul class="zhub-track zhub-track--press" data-hub-track tabindex="0" role="region" aria-label="Recent press releases, scrolls sideways">
{cards}
		</ul>
	</div>
</section>"""


# ---------------------------------------------------------------- 3: all posts
def post_card(p):
    hay = " ".join([p["title"], p["excerpt"], p["topic"], TYPE_LABEL[p["type"]], p.get("author") or ""]).lower()
    attrs = (f'data-hub-item data-slug="{p["slug"]}" data-topic="{slugify(p["topic"])}" data-year="{p["date"][:4]}" '
             f'data-date="{p["date"]}" data-search="{esc(hay)}"')
    more = f'<a class="znews-more" href="{url(p)}" aria-label="{READ_LABEL[p["type"]]}: {esc(p["title"])}">{READ_LABEL[p["type"]]}{ICON["arrow"]}</a>'
    if p["image"]:
        return f"""				<article class="znews-card zhub-card" {attrs}>
					<a class="znews-card__media" href="{url(p)}" tabindex="-1" aria-hidden="true">{bn.picture(p, "(max-width: 700px) 100vw, (max-width: 1000px) 50vw, 400px", alt="")}</a>
					{label(p)}
					<h3 class="znews-card__title"><a href="{url(p)}">{esc(p["title"])}</a></h3>
					<p class="znews-card__excerpt">{esc(p["excerpt"])}</p>
					{meta(p)}
					{more}
				</article>"""
    # Text-first card for posts that have no image (most press releases)
    return f"""				<article class="znews-card zhub-card zhub-card--text" {attrs}>
					{label(p)}
					<h3 class="znews-card__title"><a href="{url(p)}">{esc(p["title"])}</a></h3>
					<p class="znews-card__excerpt">{esc(p["excerpt"])}</p>
					{meta(p)}
					{more}
				</article>"""


def all_posts(posts, cfg):
    ordered = sorted(posts, key=lambda p: p["date"], reverse=True)
    topics = [t for t in sorted({p["topic"] for p in posts})]
    years = sorted({p["date"][:4] for p in posts}, reverse=True)
    chips = '<button class="znews-chip" type="button" data-hub-topic="" aria-pressed="true">All Topics</button>' + "".join(
        f'<button class="znews-chip" type="button" data-hub-topic="{slugify(t)}" aria-pressed="false">{esc(t)}</button>' for t in topics)
    yopts = '<option value="">All Years</option>' + "".join(f'<option value="{y}">{y}</option>' for y in years)
    cards = "\n".join(post_card(p) for p in ordered)
    return f"""<section class="zhub-section zhub-posts" id="all-posts" aria-labelledby="zhub-posts-title">
	<div class="z23w-container z23w-container--wide" data-hub-posts data-per-page="{cfg["all_posts"]["per_page"]}">
		<h2 class="zhub-h2" id="zhub-posts-title">All Posts</h2>
		<div class="znews-toolbar zhub-toolbar">
			<div class="znews-toolbar__row">
				<div class="znews-search">
					<label class="z23w-visually-hidden" for="zhub-q">Search articles</label>
					{ICON["search"]}
					<input type="search" id="zhub-q" placeholder="Search articles..." autocomplete="off" data-hub-q>
				</div>
				<div class="znews-select">
					<label for="zhub-year">Year</label>
					<select id="zhub-year" data-hub-year>{yopts}</select>
				</div>
				<div class="znews-select">
					<label for="zhub-sort">Sort By</label>
					<select id="zhub-sort" data-hub-sort><option value="new">Newest First</option><option value="old">Oldest First</option></select>
				</div>
			</div>
			<div class="znews-chips" role="group" aria-label="Topics">{chips}</div>
			<div class="znews-toolbar__status">
				<p class="znews-count" role="status" aria-live="polite" data-hub-count></p>
				<button class="znews-clear" type="button" data-hub-clear hidden>Clear Filters</button>
			</div>
		</div>
		<div class="znews-grid zhub-grid" data-hub-list>
{cards}
		</div>
		<div class="znews-empty" data-hub-empty hidden>
			<p>No posts match those filters. Try a different search or <button type="button" data-hub-clear>clear all filters</button>.</p>
		</div>
		<nav class="znews-pages zhub-pages" aria-label="All Posts pages" data-hub-pages hidden></nav>
	</div>
</section>"""


# ---------------------------------------------------------------- 4: whitepapers
def whitepapers(cfg):
    cards = "\n".join(f"""			<article class="zhub-paper" data-hub-reveal style="--hub-delay:{i * 90}ms">
				<a class="zhub-paper__cover" href="{w["pdf"]}" target="_blank" rel="noopener" tabindex="-1" aria-hidden="true">{img(w["cover"], [360, 720], 932, "(max-width: 700px) 40vw, 220px", w["cover_alt"])}</a>
				<div class="zhub-paper__body">
					<p class="znews-label">Whitepaper</p>
					<h3 class="zhub-paper__title">{esc(w["title"])}</h3>
					<p class="zhub-paper__summary">{esc(w["summary"])}</p>
					<p class="zhub-paper__meta">{esc(w["published"])} · Presented by {esc(w["presented_by"])}</p>
					<a class="z23w-btn z23w-btn--gradient zhub-btn-icon" href="{w["pdf"]}" target="_blank" rel="noopener">{ICON["download"]}Download Whitepaper<span class="z23w-visually-hidden"> (PDF, {w["pages"]} pages, {w["pdf_size"]}, opens in a new tab)</span></a>
					<p class="zhub-paper__file" aria-hidden="true">PDF · {w["pages"]} pages · {w["pdf_size"]}</p>
				</div>
			</article>""" for i, w in enumerate(cfg["whitepapers"]))
    return f"""<section class="zhub-section zhub-papers" id="whitepapers" aria-labelledby="zhub-papers-title">
	<div class="z23w-container z23w-container--wide">
		<h2 class="zhub-h2" id="zhub-papers-title">Whitepapers</h2>
		<div class="zhub-papers__grid">
{cards}
		</div>
	</div>
</section>"""


# ---------------------------------------------------------------- 5: case studies
def case_studies(cfg):
    cs = cfg["case_studies"]
    cards = "\n".join(f"""				<li class="zhub-case">
					<div class="zhub-case__media">
						{img(c["photo"], [480, 675], 450, "(max-width: 700px) 88vw, (max-width: 1000px) 46vw, 420px", c["photo_alt"])}
						<span class="zhub-case__logo">{img(c["logo"], [320], 0, "150px", c["logo_alt"]).replace(' height="0"', "")}</span>
					</div>
					<div class="zhub-case__body">
						<p class="znews-label">{esc(c["industry"])}</p>
						<p class="zhub-case__name">{esc(c["name"])}</p>
						<h3 class="zhub-case__title"><a href="{c["url"]}">{esc(c["headline"])}</a></h3>
						<p class="zhub-case__summary">{esc(c["summary"])}</p>
						<a class="znews-more" href="{c["url"]}" aria-label="Read case study: {esc(c["name"])}">Read Case Study{ICON["arrow"]}</a>
					</div>
				</li>""" for c in cs["items"])
    return f"""<section class="zhub-section zhub-cases" id="case-studies" aria-labelledby="zhub-cases-title">
	<div class="z23w-container z23w-container--wide" data-hub-carousel>
		<div class="zhub-head">
			<h2 class="zhub-h2" id="zhub-cases-title">Featured Case Studies</h2>
			<div class="zhub-head__tools">
				<a class="znews-more" href="{cs["archive_url"]}">View All Case Studies{ICON["arrow"]}</a>
				{carousel_controls("case studies")}
			</div>
		</div>
		<ul class="zhub-track zhub-track--cases" data-hub-track tabindex="0" role="region" aria-label="Featured case studies, scrolls sideways">
{cards}
		</ul>
	</div>
</section>"""


# ---------------------------------------------------------------- 6: software releases
def releases(cfg):
    r = cfg["releases"]
    return f"""<section class="zhub-section zhub-releases" id="software-releases" aria-labelledby="zhub-releases-title">
	<div class="z23w-container z23w-container--wide">
		<div class="zhub-banner" data-hub-reveal>
			<div class="zhub-banner__copy">
				<h2 class="zhub-banner__title" id="zhub-releases-title">{esc(r["heading"])}</h2>
				<p class="zhub-banner__body">{esc(r["body"])}</p>
				<a class="z23w-btn z23w-btn--gradient" href="{r["url"]}">{esc(r["cta"])}</a>
			</div>
			<div class="zhub-banner__media" aria-hidden="true">
				<img src="{A}/img/releases-laptop-1200.webp" srcset="{A}/img/releases-laptop-700.webp 700w, {A}/img/releases-laptop-1200.webp 1200w" sizes="(max-width: 900px) 90vw, 560px" width="1200" height="704" alt="" loading="lazy" decoding="async">
			</div>
		</div>
	</div>
</section>"""


# ---------------------------------------------------------------- 7: brand center
def brand(cfg):
    b = cfg["brand_center"]
    icon = {"guidelines": ICON["palette"], "logos": ICON["loop"], "products": ICON["image"]}
    tiles = []
    for i, r in enumerate(b["resources"]):
        head = f"""<span class="zhub-tile__icon">{icon[r["key"]]}</span>
					<span class="zhub-tile__text">
						<span class="zhub-tile__title">{esc(r["title"])}</span>
						<span class="zhub-tile__label">{esc(r["label"])}</span>
					</span>"""
        if r["url"]:
            size = f', {esc(r["size"])}' if r["size"] else ""
            tiles.append(f"""				<li><a class="zhub-tile zhub-tile--{r["key"]}" href="{r["url"]}" download>
					{head}
					<span class="zhub-tile__cta">{ICON["download"]}Download<span class="z23w-visually-hidden"> {esc(r["title"])} ({r["format"]}{size})</span></span>
				</a></li>""")
        else:
            tiles.append(f"""				<li><div class="zhub-tile zhub-tile--{r["key"]} is-pending">
					{head}
					<span class="zhub-tile__cta zhub-tile__cta--pending">{ICON["clock"]}Coming soon</span>
				</div></li>""")
    return f"""<section class="zhub-section zhub-brand" id="brand-center" aria-labelledby="zhub-brand-title">
	<div class="z23w-container z23w-container--wide">
		<h2 class="zhub-h2" id="zhub-brand-title">{esc(b["heading"])}</h2>
		<div class="zhub-brand__grid">
			<div class="zhub-brand__feature" data-hub-reveal>
				<div class="zhub-brand__image">{img(b["image"], [800, 1400], 788, "(max-width: 900px) 100vw, 720px", b["image_alt"])}</div>
				<h3 class="zhub-brand__sub">{esc(b["subheading"])}</h3>
				<p class="zhub-brand__body">{esc(b["body"])}</p>
			</div>
			<ul class="zhub-tiles" aria-label="Brand downloads">
{chr(10).join(tiles)}
			</ul>
		</div>
	</div>
</section>"""


# ---------------------------------------------------------------- page
def page(cfg, body):
    header, footer = shell_parts()
    title = "Zultys Content Hub | Articles, Press Releases & Resources"
    desc = "Explore Zultys articles, company news, whitepapers, customer case studies, software releases, and downloadable brand resources."
    canonical = "https://www.zultys.com/content-hub/"
    ld = {"@context": "https://schema.org", "@type": "CollectionPage", "name": "Zultys Content Hub", "description": desc, "url": canonical,
          "publisher": {"@type": "Organization", "name": "Zultys", "url": "https://www.zultys.com/"}}
    jump = "".join(f'<li><a href="#{i}">{t}</a></li>' for i, t in JUMP)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="robots" content="noindex, nofollow">
<link rel="canonical" href="{canonical}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Zultys">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{bn.OG_FALLBACK}">
<script type="application/ld+json">{json.dumps(ld)}</script>
<link rel="icon" href="/assets/z23w/icons/favicon.svg" type="image/svg+xml">
<script>document.documentElement.classList.add('zhub-js')</script>
<link rel="preconnect" href="https://use.typekit.net" crossorigin>
<!-- Proxima Nova: the same Adobe Fonts kit the Zultys site loads -->
<link rel="stylesheet" href="https://use.typekit.net/gid7nhu.css">
<!-- Shared design system (tokens, type, buttons) and the staging header/footer -->
<link rel="stylesheet" href="/assets/z23w/css/z23w.css">
<link rel="stylesheet" href="/assets/z23w/css/staging-shell.css">
<!-- Blog & News: light header, article cards, toolbar and pagination reused as-is -->
<link rel="stylesheet" href="/assets/news/css/news.css">
<!-- Content Hub only -->
<link rel="stylesheet" href="{A}/css/hub.css">
</head>
<body>
<div class="z23w znews zhub" id="zhub-page">
<a class="z23w-skip-link" href="#zhub-content">Skip to main content</a>

<!-- STAGING SHELL: header, light variant (replace with the global Zultys header) -->
{header}
<!-- /STAGING SHELL -->

<main id="zhub-content">
<section class="zhub-intro" aria-labelledby="zhub-title">
	<div class="z23w-container z23w-container--wide">
		<h1 class="zhub-title" id="zhub-title">Content Hub</h1>
		<p class="zhub-intro__lead">{esc(cfg["intro"])}</p>
	</div>
</section>
<nav class="zhub-jump" aria-label="Content Hub sections">
	<div class="z23w-container z23w-container--wide">
		<ul>{jump}</ul>
	</div>
</nav>

{body}
</main>

<!-- STAGING SHELL: footer (replace with the global Zultys footer) -->
{footer}
<!-- /STAGING SHELL -->
</div>
<script src="{A}/js/hub.js" defer></script>
</body>
</html>
"""


def main():
    posts = json.load(open(os.path.join(HERE, "news-data.json"), encoding="utf-8"))["posts"]
    tax = json.load(open(os.path.join(HERE, "news-taxonomy.json"), encoding="utf-8"))
    cfg = json.load(open(os.path.join(HERE, "content-hub.json"), encoding="utf-8"))
    for p in posts:
        p["topic"] = tax["topics"][p["slug"]]
    body = "\n\n".join([featured(posts, cfg), press(posts, cfg), all_posts(posts, cfg), whitepapers(cfg),
                        case_studies(cfg), releases(cfg), brand(cfg)])
    bn.write("content-hub/index.html", page(cfg, body))
    print("content-hub/index.html:", len(posts), "posts,", len(cfg["whitepapers"]), "whitepapers,",
          len(cfg["case_studies"]["items"]), "case studies")


if __name__ == "__main__":
    main()
