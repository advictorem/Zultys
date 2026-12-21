#!/usr/bin/env python3
"""Build the redesigned Software Releases page at /release/.

Inputs
  tools/releases-data.json     WordPress snapshot (tools/fetch_releases.py)
  tools/release-taxonomy.json  the seven filter categories and verified additions
  /tmp/relsrc/*                original release artwork downloaded by the fetch

Outputs
  release/index.html                       the page (every release is in the HTML)
  release/<slug>/index.html                one page per release, in the Blog & News article layout
  archived-versions-of-zac/index.html      the archived ZAC downloads page, same layout
  assets/release/data/search-index.json    release body text, loaded on the first search
  assets/release/img/*.webp                release artwork, trimmed, two widths

Run: python3 tools/build_release_page.py

Titles, dates, excerpts and links are printed exactly as published on zultys.com/release.
Release text is printed as published; download links keep pointing at Zultys's own hosts.
"""
import datetime, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_news_pages as bn
from build_bundles_page import shell_parts

ROOT = bn.ROOT
A = "/assets/release"
SRC = "/tmp/relsrc"
esc = bn.esc
I = bn.I
PER_PAGE = 6  # standard cards shown under the featured release before "Load More"

ICON = {
    "search": bn.ICON["search"],
    "arrow": bn.ICON["arrow"],
    "x": I('<path d="M7 7l10 10M17 7L7 17"/>', "zrel-i"),
    "check": I('<path d="M5.500 12.400l4.200 4.200 8.800-9.200"/>', "zrel-i zrel-chip__check"),
    "chev": '<svg class="zrel-chevron" viewBox="0 0 12 7" aria-hidden="true"><path d="M1 1l5 5 5-5" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    "expand": '<svg class="zrel-expand__icon" viewBox="0 0 16 16" aria-hidden="true"><path d="M4 3l4 4 4-4M4 9l4 4 4-4" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    "archive": I('<rect x="3.400" y="4.400" width="17.200" height="4.400" rx="1.200"/><path d="M5 8.800v9.400a1.600 1.600 0 0 0 1.600 1.600h10.800a1.600 1.600 0 0 0 1.600-1.600V8.800M12 11.600v5.200M9.600 14.600l2.400 2.400 2.400-2.400"/>', "zrel-i"),
    "sort": '<svg class="zrel-sort__icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path class="zrel-sort__up" d="M7.500 20V4M3.500 8l4-4 4 4"/><path class="zrel-sort__down" d="M16.500 4v16M12.500 16l4 4 4-4"/></svg>',
    "rss": I('<path d="M5 11.200a7.800 7.800 0 0 1 7.800 7.800M5 5a14 14 0 0 1 14 14"/><circle cx="6.200" cy="17.800" r="1.400" fill="currentColor" stroke="none"/>', "zrel-i"),
    "prev": I('<path d="M15 5.500L8.500 12 15 18.500"/>', "zrel-i"),
    "next": I('<path d="M9 5.500L15.500 12 9 18.500"/>', "zrel-i"),
}


def fdate(iso):
    d = datetime.date.fromisoformat(iso)
    return f"{d.strftime('%B')} {d.day}, {d.year}"


# ------------------------------------------------------------------ data
def load():
    data = json.load(open(os.path.join(ROOT, "tools", "releases-data.json")))
    tax = json.load(open(os.path.join(ROOT, "tools", "release-taxonomy.json")))
    used = []
    for r in data["releases"]:
        used += [p for p in r["products"] if p not in used]
    names = [n for n in tax["order"] if n in used] + [n for n in used if n not in tax["order"]]
    cats = [{"slug": bn.slugify(n), "label": n} for n in names]
    slug = {c["label"]: c["slug"] for c in cats}
    press = os.path.join(ROOT, "news-blog", "press")
    items = []
    for r in data["releases"]:
        items.append(dict(r, categories=[slug[n] for n in names if n in r["products"]], legacy=False, href=f"/release/{r['slug']}/"))
    for r in data["other_release_notes"]:
        # Older entries are news posts; they already have a redesigned page under Blog & News.
        local = os.path.exists(os.path.join(press, r["slug"], "index.html"))
        items.append(dict(r, categories=[], legacy=True, href=f"/news-blog/press/{r['slug']}/" if local else r["url"]))
    items.sort(key=lambda r: r["date"], reverse=True)
    return data, cats, items


