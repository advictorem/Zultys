#!/usr/bin/env python3
"""Build the redesigned Software Releases page at /release/.

Inputs
  tools/releases-data.json     WordPress snapshot (tools/fetch_releases.py)
  tools/release-taxonomy.json  the seven filter categories and verified additions
  /tmp/relsrc/*                original release artwork downloaded by the fetch

Outputs
  release/index.html                       the page (every release is in the HTML)
  assets/release/data/search-index.json    release body text, loaded on the first search
  assets/release/img/*.webp                release artwork, trimmed, two widths

Run: python3 tools/build_release_page.py

Titles, dates, excerpts and links are printed exactly as published on zultys.com/release.
Every release links to its existing page on zultys.com; no release page is rebuilt here.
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
    cats = tax["categories"]
    by_product = {p: c["slug"] for c in cats for p in c["wp_products"]}
    order = [c["slug"] for c in cats]
    items = []
    for r in data["releases"]:
        c = {by_product[p] for p in r["products"] if p in by_product}
        c |= set(tax["overrides"].get(r["slug"], {}).get("add", []))
        items.append(dict(r, categories=[s for s in order if s in c], legacy=False))
    for r in data["other_release_notes"]:
        c = set(tax["legacy"][r["slug"]]["categories"])
        items.append(dict(r, categories=[s for s in order if s in c], legacy=True))
    for r in items:
        unknown = set(r["categories"]) - set(order)
        assert not unknown, (r["slug"], unknown)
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
            if (a[..., 3] < 10).mean() < .01:  # opaque: remove a flat edge-connected background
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
                soft = ndi.uniform_filter((~region).astype(np.float32), 3)
                al = np.where(~region, np.minimum(1, soft * 1.6), al)
                a = np.dstack([np.where(region[..., None], 0, rgb), al * 255]).astype(np.uint8)
                im = Image.fromarray(a, "RGBA")
            box = im.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox()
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
    """One release module. The script promotes the first visible one to the large layout,
    so both sizes share this markup."""
    media = ""
    if r.get("image"):
        media = f'<div class="zrel-card__media">{picture(r, "(max-width: 767px) 88vw, (max-width: 1100px) 44vw, 560px", lazy=idx > 2)}</div>'
    cls = "zrel-card" + ("" if media else " zrel-card--text")
    return f"""<li class="zrel-item" data-rel="{r["id"]}">
	<article class="{cls}" aria-labelledby="t-{r["id"]}">
		<div class="zrel-card__copy">
			<p class="zrel-card__meta"><span class="zrel-card__latest">Latest Release</span><time datetime="{r["date"]}">{fdate(r["date"])}</time></p>
			<h3 class="zrel-card__title" id="t-{r["id"]}">{esc(r["title"])}</h3>
			{tags(r, labels)}
			<p class="zrel-card__excerpt">{esc(r["excerpt"])}</p>
			<a class="z23w-btn z23w-btn--gradient zrel-card__cta" href="{esc(r["url"])}" aria-describedby="t-{r["id"]}">View Release Notes</a>
		</div>
		{media}
	</article>
</li>"""


def row(r, labels):
    return f"""<li class="zrel-row" data-rel="{r["id"]}">
	<div class="zrel-row__main">
		<h4 class="zrel-row__title" id="t-{r["id"]}">{esc(r["title"])}</h4>
		<p class="zrel-row__meta"><time datetime="{r["date"]}">{fdate(r["date"])}</time></p>
		{tags(r, labels, "zrel-tags zrel-tags--light")}
	</div>
	<a class="zrel-row__link" href="{esc(r["url"])}" aria-describedby="t-{r["id"]}">View Release Notes{ICON["arrow"]}</a>
