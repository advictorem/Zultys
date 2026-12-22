#!/usr/bin/env python3
"""Build video-tutorials/index.html (the redesigned Zultys Video Tutorials page).

Usage: python3 tools/build_video_tutorials_page.py

Content: tools/video-tutorials.json. Images: tools/process_video_images.py (sizes in
tools/video-images.json). The header, announcement and footer are the shared staging
shell (dark header over the hero, as on the Z 23W page), unchanged.

Every card is one VideoTutorialCard (card() below): the thumbnail opens the video in the
lightbox, as on the current site, and the text link goes to the video's own page,
videos/<slug>/ (built here too, from tools/video-pages.json). Without JavaScript the
thumbnail is an ordinary link to that page.
"""
import json, os, re, sys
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
ROW = 3   # every section shows one row of three; the rest wait for "Load More Videos"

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


def card(v, label, meta, featured=False, extra=False, lightbox=True):
    """VideoTutorialCard: thumbnail, category label, title, description, text link.
    On the library page the thumbnail opens the lightbox; as a related video it goes to the page."""
    url = f'/videos/{v["slug"]}/'
    cta = CTA_CHAPTERS if v.get("chapters") else CTA_PLAIN
    sizes = "(max-width: 767px) 80vw, 560px" if featured else "(max-width: 767px) 70vw, (max-width: 1100px) 34vw, 300px"
    desc = f'\n\t\t\t\t\t<p class="zvid-card__desc">{esc(v["desc"])}</p>' if v["desc"] else ""
    tag = "h3"
    cls = "zvid-card zvid-card--featured" if featured else "zvid-card"
    play = f' data-zvid-play="{esc(player(v))}"' if lightbox else ""
    more = " data-zvid-extra" if extra else ""   # beyond the section's first row; shown by "Load More Videos"
    return f"""				<li class="{cls}"{more} data-zvid-reveal>
					<a class="zvid-thumb" href="{url}"{play} data-title="{esc(v["title"])}" aria-label="{"Play video" if lightbox else "Watch"}: {esc(v["title"])}">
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

STAMP = re.compile(r"^<p>(?:(?:\d+[:\-]\d+ – \d+:\d+ – .+)|(?:.+ starts @ \d+:\d+))</p>$", re.I)


def prose(blocks):
    """The page's own copy. Runs of chapter lines are set as one compact list (same words)."""
    marks = [i for i, b in enumerate(blocks) if STAMP.match(b)]
    if not marks:
        out = list(blocks)
    else:
        # one list from the first chapter line to the last (a note between them stays in place)
        first, last = marks[0], marks[-1]
        items = "".join(f"<li>{b[3:-4]}</li>" for b in blocks[first:last + 1] if b.startswith("<p>"))
        out = blocks[:first] + [f'<ul class="zvid-chapters">{items}</ul>'] + blocks[last + 1:]
    return "\n\t\t\t".join(out)


def related(v, page, everything):
    """The existing page's Related Videos, kept in order where the video is in this library;
    topped up to three from the same section, then the rest."""
    by = {x["slug"]: x for x in everything}
    picks = [by[s] for s in page["related"] if s in by and s != v["slug"]]
    pool = [x for x in everything if x["group"] == v["group"]] + everything
    for x in pool:
        if len(picks) >= 3:
            break
        if x is not v and x not in picks:
            picks.append(x)
    return picks[:3]


def watch(v, page, everything, meta):
    """videos/<slug>/index.html: the white article template with the video first and the
    title under it."""
    canonical = SITE + v["slug"] + "/"
    title = v["title"]
    copy = prose(page["body"])
    download = (f'\n\t\t\t<p class="zvid-watch__download"><a class="z23w-btn z23w-btn--outline-light" href="{page["download"]}">Download the Video</a></p>'
                if page["download"] else "")
    cards = "\n".join(card(x, x["label"], meta, lightbox=False) for x in related(v, page, everything))
    if v.get("mp4"):   # Work Smarter Tips are hosted files on zultys.com, played natively as on the old page
        screen = (f'<video src="{v["mp4"]}" poster="{A}/img/{v["poster"]}.webp" controls controlslist="nodownload" preload="metadata" playsinline aria-label="{esc(title)}"></video>')
    else:
        screen = (f'<iframe src="{esc(player(v))}" title="{esc(title)}" allow="autoplay; fullscreen; picture-in-picture; clipboard-write" allowfullscreen></iframe>')
    share = bn.share({"canonical": canonical, "title": title})
    main = f"""
<article class="znews-article zvid-watch">
	<div class="z23w-container zvid-watch__wrap">
		<nav class="znews-crumbs" aria-label="Breadcrumb">
			<ol>
				<li><a href="{bn.SITE}/">Home</a></li>
				<li><a href="/video-tutorials/">Video Tutorials</a></li>
				<li aria-current="page">{esc(title)}</li>
			</ol>
		</nav>
		<div class="zvid-watch__player">
			{screen}
		</div>
		<header class="zvid-watch__head">
			<p class="znews-label">{esc(v["label"])}</p>
			<h1 class="znews-article__title zvid-watch__title">{esc(title)}</h1>
		</header>
		<div class="znews-prose zvid-watch__prose">
			{copy}{download}
		</div>
		{share}
		<p class="znews-back"><a href="/video-tutorials/">{bn.ICON["back"]}Back to Video Tutorials</a></p>
	</div>
</article>

<section class="zvid-section zvid-section--tint zvid-related" aria-labelledby="zvid-related-title">
	<div class="z23w-container z23w-container--wide">
		<h2 class="zvid-h2" id="zvid-related-title">Related Videos</h2>
		<ul class="zvid-grid">
{cards}
		</ul>
	</div>
</section>
"""
    ld = {"@context": "https://schema.org", "@type": "WebPage", "name": title, "url": canonical}
    desc = v["desc"] or f"{title}: a Zultys video tutorial."
    h = bn.page(f"{title} | Zultys", desc, canonical, main, jsonld=ld, page_class="znews--detail zvid")
    css = '<link rel="stylesheet" href="/assets/news/css/news.css">'
    js = '<script src="/assets/news/js/news.js" defer></script>'
    assert css in h and js in h
    h = h.replace("<!-- Blog & News only -->", "<!-- Blog & News: light header and article styles reused as-is -->")
    h = h.replace(css, css + f'\n<!-- Video Tutorials only -->\n<link rel="stylesheet" href="{A}/css/video-tutorials.css">')
    h = h.replace(js, js + f'\n<script src="{A}/js/video-tutorials.js" defer></script>')
    bn.write(f'videos/{v["slug"]}/index.html', h)