# ------------------------------------------------------------------ images
def process_images(items):
    """Trim each release's artwork to its visible pixels and save two WebP widths.
    One image (the newest release) ships on a flat light-gray background: that background
    is made transparent so the devices sit on the blue module like the other artwork."""
    from PIL import Image
    import numpy as np
    from scipy import ndimage as ndi
    out_dir = os.path.join(ROOT, "assets", "release", "img")
    os.makedirs(out_dir, exist_ok=True)
    done = {}
    for r in items:
        img = r.get("image")
        if not img:
            continue
        name = img["file"].split("-", 1)[0]
        if name in done:
            img.update(done[name]); continue
        big = os.path.join(out_dir, f"{name}-1200.webp")
        if not os.path.exists(big):
            im = Image.open(os.path.join(SRC, img["file"])).convert("RGBA")
            a = np.array(im)
            cutout = (a[..., 3] < 10).mean() < .01
            if cutout:  # opaque: remove a flat edge-connected background
                rgb = a[..., :3].astype(np.float32)
                bg = np.median(np.concatenate([rgb[0], rgb[-1], rgb[:, 0], rgb[:, -1]]), axis=0)
                d = np.abs(rgb - bg).max(2); sat = rgb.max(2) - rgb.min(2)
                lab, _ = ndi.label((d < 35) & (sat < 16))
                edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
                region = np.isin(lab, list(edge))
                flat = d < 6; lab2, n2 = ndi.label(flat)
                sizes = ndi.sum(flat, lab2, range(1, n2 + 1))
                region |= np.isin(lab2, [i + 1 for i, s in enumerate(sizes) if s > 150])
                region = ndi.binary_opening(region, iterations=1)
                lum, lb = rgb.mean(2), bg.mean()
                al = np.where(region, np.clip((lb - lum) / lb * 2.6, 0, 1), 1.0)
                # Pull the outline in 2px so no light fringe of the old background is left,
                # then soften it so the edge is smooth rather than stepped.
                core = ndi.binary_erosion(ndi.binary_closing(~region, iterations=2), iterations=2)
                edge_al = np.clip(ndi.gaussian_filter(core.astype(np.float32), 1.0) * 1.15, 0, 1)
                near_obj = ndi.binary_dilation(~region, iterations=2)
                al = np.where(near_obj, edge_al, al)
                a = np.dstack([np.where(region[..., None], 0, rgb), al * 255]).astype(np.uint8)
                im = Image.fromarray(a, "RGBA")
            box = im.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox()
            if cutout:
                # Removing the background can leave stray specks and faint haze at the frame
                # edges: drop them so the trim follows the artwork and it fills the module.
                a = np.array(im)
                lab, n = ndi.label(a[..., 3] > 8)
                sizes = ndi.sum(a[..., 3] > 8, lab, range(1, n + 1))
                a[np.isin(lab, [i + 1 for i, s in enumerate(sizes) if s < a[..., 3].size * .0002])] = 0
                im = Image.fromarray(a, "RGBA")
                solid = a[..., 3] > 60
                ys, xs = np.where(solid.sum(1) > 2)[0], np.where(solid.sum(0) > 2)[0]
                box = (int(xs[0]), int(ys[0]), int(xs[-1]) + 1, int(ys[-1]) + 1)
            im = im.crop(box)
            for w in (640, 1200):
                h = round(im.height * w / im.width)
                im.resize((w, h), Image.LANCZOS).save(os.path.join(out_dir, f"{name}-{w}.webp"), quality=86, method=6)
        with Image.open(big) as im:
            meta = {"name": name, "w": im.width, "h": im.height}
        done[name] = meta
        img.update(meta)


def picture(r, sizes, lazy=True, cls="zrel-media__img"):
    img = r["image"]
    n = img["name"]
    h640 = round(img["h"] * 640 / img["w"])
    alt = img["alt"] or ""
    return (f'<img class="{cls}" src="{A}/img/{n}-1200.webp" srcset="{A}/img/{n}-640.webp 640w, {A}/img/{n}-1200.webp 1200w" '
            f'sizes="{sizes}" width="{img["w"]}" height="{img["h"]}" alt="{esc(alt)}" '
            f'{"loading=\"lazy\" " if lazy else "fetchpriority=\"high\" "}decoding="async">')