</li>"""


def page(data, cats, items):
    header, footer = shell_parts()
    labels = {c["slug"]: c["label"] for c in cats}
    current = [r for r in items if not r["legacy"]]
    legacy = [r for r in items if r["legacy"]]
    years = sorted({r["date"][:4] for r in items}, reverse=True)
    leg_years = sorted({r["date"][:4] for r in legacy}, reverse=True)

    chips = '<button class="zrel-chip" type="button" data-cat="" aria-pressed="true">' + ICON["check"] + '<span>All Releases</span></button>'
    chips += "".join(f'<button class="zrel-chip" type="button" data-cat="{c["slug"]}" aria-pressed="false">{ICON["check"]}<span>{esc(c["label"])}</span></button>' for c in cats)
    year_opts = '<option value="">All Years</option>' + "".join(f'<option value="{y}">{y}</option>' for y in years)

    cards = "\n".join(card(r, labels, i) for i, r in enumerate(current))
    groups = []
    for y in leg_years:
        rows = [r for r in legacy if r["date"][:4] == y]
        n = len(rows)
        groups.append(f"""<section class="zrel-year" data-year="{y}" data-collapsed aria-labelledby="y-{y}">
	<h3 class="zrel-year__head"><button class="zrel-year__btn" type="button" id="y-{y}" aria-expanded="false" aria-controls="yl-{y}" data-year-toggle><span class="zrel-year__name">{y}</span><span class="zrel-year__count" data-year-count data-total="{n}">{n} release note{"s" if n != 1 else ""}</span>{ICON["chev"]}</button></h3>
	<ul class="zrel-rows" id="yl-{y}" hidden>
{chr(10).join(row(r, labels) for r in rows)}
	</ul>
