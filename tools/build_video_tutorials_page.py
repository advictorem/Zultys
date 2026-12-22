#!/usr/bin/env python3
"""Build video-tutorials/index.html (the redesigned Zultys Video Tutorials page).

Usage: python3 tools/build_video_tutorials_page.py

Content: tools/video-tutorials.json. Images: tools/process_video_images.py (sizes in
tools/video-images.json). The header, announcement and footer are the shared staging
shell (dark header over the hero, as on the Z 23W page), unchanged.

Every card is one VideoTutorialCard (card() below): the thumbnail opens the video in the
lightbox, as on the current site, and the text link goes to the video's own page on
zultys.com. Without JavaScript the thumbnail is an ordinary link to that page.
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_news_pages as bn
from build_uc_page import shell_parts

ROOT = bn.ROOT
A = "/assets/video-tutorials"
esc = bn.esc
SITE = "https://www.zultys.com/videos/"
CANONICAL = "https://www.zultys.com/video-tutorials/"
CTA_CHAPTERS = "View video page with chapters"   # only where the video page lists chapters
CTA_PLAIN = "View video page"

PLAY = ('<svg viewBox="0 0 64 64" aria-hidden="true"><circle cx="32" cy="32" r="32" fill="#fff"/>'
        '<path d="M26.200 20.700v22.600a1.600 1.600 0 0 0 2.450 1.360l17.800-11.300a1.600 1.600 0 0 0 0-2.720l-17.800-11.300a1.600 1.600 0 0 0-2.450 1.360z" fill="#1f6fe0"/></svg>')
PLAY_SMALL = ('<svg viewBox="0 0 40 40" aria-hidden="true"><circle cx="20" cy="20" r="20" fill="currentColor"/>'
              '<path d="M16.400 12.900v14.200a1 1 0 0 0 1.540.850l11.100-7.100a1 1 0 0 0 0-1.700l-11.100-7.100a1 1 0 0 0-1.540.850z" fill="#fff"/></svg>')
X = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.200" stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg>'


def player(v):
    """Vimeo player address, the same one the current page opens in its lightbox."""
    q = "autopause=0&loop=0&muted=0&title=1&portrait=1&byline=1"
    if v.get("h"):
        q += "&h=" + v["h"]
    return f'https://player.vimeo.com/video/{v["vimeo"]}?{q}'


def art(v, meta, sizes, lazy=True):
    (w1, h1), (w2, h2) = meta[v["art"]]
    name = v["art"]
    return (f'<span class="zvid-thumb__art zvid-thumb__art--{v["kind"]}">'
            f'<img src="{A}/img/{name}-{w1}.webp" srcset="{A}/img/{name}-{w1}.webp {w1}w, {A}/img/{name}-{w2}.webp {w2}w" '
            f'sizes="{sizes}" width="{w2}" height="{h2}" alt="{esc(v["alt"])}"{" loading=\"lazy\"" if lazy else ""} decoding="async"></span>')


def card(v, label, meta, featured=False):
    """VideoTutorialCard: thumbnail, category label, title, description, text link."""
    url = SITE + v["slug"] + "/"
    cta = CTA_CHAPTERS if v.get("chapters") else CTA_PLAIN
    sizes = "(max-width: 767px) 80vw, 560px" if featured else "(max-width: 767px) 70vw, (max-width: 1100px) 34vw, 300px"
    desc = f'\n\t\t\t\t\t<p class="zvid-card__desc">{esc(v["desc"])}</p>' if v["desc"] else ""
    tag = "h3"
    cls = "zvid-card zvid-card--featured" if featured else "zvid-card"
    search = esc((v["title"] + " " + v["desc"] + " " + label).lower())
    return f"""				<li class="{cls}" data-zvid-card data-cat="{v["cat"]}" data-search="{search}" data-zvid-reveal>
					<a class="zvid-thumb" href="{url}" data-zvid-play="{esc(player(v))}" data-title="{esc(v["title"])}" aria-label="Play video: {esc(v["title"])}">
						<img class="zvid-thumb__logo" src="/assets/z23w/icons/zultys-logo-white.svg" width="113" height="21" alt="">
						{art(v, meta, sizes, lazy=not featured)}
						<span class="zvid-thumb__play">{PLAY}</span>
					</a>
					<div class="zvid-card__body">
						<p class="zvid-card__label">{esc(label)}</p>
						<{tag} class="zvid-card__title">{esc(v["title"])}</{tag}>{desc}
						<a class="zvid-card__cta" href="{url}">{cta}<span class="z23w-visually-hidden">: {esc(v["title"])}</span></a>
					</div>
				</li>"""


def main():
    d = json.load(open(os.path.join(ROOT, "tools", "video-tutorials.json"), encoding="utf-8"))
    meta = json.load(open(os.path.join(ROOT, "tools", "video-images.json"), encoding="utf-8"))
    header, footer = shell_parts()
    title = "Video Tutorials | Zultys"
    desc = "Zultys video tutorials for ZAC, Mobile ZAC, IP phones and advanced features."
    (hw1, hh1), (hw2, hh2) = meta["hero-headset"]
    (tw1, th1), (tw2, th2) = meta["tips-laptop"]

    for s in d["sections"]:
        for v in s["items"]:
            v["cat"] = s["id"]
    everything = d["featured"]["items"] + [v for s in d["sections"] for v in s["items"]]
    ld = {"@context": "https://schema.org", "@type": "CollectionPage", "name": "Zultys Video Tutorials", "url": CANONICAL,
          "mainEntity": {"@type": "ItemList", "itemListElement": [
              {"@type": "ListItem", "position": i + 1, "name": v["title"], "url": SITE + v["slug"] + "/"} for i, v in enumerate(everything)]}}

    chips = "\n".join(
        f'\t\t\t\t<button class="zvid-chip" type="button" data-zvid-filter="{f["id"]}" aria-pressed="{"true" if f["id"] == "all" else "false"}">{esc(f["label"])}</button>'
        for f in d["filters"])
    featured = "\n".join(card(v, d["featured"]["label"], meta, featured=True) for v in d["featured"]["items"])
    sections = []
    for i, s in enumerate(d["sections"]):
        cards = "\n".join(card(v, s["label"], meta) for v in s["items"])
        sections.append(f"""<!-- Module {i + 3}: {s["heading"]} -->