# ------------------------------------------------------------------ markup
def tags(r, labels, cls="zrel-tags"):
    if not r["categories"]:
        return ""
    lis = "".join(f'<li>{esc(labels[c])}</li>' for c in r["categories"])
    return f'<ul class="{cls}" aria-label="Categories">{lis}</ul>'


def card(r, labels, idx):
    """One horizontal release module: copy on the left, the release's own artwork on the
    right, category tags in the top right corner. Every release uses this same module."""
    media = ""
    if r.get("image"):
        media = f'<div class="zrel-card__media">{picture(r, "(max-width: 1100px) 46vw, 600px", lazy=idx > 1)}</div>'
    cls = "zrel-card" + ("" if media else " zrel-card--text")
    return f"""<li class="zrel-item" data-rel="{r["id"]}">
	<article class="{cls}" aria-labelledby="t-{r["id"]}">
		<div class="zrel-card__copy">
			<p class="zrel-card__latest">Latest Release</p>
			<h3 class="zrel-card__title" id="t-{r["id"]}">{esc(r["title"])}</h3>
			<p class="zrel-card__date"><time datetime="{r["date"]}">{fdate(r["date"])}</time></p>
			<p class="zrel-card__excerpt">{esc(r["excerpt"])}</p>
			<a class="z23w-btn z23w-btn--gradient zrel-card__cta" href="{esc(r["href"])}" aria-describedby="t-{r["id"]}">View Release Notes</a>
		</div>
		{tags(r, labels)}
		{media}
	</article>
</li>"""


def row(r, labels):
    return f"""<li class="zrel-row" data-rel="{r["id"]}">
	<div class="zrel-row__main">
		<h4 class="zrel-row__title" id="t-{r["id"]}">{esc(r["title"])}</h4>
		<p class="zrel-row__meta"><time datetime="{r["date"]}">{fdate(r["date"])}</time></p>
	</div>
	<a class="zrel-row__link" href="{esc(r["href"])}" aria-describedby="t-{r["id"]}">View Release Notes{ICON["arrow"]}</a>
</li>"""


def page(data, cats, items):
    header, footer = shell_parts()
    labels = {c["slug"]: c["label"] for c in cats}
    current = [r for r in items if not r["legacy"]]
    legacy = [r for r in items if r["legacy"]]
    years = sorted({r["date"][:4] for r in items}, reverse=True)
    leg_years = sorted({r["date"][:4] for r in legacy}, reverse=True)

    opts = "".join(f'<label class="zrel-opt"><input type="checkbox" value="{c["slug"]}" data-rel-cat><span class="zrel-opt__box" aria-hidden="true"></span><span>{esc(c["label"])}</span></label>' for c in cats)
    year_opts = '<option value="">All Years</option>' + "".join(f'<option value="{y}">{y}</option>' for y in years)

    cards = "\n".join(card(r, labels, i) for i, r in enumerate(current))
    groups = []
    for y in leg_years:
        rows = [r for r in legacy if r["date"][:4] == y]
        n = len(rows)
        groups.append(f"""<section class="zrel-year" data-year="{y}" aria-labelledby="y-{y}">
	<h3 class="zrel-year__head"><button class="zrel-year__btn" type="button" id="y-{y}" aria-expanded="true" aria-controls="yl-{y}" data-year-toggle><span class="zrel-year__name">{y}</span><span class="zrel-year__count" data-year-count data-total="{n}">{n} release note{"s" if n != 1 else ""}</span>{ICON["chev"]}</button></h3>
	<ul class="zrel-rows" id="yl-{y}">
{chr(10).join(row(r, labels) for r in rows)}
	</ul>
</section>""")

    records = [{"id": r["id"], "t": r["title"], "d": r["date"], "c": r["categories"], "v": r["versions"],
                "p": r["products"], "e": r["excerpt"], "l": 1 if r["legacy"] else 0} for r in items]
    newest = current[0]["id"] if current else ""

    title = "Zultys Software Releases | Release Notes & Updates"
    desc = "Browse Zultys software release notes and updates for ZAC, Mobile ZAC, MX systems, AI tools, integrations, reporting, and administration."
    canonical = "https://www.zultys.com/release/"
    rss = data["rss_url"]
    ld = {"@context": "https://schema.org", "@type": "CollectionPage", "name": "Zultys Software Releases", "description": desc, "url": canonical,
          "publisher": {"@type": "Organization", "name": "Zultys", "url": "https://www.zultys.com/"},
          "mainEntity": {"@type": "ItemList", "numberOfItems": len(items), "itemListElement": [
              {"@type": "ListItem", "position": i + 1, "item": {"@type": "Article", "headline": r["title"], "url": r["url"], "datePublished": r["date"]}}
              for i, r in enumerate(items)]}}

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="robots" content="noindex, nofollow">
<link rel="canonical" href="{canonical}">
<link rel="alternate" type="application/rss+xml" title="Zultys Software Releases" href="{rss}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Zultys">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{bn.OG_FALLBACK}">
<script type="application/ld+json">{json.dumps(ld)}</script>
<link rel="icon" href="/assets/z23w/icons/favicon.svg" type="image/svg+xml">
<script>document.documentElement.classList.add('zrel-js')</script>
<link rel="preconnect" href="https://use.typekit.net" crossorigin>
<!-- Proxima Nova: the same Adobe Fonts kit the Zultys site loads -->
<link rel="stylesheet" href="https://use.typekit.net/gid7nhu.css">
<!-- Shared design system (tokens, type, buttons) and the staging header/footer -->
<link rel="stylesheet" href="/assets/z23w/css/z23w.css">
<link rel="stylesheet" href="/assets/z23w/css/staging-shell.css">
<!-- Blog & News: light header, search field, selects, clear, empty state reused as-is -->
<link rel="stylesheet" href="/assets/news/css/news.css">
<!-- Software Releases only -->
<link rel="stylesheet" href="{A}/css/release.css">
<link rel="preload" as="image" href="{A}/img/{current[0]["image"]["name"]}-1200.webp" media="(min-width: 768px)" fetchpriority="high">
</head>
<body>
<div class="z23w znews zrel" id="zrel-page">
<a class="z23w-skip-link" href="#zrel-content">Skip to main content</a>