</section>""")

    # Compact client-side record: everything the filters need except body text, which
    # loads from search-index.json on the first search.
    records = [{"id": r["id"], "t": r["title"], "d": r["date"], "c": r["categories"], "v": r["versions"],
                "p": r["products"], "e": r["excerpt"], "l": 1 if r["legacy"] else 0} for r in items]
    newest = current[0]["id"] if current else ""

    title = "Zultys Software Releases | Release Notes & Updates"
    desc = "Browse Zultys software release notes and updates for ZAC, Mobile ZAC, MX systems, AI tools, integrations, reporting, and administration."
    canonical = "https://www.zultys.com/release/"
    ld = {"@context": "https://schema.org", "@type": "CollectionPage", "name": "Zultys Software Releases", "description": desc, "url": canonical,
          "publisher": {"@type": "Organization", "name": "Zultys", "url": "https://www.zultys.com/"},
          "mainEntity": {"@type": "ItemList", "numberOfItems": len(items), "itemListElement": [
              {"@type": "ListItem", "position": i + 1, "item": {"@type": "Article", "headline": r["title"], "url": r["url"], "datePublished": r["date"]}}
              for i, r in enumerate(items)]}}
    zac = data["archived_zac_url"]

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
<script>document.documentElement.classList.add('zrel-js')</script>
<link rel="preconnect" href="https://use.typekit.net" crossorigin>
<!-- Proxima Nova: the same Adobe Fonts kit the Zultys site loads -->
<link rel="stylesheet" href="https://use.typekit.net/gid7nhu.css">
<!-- Shared design system (tokens, type, buttons) and the staging header/footer -->
<link rel="stylesheet" href="/assets/z23w/css/z23w.css">
<link rel="stylesheet" href="/assets/z23w/css/staging-shell.css">
<!-- Blog & News: light header, search field, selects, counts, empty state reused as-is -->
<link rel="stylesheet" href="/assets/news/css/news.css">
<!-- Software Releases only -->
<link rel="stylesheet" href="{A}/css/release.css">
<link rel="preload" as="image" href="{A}/img/{current[0]["image"]["name"]}-1200.webp" fetchpriority="high">
</head>
<body>
<div class="z23w znews zrel" id="zrel-page">
<a class="z23w-skip-link" href="#zrel-content">Skip to main content</a>

<!-- STAGING SHELL: header, light variant (replace with the global Zultys header) -->
{header}
<!-- /STAGING SHELL -->

<main id="zrel-content">
<!-- Module 1: introduction -->
<section class="zrel-intro" aria-labelledby="zrel-title">
	<div class="z23w-container z23w-container--wide">
		<h1 class="zrel-title" id="zrel-title">Zultys Software Releases</h1>
		<p class="zrel-lead">Find the latest Zultys software releases, updates, enhancements, and technical notes. Search by product, version, or category to access the information you need.</p>
	</div>
</section>

<!-- Module 2: search and filters. Works on the full archive (Modules 3 and 4). URL keys:
     ?search= &category= &year= &sort=oldest -->
<section class="zrel-filters" aria-label="Search and filter releases">
	<div class="z23w-container z23w-container--wide">
		<form class="zrel-search znews-search" role="search" action="/release/" data-rel-form>
			<label class="z23w-visually-hidden" for="zrel-q">Search releases</label>
			{ICON["search"]}
			<input id="zrel-q" name="search" type="search" placeholder="Search releases, versions, or keywords..." autocomplete="off" spellcheck="false" data-rel-q>
			<button class="zrel-search__clear" type="button" aria-label="Clear search" hidden data-rel-q-clear>{ICON["x"]}</button>
		</form>
		<div class="zrel-cats" role="group" aria-label="Filter by product category" data-rel-cats>
			<div class="zrel-cats__row">{chips}</div>
		</div>
		<div class="zrel-bar">
			<div class="zrel-selects">
				<div class="znews-select"><label for="zrel-year">Year</label><select id="zrel-year" data-rel-year>{year_opts}</select></div>
				<div class="znews-select"><label for="zrel-sort">Sort</label><select id="zrel-sort" data-rel-sort><option value="newest">Newest First</option><option value="oldest">Oldest First</option></select></div>
			</div>
			<div class="zrel-status">
				<p class="znews-count zrel-count" role="status" aria-live="polite" data-rel-count>Showing {len(items)} releases</p>
				<button class="znews-clear" type="button" hidden data-rel-clear>Clear Filters</button>
			</div>
		</div>
	</div>
</section>

<!-- Module 3: software release listings. All {len(current)} releases are in the HTML; the script
     shows the first as the large featured module and {PER_PAGE} more, then "Load More". -->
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
			<p class="zrel-more__count" data-rel-more-count></p>
		</div>
	</div>
</section>

<!-- Module 4: Other Release Notes, grouped by year (Enhanced Bundles accordion pattern) -->
<section class="zrel-archive" aria-labelledby="zrel-archive-title" data-rel-archive>
	<div class="z23w-container z23w-container--wide">
		<div class="zrel-archive__head">
			<h2 class="zrel-archive__title" id="zrel-archive-title">Other Release Notes</h2>
			<button class="zrel-expand" type="button" data-rel-expand-all>{ICON["expand"]}<span data-rel-expand-label>Expand All</span></button>
		</div>
		<div class="zrel-years" data-rel-years>
{chr(10).join(groups)}
		</div>
		<p class="zrel-archive__none" hidden data-rel-archive-none>No older release notes match these filters.</p>
	</div>
</section>

<!-- Module 5: archived ZAC versions (links to the existing download page; nothing is hosted here) -->
<section class="zrel-zac" aria-labelledby="zrel-zac-title">
	<div class="z23w-container z23w-container--wide">
		<div class="zrel-zac__panel">
			<span class="zrel-zac__icon">{ICON["archive"]}</span>
			<div class="zrel-zac__copy">
				<h2 class="zrel-zac__title" id="zrel-zac-title">Looking for an Earlier ZAC Version?</h2>
				<p>Access archived ZAC versions and related downloads.</p>
			</div>
			<a class="z23w-btn z23w-btn--gradient" href="{esc(zac)}">View ZAC Versions</a>
		</div>
	</div>
</section>
</main>

<!-- STAGING SHELL: footer (replace with the global Zultys footer) -->
{footer}
<!-- /STAGING SHELL -->
</div>
<script type="application/json" id="zrel-data">{json.dumps({"perPage": PER_PAGE, "cats": {c["slug"]: c["label"] for c in cats}, "items": records}, ensure_ascii=False).replace("</", "<\\/")}</script>
<script src="{A}/js/release.js" defer></script>
</body>
</html>
"""


def main():
    data, cats, items = load()
    process_images(items)
    os.makedirs(os.path.join(ROOT, "assets", "release", "data"), exist_ok=True)
    # Search index: release body text (lower-cased), fetched by the page on first search.
    index = {r["id"]: r["body"] for r in items}
    json.dump(index, open(os.path.join(ROOT, "assets", "release", "data", "search-index.json"), "w"), ensure_ascii=False, separators=(",", ":"))
    bn.write("release/index.html", page(data, cats, items))
    counts = {c["slug"]: sum(c["slug"] in r["categories"] for r in items) for c in cats}
    print(len(items), "releases;", counts)


if __name__ == "__main__":
    main()