def main():
    d = json.load(open(os.path.join(ROOT, "tools", "video-tutorials.json"), encoding="utf-8"))
    meta = json.load(open(os.path.join(ROOT, "tools", "video-images.json"), encoding="utf-8"))
    header, footer = shell_parts()
    title = "Video Tutorials | Zultys"
    desc = "Zultys video tutorials for ZAC, Mobile ZAC, IP phones and advanced features."
    (hw1, hh1), (hw2, hh2) = meta["hero-headset"]
    (tw1, th1), (tw2, th2) = meta["tips-laptop"]

    for v in d["featured"]["items"]:
        v["label"], v["group"] = d["featured"]["label"], "featured"
    for s in d["sections"]:
        for v in s["items"]:
            v["cat"], v["label"], v["group"] = s["id"], s["label"], s["id"]
    everything = d["featured"]["items"] + [v for s in d["sections"] for v in s["items"]]
    ld = {"@context": "https://schema.org", "@type": "CollectionPage", "name": "Zultys Video Tutorials", "url": CANONICAL,
          "mainEntity": {"@type": "ItemList", "itemListElement": [
              {"@type": "ListItem", "position": i + 1, "name": v["title"], "url": SITE + v["slug"] + "/"} for i, v in enumerate(everything)]}}

    featured = "\n".join(card(v, d["featured"]["label"], meta, featured=True) for v in d["featured"]["items"])
    sections = []
    for i, s in enumerate(d["sections"]):
        limit = s.get("limit", ROW)
        cards = "\n".join(card(v, s["label"], meta, extra=bool(limit) and n >= limit) for n, v in enumerate(s["items"]))
        more = (f"""
		<p class="zvid-more" data-zvid-more-wrap>
			<button class="z23w-btn z23w-btn--outline-light zvid-more__btn" type="button" data-zvid-more>Load More Videos</button>
		</p>""" if limit and len(s["items"]) > limit else "")
        sections.append(f"""<!-- Module {i + 3}: {s["heading"]} -->
<section class="zvid-section{" zvid-section--tint" if i % 2 == 0 else ""}" aria-labelledby="zvid-{s["id"]}-title">
	<div class="z23w-container z23w-container--wide">
		<h2 class="zvid-h2" id="zvid-{s["id"]}-title">{esc(s["heading"])}</h2>
		<ul class="zvid-grid">
{cards}
		</ul>{more}
	</div>
</section>""")
    tips = "\n".join(
        f'\t\t\t\t<li>'
        f'<a class="zvid-tip" href="/videos/{t["slug"]}/"><span class="zvid-tip__play">{PLAY_SMALL}</span>'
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
<!-- Shared design system and staging header/footer; news.css for links and labels -->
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
<!-- Module 2: featured ZAC and Mobile ZAC tutorials -->
<section class="zvid-section zvid-section--featured" aria-labelledby="zvid-featured-title">
	<div class="z23w-container z23w-container--wide">
		<h2 class="zvid-h2" id="zvid-featured-title">{esc(d["featured"]["heading"])}</h2>
		<ul class="zvid-grid zvid-grid--featured">
{featured}
		</ul>
	</div>
</section>

{chr(10).join(sections)}

<!-- Module 6: Work Smarter Tips -->
<section class="zvid-tips" aria-labelledby="zvid-tips-title">
	<!-- Animated dotted wave behind the module: the Z 23W page's wave (vendor/zultys-wave.js) -->
	<div class="zvid-wave" data-zvid-wave aria-hidden="true"></div>
	<button class="z23w-wave-toggle zvid-wave-toggle" type="button" data-zvid-wave-toggle aria-label="Pause background animation" hidden></button>
	<div class="z23w-container z23w-container--wide zvid-tips__inner">
		<div class="zvid-tips__copy" data-zvid-reveal>
			<h2 class="zvid-h2" id="zvid-tips-title">{esc(d["tips"]["heading"])}</h2>
			<p class="zvid-tips__intro">{esc(d["tips"]["intro"])}</p>
			<ul class="zvid-tips__list">
{tips}
			</ul>
		</div>
		<div class="zvid-tips__media" data-zvid-reveal>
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
<script src="/assets/z23w/js/vendor/zultys-wave.js" defer></script>
<script src="{A}/js/video-tutorials.js" defer></script>
</body>
</html>
"""
    bn.write("video-tutorials/index.html", html)
    for t in d["tips"]["items"]:
        t["label"], t["group"] = "Work Smarter Tip", "tips"
    library = everything + d["tips"]["items"]
    pages = json.load(open(os.path.join(ROOT, "tools", "video-pages.json"), encoding="utf-8"))
    for v in library:
        watch(v, pages[v["slug"]], library, meta)
    n = len(everything)
    print(n, "videos,", sum(1 for v in everything if v.get("chapters")), "with chapters,", sum(1 for v in everything if not v["desc"]), "without a description")


if __name__ == "__main__":
    main()