<!-- STAGING SHELL: header, light variant (replace with the global Zultys header) -->
{header}
<!-- /STAGING SHELL -->

<main id="zrel-content">
<!-- Module 1: introduction, with the RSS subscription (the WordPress release feed) -->
<section class="zrel-intro" aria-labelledby="zrel-title">
	<div class="z23w-container z23w-container--wide zrel-intro__row">
		<div class="zrel-intro__copy">
			<h1 class="zrel-title" id="zrel-title">Zultys Software Releases</h1>
			<p class="zrel-lead">Find the latest Zultys software releases, updates, enhancements, and technical notes. Search by product, version, or category to access the information you need.</p>
		</div>
		<a class="zrel-rss" href="{esc(rss)}" target="_blank" rel="noopener" type="application/rss+xml">{ICON["rss"]}Subscribe via RSS</a>
	</div>
</section>

<!-- Module 2: Filter By (left), search (centre), Sort and Year (right). Works on the full
     archive. URL keys: ?search= &category=a,b &year= &sort=oldest -->
<section class="zrel-filters" aria-label="Search and filter releases">
	<div class="z23w-container z23w-container--wide">
		<div class="zrel-tools">
			<div class="zrel-filter znews-select" data-rel-filter>
				<span class="zrel-filter__label" id="zrel-filter-label">Filter By</span>
				<button class="zrel-filter__btn" type="button" aria-haspopup="true" aria-expanded="false" aria-controls="zrel-filter-menu" aria-labelledby="zrel-filter-label zrel-filter-value" data-rel-filter-btn><span id="zrel-filter-value" data-rel-filter-value>All Categories</span></button>
				<div class="zrel-filter__menu" id="zrel-filter-menu" role="group" aria-labelledby="zrel-filter-label" hidden data-rel-filter-menu>{opts}</div>
			</div>
			<form class="zrel-search znews-search" role="search" action="/release/" data-rel-form>
				<label class="z23w-visually-hidden" for="zrel-q">Search releases</label>
				{ICON["search"]}
				<input id="zrel-q" name="search" type="search" placeholder="Search releases, versions, or keywords..." autocomplete="off" spellcheck="false" data-rel-q>
				<button class="zrel-search__clear" type="button" aria-label="Clear search" hidden data-rel-q-clear>{ICON["x"]}</button>
			</form>
			<div class="zrel-selects">
				<div class="znews-select zrel-sort"><span class="zrel-filter__label" aria-hidden="true">Sort</span><button class="zrel-sort__btn" type="button" data-rel-sort data-sort="newest" aria-label="Sorted newest first. Switch to oldest first" title="Newest first">{ICON["sort"]}</button></div>
				<div class="znews-select"><label for="zrel-year">Year</label><select id="zrel-year" data-rel-year>{year_opts}</select></div>
			</div>
		</div>
		<div class="zrel-status">
			<p class="z23w-visually-hidden" role="status" aria-live="polite" data-rel-count></p>
			<button class="znews-clear" type="button" hidden data-rel-clear>Clear Filters</button>
		</div>
	</div>