<section class="zvid-section{" zvid-section--tint" if i % 2 == 0 else ""}" aria-labelledby="zvid-{s["id"]}-title" data-zvid-section>
	<div class="z23w-container z23w-container--wide">
		<h2 class="zvid-h2" id="zvid-{s["id"]}-title">{esc(s["heading"])}</h2>
		<ul class="zvid-grid">
{cards}
		</ul>
	</div>
</section>""")
    tips = "\n".join(
        f'\t\t\t\t<li data-zvid-card data-cat="tips" data-search="{esc((t["n"] + " " + t["title"] + " work smarter tips").lower())}">'
        f'<a class="zvid-tip" href="{t["url"]}"><span class="zvid-tip__play">{PLAY_SMALL}</span>'
        f'<span class="zvid-tip__text"><span class="zvid-tip__n">{esc(t["n"])}</span> {esc(t["title"])}</span></a></li>'
        for t in d["tips"]["items"])
    c = d["cta"]

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="robots" content="noindex, nofollow">
<link rel="canonical" href="{CANONICAL}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Zultys">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{CANONICAL}">
<meta property="og:image" content="{bn.OG_FALLBACK}">
<script type="application/ld+json">{json.dumps(ld)}</script>
<link rel="icon" href="/assets/z23w/icons/favicon.svg" type="image/svg+xml">
<script>document.documentElement.classList.add('zvid-js')</script>
<link rel="preconnect" href="https://use.typekit.net" crossorigin>
<link rel="stylesheet" href="https://use.typekit.net/gid7nhu.css">
<link rel="preload" as="image" href="{A}/img/hero-headset-{hw2}.webp" imagesrcset="{A}/img/hero-headset-{hw1}.webp {hw1}w, {A}/img/hero-headset-{hw2}.webp {hw2}w" imagesizes="(max-width: 899px) 70vw, 520px">
<!-- Shared design system and staging header/footer; news.css for the search field base -->
<link rel="stylesheet" href="/assets/z23w/css/z23w.css">
<link rel="stylesheet" href="/assets/z23w/css/staging-shell.css">
<link rel="stylesheet" href="/assets/news/css/news.css">
<!-- Video Tutorials only -->
<link rel="stylesheet" href="{A}/css/video-tutorials.css">
</head>
<body>
<div class="z23w znews zvid" id="zvid-page">
<a class="z23w-skip-link" href="#zvid-content">Skip to main content</a>

<!-- Module 1: hero -->
<div class="zvid-hero">
	<!-- STAGING SHELL: header, dark variant (replace with the global Zultys header) -->
{header}
	<!-- /STAGING SHELL -->

	<div class="z23w-container z23w-container--wide zvid-hero__inner">
		<div class="zvid-hero__copy">
			<h1 class="zvid-hero__title">{esc(d["hero"]["title"])}</h1>
			<p class="zvid-hero__sub">{esc(d["hero"]["sub"])}</p>
		</div>
		<div class="zvid-hero__media">
			<img src="{A}/img/hero-headset-{hw2}.webp" srcset="{A}/img/hero-headset-{hw1}.webp {hw1}w, {A}/img/hero-headset-{hw2}.webp {hw2}w" sizes="(max-width: 899px) 70vw, 520px" width="{hw2}" height="{hh2}" alt="Man wearing a headset, smiling while he watches a tutorial" fetchpriority="high">
		</div>
	</div>
</div>

<main id="zvid-content">
<!-- Search and filters. They work on every video on the page. URL keys: ?search= &category= -->
<section class="zvid-tools" aria-label="Search and filter video tutorials">
	<div class="z23w-container z23w-container--wide">
		<form class="zvid-search znews-search" role="search" action="/video-tutorials/" data-zvid-form>
			<label class="z23w-visually-hidden" for="zvid-q">Search video tutorials</label>
			{bn.ICON["search"]}
			<input id="zvid-q" name="search" type="search" placeholder="Search video tutorials..." autocomplete="off" spellcheck="false" data-zvid-q>
			<button class="zvid-search__clear" type="button" aria-label="Clear search" hidden data-zvid-q-clear>{X}</button>
		</form>
		<div class="zvid-chips" role="group" aria-label="Filter by category" data-zvid-chips>
{chips}
		</div>
		<div class="zvid-status">
			<p class="z23w-visually-hidden" role="status" aria-live="polite" data-zvid-count></p>
			<button class="zvid-clear" type="button" hidden data-zvid-clear>Clear Filters{X}</button>
		</div>
		<div class="zvid-empty" hidden data-zvid-empty>
			<p class="zvid-empty__title">No video tutorials match your search.</p>
			<p>Try a different word, or clear the search and filters to see every tutorial.</p>
		</div>
	</div>
</section>

<!-- Module 2: featured ZAC and Mobile ZAC tutorials -->
<section class="zvid-section zvid-section--featured" aria-labelledby="zvid-featured-title" data-zvid-section>
	<div class="z23w-container z23w-container--wide">
		<h2 class="zvid-h2" id="zvid-featured-title">{esc(d["featured"]["heading"])}</h2>
		<ul class="zvid-grid zvid-grid--featured">
{featured}
		</ul>
	</div>
</section>

{chr(10).join(sections)}

<!-- Module 6: Work Smarter Tips -->
<section class="zvid-tips" aria-labelledby="zvid-tips-title" data-zvid-section>
	<div class="z23w-container z23w-container--wide zvid-tips__inner">
		<div class="zvid-tips__copy" data-zvid-reveal>
			<h2 class="zvid-h2" id="zvid-tips-title">{esc(d["tips"]["heading"])}</h2>
			<p class="zvid-tips__intro">{esc(d["tips"]["intro"])}</p>
			<ul class="zvid-tips__list">
{tips}
			</ul>
		</div>
		<div class="zvid-tips__media" data-zvid-reveal>
			<svg class="zvid-tips__lines" viewBox="0 0 640 640" fill="none" aria-hidden="true">
				<path d="M-20 470C90 300 250 190 430 170 520 160 600 180 670 220"/>
				<path d="M-20 520C100 350 270 240 450 225 530 218 610 235 670 268"/>
				<path d="M-20 570C110 400 290 292 470 280 545 275 615 290 670 318"/>
				<path d="M40 660C150 500 320 380 500 350 570 340 630 348 670 362"/>
			</svg>
			<img src="{A}/img/tips-laptop-{tw2}.webp" srcset="{A}/img/tips-laptop-{tw1}.webp {tw1}w, {A}/img/tips-laptop-{tw2}.webp {tw2}w" sizes="(max-width: 899px) 70vw, 460px" width="{tw2}" height="{th2}" alt="Woman smiling while working at a laptop" loading="lazy" decoding="async">
		</div>
	</div>
</section>

<!-- Module 7: closing call to action (the redesign's shared closing module) -->
<section class="zvid-cta z23w-on-dark" aria-labelledby="zvid-cta-title">
	<div class="z23w-container z23w-container--wide">
		<div class="zvid-cta__card" data-zvid-reveal>
			<img class="zvid-cta__mark" src="/assets/phones/img/zultys-mark-white.svg" width="116" height="58" alt="" loading="lazy">
			<h2 class="zvid-cta__title" id="zvid-cta-title">{esc(c["heading"])}</h2>
			<p class="zvid-cta__actions">
				<a class="z23w-btn z23w-btn--gradient" href="{c["demo"]["url"]}">{esc(c["demo"]["label"])}</a>
				<a class="z23w-btn z23w-btn--outline-dark" href="{c["expert"]["url"]}">{esc(c["expert"]["label"])}</a>
			</p>
		</div>
	</div>
</section>
</main>

<!-- Video lightbox: the same viewer behaviour as the current page (video opens over the page) -->
<dialog class="zvid-lightbox" aria-label="Video player" data-zvid-lightbox>
	<button class="zvid-lightbox__close" type="button" aria-label="Close video" data-zvid-close>{X}</button>
	<div class="zvid-lightbox__frame" data-zvid-frame></div>
</dialog>

<!-- STAGING SHELL: footer (replace with the global Zultys footer) -->
{footer}
<!-- /STAGING SHELL -->
</div>
<script src="{A}/js/video-tutorials.js" defer></script>
</body>
</html>
"""
    bn.write("video-tutorials/index.html", html)
    n = len(everything)
    print(n, "videos,", sum(1 for v in everything if v.get("chapters")), "with chapters,", sum(1 for v in everything if not v["desc"]), "without a description")


if __name__ == "__main__":
    main()