</section>

<!-- Module 3: software release listings. All {len(current)} releases are in the HTML; the script
     shows {1 + PER_PAGE} and then "Load More". -->
<section class="zrel-list" aria-labelledby="zrel-list-title">
	<div class="z23w-container z23w-container--wide">
		<h2 class="z23w-visually-hidden" id="zrel-list-title">Software releases</h2>
		<ul class="zrel-grid" data-rel-grid data-newest="{newest}">
{cards}
		</ul>
		<div class="zrel-none" hidden data-rel-none-current><p>No recent releases match these filters.</p><p class="zrel-none__hint" data-rel-older-hint></p></div>
		<div class="znews-empty zrel-empty" hidden data-rel-empty>
			<p class="zrel-empty__title">No matching releases found.</p>
			<p>Try another keyword or clear your filters.</p>
			<button type="button" data-rel-clear>Clear Filters</button>
		</div>
		<div class="zrel-more" data-rel-more-wrap>
			<button class="z23w-btn z23w-btn--outline-light zrel-more__btn" type="button" data-rel-more>Load More Releases</button>
		</div>
	</div>
</section>

<!-- Module 4: Other Release Notes, grouped by year, open by default -->
<section class="zrel-archive" aria-labelledby="zrel-archive-title" data-rel-archive>
	<div class="z23w-container z23w-container--wide">
		<div class="zrel-archive__head">
			<h2 class="zrel-archive__title" id="zrel-archive-title">Other Release Notes</h2>
			<button class="zrel-expand is-all-open" type="button" aria-expanded="true" data-rel-expand-all>{ICON["expand"]}<span data-rel-expand-label>Collapse All</span></button>
		</div>
		<div class="zrel-years" data-rel-years>
{chr(10).join(groups)}
		</div>
	</div>
</section>

<!-- Module 5: archived ZAC versions -->
<section class="zrel-zac" aria-labelledby="zrel-zac-title">
	<div class="z23w-container z23w-container--wide">
		<div class="zrel-zac__panel">
			<span class="zrel-zac__icon">{ICON["archive"]}</span>
			<div class="zrel-zac__copy">
				<h2 class="zrel-zac__title" id="zrel-zac-title">Looking for an Earlier ZAC Version?</h2>
				<p>Access archived ZAC versions and related downloads.</p>
			</div>
			<a class="z23w-btn z23w-btn--gradient" href="/archived-versions-of-zac/">View ZAC Versions</a>
		</div>
	</div>
</section>
</main>

<!-- STAGING SHELL: footer (replace with the global Zultys footer) -->
{footer}
<!-- /STAGING SHELL -->
</div>
<script type="application/json" id="zrel-data">{json.dumps({"perPage": PER_PAGE, "cats": labels, "items": records}, ensure_ascii=False).replace("</", "<\\/")}</script>
<script src="{A}/js/release.js" defer></script>
</body>
</html>
"""


# ------------------------------------------------------------------ interior pages
# Release notes and the archived ZAC page use the Blog & News article layout as-is
# (news.css / news.js), so they match the Content Hub articles.
def localize(body, items):
    """Links between release pages stay on this site."""
    for r in items:
        if not r["legacy"]:
            body = body.replace(f'href="{r["url"]}"', f'href="{r["href"]}"').replace(f'href="{r["url"].rstrip("/")}"', f'href="{r["href"]}"')
    return body.replace('href="https://www.zultys.com/archived-versions-of-zac/"', 'href="/archived-versions-of-zac/"').replace('href="https://www.zultys.com/release/"', 'href="/release/"')


def crumbs(title):
    return f"""<nav class="znews-crumbs" aria-label="Breadcrumb">
				<ol>
					<li><a href="{bn.SITE}/">Home</a></li>
					<li><a href="/release/">Software Releases</a></li>
					<li aria-current="page">{esc(title)}</li>
				</ol>
			</nav>"""


BACK = f'<p class="znews-back"><a href="/release/">{bn.ICON["back"]}Back to Software Releases</a></p>'


def detail(r, labels, items):
    body, toc = bn.with_toc(localize(r["body_html"], items))
    if len(toc) < 3 or len(r["body"].split()) < 600:
        toc = []
    meta = [f'<span>Published <time datetime="{r["date"]}">{fdate(r["date"])}</time></span>']
    if r["modified"] > r["date"]:
        meta.append(f'<span>Updated <time datetime="{r["modified"]}">{fdate(r["modified"])}</time></span>')
    meta.append("<span>Zultys, Inc.</span>")
    toc_html = ""
    if toc:
        links = "".join(f'<li><a href="#{i}">{esc(t)}</a></li>' for i, t in toc)
        toc_html = f"""
			<aside class="znews-toc" aria-labelledby="znews-toc-title">
				<details open data-znews-toc>
					<summary id="znews-toc-title">On This Page{bn.ICON["chev"]}</summary>
					<ol>{links}</ol>
				</details>
			</aside>"""
    kind = "article" if toc else "press"
    label = " · ".join(labels[c] for c in r["categories"]) or "Software Release"
    share = bn.share({"canonical": r["url"], "title": r["title"]})
    main = f"""
<article class="znews-article znews-article--{kind}{' has-toc' if toc else ''}">
	<header class="z23w-container znews-article__head">
			{crumbs(r["title"])}
			<p class="znews-label">{esc(label)}</p>
			<h1 class="znews-article__title">{esc(r["title"])}</h1>
			<p class="znews-article__meta">{"".join(meta)}</p>
			{share}
	</header>
	<div class="z23w-container znews-article__layout">{toc_html}
		<div class="znews-prose">
{body}
			<p class="znews-print-source">Source: {esc(r["url"])}</p>
			{BACK}
		</div>
	</div>
</article>
"""
    ld = {"@context": "https://schema.org", "@type": "TechArticle", "headline": r["title"][:110], "datePublished": r["date"],
          "dateModified": r["modified"], "mainEntityOfPage": r["url"], "url": r["url"], "description": r["excerpt"],
          "author": {"@type": "Organization", "name": "Zultys"},
          "publisher": {"@type": "Organization", "name": "Zultys", "logo": {"@type": "ImageObject", "url": bn.OG_FALLBACK}}}
    og = r["image"]["source_url"] if r.get("image") else None
    bn.write(f'release/{r["slug"]}/index.html',
             bn.page(f'{r["title"]} | Zultys', r["excerpt"], r["url"], main, og_image=og, og_type="article", jsonld=ld,
                     page_class=f"znews--detail znews--{kind}"))


def zac_page(data, items):
    z = data["archived_zac_page"]
    desc = "Download previously released versions of ZAC software for Macintosh and Windows, with system requirements."
    main = f"""
<article class="znews-article znews-article--press">
	<header class="z23w-container znews-article__head">
			{crumbs(z["title"])}
			<p class="znews-label">Software Releases</p>
			<h1 class="znews-article__title">{esc(z["title"])}</h1>
	</header>
	<div class="z23w-container znews-article__layout">
		<div class="znews-prose">
{localize(z["body_html"], items)}
			{BACK}
		</div>
	</div>
</article>
"""
    bn.write("archived-versions-of-zac/index.html",
             bn.page(f'{z["title"]} | Zultys', desc, z["url"], main, page_class="znews--detail znews--press"))


def main():
    data, cats, items = load()
    process_images(items)
    os.makedirs(os.path.join(ROOT, "assets", "release", "data"), exist_ok=True)
    # Search index: release body text (lower-cased), fetched by the page on first search.
    index = {r["id"]: r["body"] for r in items}
    json.dump(index, open(os.path.join(ROOT, "assets", "release", "data", "search-index.json"), "w"), ensure_ascii=False, separators=(",", ":"))
    bn.write("release/index.html", page(data, cats, items))
    labels = {c["slug"]: c["label"] for c in cats}
    for r in items:
        if not r["legacy"]:
            detail(r, labels, items)
    zac_page(data, items)
    counts = {c["label"]: sum(c["slug"] in r["categories"] for r in items) for c in cats}
    print(len(items), "releases;", counts)


if __name__ == "__main__":
    main()
