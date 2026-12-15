#!/usr/bin/env python3
"""Build redesigned case study pages: /case-studies/<slug>/index.html

Layout follows a customer-story pattern: full-width photo header (as on the
redesign site's Partner page), a facts strip, a reading column with an
"At a Glance" sidebar, outcome cards, a before/after table, more stories and
a closing call to action.

Content: tools/case-studies.json. Each page's canonical tag is the existing
zultys.com case-study URL, so no duplicate indexable page is created.
Run: python3 tools/build_case_studies.py
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_news_pages as bn
from build_uc_page import shell_parts

HERE, ROOT = bn.HERE, bn.ROOT
A = "/assets/case-studies"
esc = bn.esc
I = bn.I
ICON = {
    "arrow": bn.ICON["arrow"],
    "download": I('<path d="M12 3.800v11.400M7 10.600l5 5 5-5M4.500 19.800h15"/>', "zcs-i"),
    "fax": I('<path d="M7 9V4.500h8l2 2V9"/><rect x="3.600" y="9" width="16.800" height="9" rx="2"/><path d="M7 14h10M7 18v2h10v-2"/>', "zcs-i"),
    "chart": I('<path d="M4.500 4.500v15h15"/><path d="M8 15l3.500-4 3 2.500 4.500-6"/>', "zcs-i"),
    "mobile": I('<rect x="7" y="3" width="10" height="18" rx="2.400"/><path d="M10.600 17.600h2.800"/>', "zcs-i"),
    "savings": I('<circle cx="12" cy="12" r="8.200"/><path d="M14.600 9.300c-.500-.900-1.500-1.400-2.600-1.400-1.500 0-2.600.800-2.600 2s1 1.700 2.600 2.100 2.700 1 2.700 2.200-1.200 2-2.700 2c-1.200 0-2.300-.600-2.800-1.600M12 6.400v1.500M12 16.200v1.400"/>', "zcs-i"),
    "check": I('<path d="M5 12.500l4.300 4.300L19 7"/>', "zcs-i"),
    # same mark as the /bundles comparison table
    "bcheck": ('<svg class="zcs-bcheck" viewBox="0 0 20 20" aria-hidden="true"><circle cx="10" cy="10" r="10" fill="currentColor" opacity=".14"/>'
               '<path d="M5.6 10.4l2.9 2.9 5.9-6.3" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>'),
    "bx": ('<svg class="zcs-bcheck" viewBox="0 0 20 20" aria-hidden="true"><circle cx="10" cy="10" r="10" fill="currentColor" opacity=".14"/>'
           '<path d="M7 7l6 6M13 7l-6 6" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>'),
    "x": I('<path d="M7 7l10 10M17 7L7 17"/>', "zcs-i"),
    "phone": I('<path d="M6.600 4h3l1.500 4-2 1.300a11 11 0 0 0 5.600 5.600l1.300-2 4 1.500v3a2 2 0 0 1-2.200 2A16 16 0 0 1 4.600 6.200 2 2 0 0 1 6.600 4z"/>', "zcs-i"),
}


def big(paths):
    return ('<svg class="zcs-big" viewBox="0 0 64 64" fill="none" stroke="currentColor" stroke-width="2.4" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{paths}</svg>')


BIG = {
    # fax machine with a document feeding out, linked badge
    "fax": big('<path d="M16 27V8h20l6 6v13"/><path d="M36 8v6h6"/><path d="M21 15h9M21 20h15"/>'
               '<rect x="8" y="27" width="40" height="22" rx="4"/><path d="M15 35h14M15 41h9"/><circle cx="39" cy="35" r="1.6"/><circle cx="39" cy="41" r="1.6"/>'
               '<path d="M16 49v6h24v-6"/><circle cx="50" cy="48" r="8"/><path d="M46.500 48l2.400 2.400 4.600-4.800"/>'),
    # dashboard screen with bars and trend line, magnifier badge
    "chart": big('<rect x="6" y="9" width="42" height="31" rx="4"/><path d="M20 48h14M27 40v8"/>'
                 '<path d="M13 33v-6M20 33V22M27 33v-8M34 33V18"/><path d="M12 19l8-5 7 4 9-6"/>'
                 '<circle cx="47" cy="45" r="8"/><path d="M53 51l5 5"/><path d="M43.500 46.500l2.500-3 2 1.600 3-3.600"/>'),
    # phone with a call and a message bubble
    "mobile": big('<rect x="10" y="6" width="26" height="50" rx="5"/><path d="M19 11h8M20 51h6"/>'
                  '<path d="M17.500 24.500c0 6.500 4.500 11 11 11l2-3.500-4-2.500-2 1.500c-2-.800-3.700-2.500-4.500-4.500l1.500-2-2.500-4z"/>'
                  '<path d="M40 14h16a3 3 0 0 1 3 3v11a3 3 0 0 1-3 3h-9l-5 5v-5h-2a3 3 0 0 1-3-3"/><path d="M44 21h8M44 25.500h5"/>'),
    # coin with a downward trend, price tag
    "savings": big('<circle cx="24" cy="26" r="16"/><path d="M29 20.500c-1-1.800-2.900-2.800-5-2.800-3 0-5 1.600-5 3.900s2 3.300 5 4 5.200 1.800 5.200 4.200-2.200 3.900-5.200 3.900c-2.300 0-4.300-1.100-5.300-3M24 15v2.700M24 34.400V37"/>'
                   '<path d="M38 44l6 6 4-4 9 9"/><path d="M51 55h6v-6"/><path d="M8 50h14"/><path d="M8 56h22"/>'),
}


def words(study):
    text = " ".join(" ".join(s["paras"]) for s in study["sections"])
    return len(text.split())


def page(s, more, cta):
    header, footer = shell_parts()
    title = f'{s["customer"]} Case Study | Zultys'
    desc = s["deck"]
    minutes = max(1, round(words(s) / 230))
    facts = "".join(f'<div class="zcs-fact"><dt>{esc(k)}</dt><dd>{esc(v)}</dd></div>' for k, v in s["facts"])
    facts += f'<div class="zcs-fact"><dt>Read Time</dt><dd>{minutes} min</dd></div>'
    profile = "".join(f"<li>{esc(x)}</li>" for x in s["profile"])
    solutions = "".join(f'<li>{ICON["check"]}<span>{esc(x)}</span></li>' for x in s["solutions"])
    body = []
    for sec in s["sections"]:
        sid = bn.slugify(sec["title"])
        paras = "".join(f"<p>{esc(p)}</p>" for p in sec["paras"] if p != sec.get("callout_skip"))
        callout = f'<p class="zcs-callout">{esc(sec["callout"])}</p>' if sec.get("callout") else ""
        body.append(f'<section class="zcs-sec" id="{sid}" aria-labelledby="{sid}-t"><h2 id="{sid}-t">{esc(sec["title"])}</h2>{paras}{callout}</section>')
    q = s.get("quote")
    quote = (f"""<figure class="zcs-quote" data-zcs-reveal>
			<p class="zcs-quote__eyebrow">Customer Testimonial</p>
			<img class="zcs-quote__mark" src="/assets/case-studies/img/quote-mark.svg" width="78" height="60" alt="">
			<blockquote><p>{esc(q["text"])}</p></blockquote>
			<figcaption><span class="zcs-quote__name">{esc(q["name"])}</span><span class="zcs-quote__title">{esc(q["title"])}</span></figcaption>
		</figure>""" if q else "")
    outcomes = "\n".join(f"""			<li class="zcs-outcome" data-zcs-reveal style="--zcs-delay:{i * 70}ms">
				<span class="zcs-outcome__icon">{BIG[ic]}</span>
				<h3>{esc(t)}</h3>
				<p>{esc(d)}</p>
			</li>""" for i, (ic, t, d) in enumerate(s["outcomes"]))
    rows = "\n".join(f"""				<tr>
					<td data-label="Before Zultys"><span class="zcs-mark zcs-mark--before">{ICON["bx"]}</span>{esc(b)}</td>
					<td data-label="With Zultys"><span class="zcs-mark zcs-mark--after">{ICON["bcheck"]}</span>{esc(a)}</td>
				</tr>""" for b, a in s["before_after"])
    stories = "\n".join(f"""			<article class="zcs-story">
				<div class="zcs-story__media">
					<img src="{m["photo"]}-675.webp" srcset="{m["photo"]}-480.webp 480w, {m["photo"]}-675.webp 675w" sizes="(max-width: 700px) 92vw, 560px" width="675" height="450" alt="" loading="lazy" decoding="async">
					<span class="zcs-story__industry">{esc(m["industry"])}</span>
				</div>
				<div class="zcs-story__body">
					<img class="zcs-story__logo" src="{m["logo"]}" alt="{esc(m["logo_alt"])}" loading="lazy" decoding="async">
					<h3><a href="{m["url"]}">{esc(m["headline"])}</a></h3>
					<a class="znews-more" href="{m["url"]}" aria-label="Read case study: {esc(m["name"])}">Read Case Study{ICON["arrow"]}</a>
				</div>
			</article>""" for m in more)
    ld = {"@context": "https://schema.org", "@type": "Article", "headline": s["headline"], "description": desc,
          "image": f'{A}/img/{s["hero"]}-1920.webp', "mainEntityOfPage": s["canonical"],
          "about": {"@type": "Organization", "name": s["customer"]},
          "publisher": {"@type": "Organization", "name": "Zultys", "url": "https://www.zultys.com/"}}
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="robots" content="noindex, nofollow">
<link rel="canonical" href="{s["canonical"]}">
<meta property="og:type" content="article">
<meta property="og:site_name" content="Zultys">
<meta property="og:title" content="{esc(s["headline"])}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{s["canonical"]}">
<meta property="og:image" content="{bn.OG_FALLBACK}">
<script type="application/ld+json">{json.dumps(ld)}</script>
<link rel="icon" href="/assets/z23w/icons/favicon.svg" type="image/svg+xml">
<script>document.documentElement.classList.add('zcs-js')</script>
<link rel="preconnect" href="https://use.typekit.net" crossorigin>
<link rel="stylesheet" href="https://use.typekit.net/gid7nhu.css">
<link rel="preload" as="image" href="{A}/img/{s["hero"]}-1920.webp" imagesrcset="{A}/img/{s["hero"]}-800.webp 800w, {A}/img/{s["hero"]}-1280.webp 1280w, {A}/img/{s["hero"]}-1920.webp 1920w" imagesizes="100vw">
<!-- Shared design system and staging header/footer; news.css for links and labels -->
<link rel="stylesheet" href="/assets/z23w/css/z23w.css">
<link rel="stylesheet" href="/assets/z23w/css/staging-shell.css">
<link rel="stylesheet" href="/assets/news/css/news.css">
<link rel="stylesheet" href="{A}/css/case.css">
</head>
<body>
<div class="z23w znews zcs" id="zcs-page">
<a class="z23w-skip-link" href="#zcs-content">Skip to main content</a>

<div class="zcs-hero">
	<picture class="zcs-hero__photo">
		<img src="{A}/img/{s["hero"]}-1920.webp" srcset="{A}/img/{s["hero"]}-800.webp 800w, {A}/img/{s["hero"]}-1280.webp 1280w, {A}/img/{s["hero"]}-1920.webp 1920w" sizes="100vw" width="1920" height="1281" alt="{esc(s["hero_alt"])}" fetchpriority="high">
	</picture>

	<!-- STAGING SHELL: header, dark variant (replace with the global Zultys header) -->
{header}
	<!-- /STAGING SHELL -->

	<div class="z23w-container z23w-container--wide zcs-hero__inner">
		<nav class="zcs-crumbs" aria-label="Breadcrumb"><ol>
			<li><a href="/content-hub/">Content Hub</a></li>
			<li><a href="/content-hub/#case-studies">Case Studies</a></li>
			<li><span aria-current="page">{esc(s["customer"])}</span></li>
		</ol></nav>
		<p class="zcs-eyebrow"><span class="zcs-pill">Case Study</span><span class="zcs-topic">{esc(s["industry"])}</span></p>
		<h1 class="zcs-title">{esc(s["headline"])}</h1>
		<p class="zcs-deck">{esc(s["deck"])}</p>
	</div>
</div>

<main id="zcs-content">
<div class="z23w-container z23w-container--wide">
	<div class="zcs-facts">
		<dl>{facts}</dl>
	</div>
</div>

<div class="z23w-container z23w-container--wide zcs-layout">
	<article class="zcs-article">
		{"".join(body)}
		{quote}
	</article>
	<aside class="zcs-aside" aria-label="At a glance">
		<div class="zcs-glance">
			<img class="zcs-glance__logo" src="{A}/img/{s["logo"]}.webp" alt="{esc(s["logo_alt"])}" width="320" height="121">
			<h2>At a Glance</h2>
			<ul class="zcs-glance__profile">{profile}</ul>
			<h3>Zultys Solutions Used</h3>
			<ul class="zcs-glance__solutions">{solutions}</ul>
			<a class="z23w-btn z23w-btn--gradient zcs-btn-icon" href="{s["pdf"]}" target="_blank" rel="noopener">{ICON["download"]}Download PDF<span class="z23w-visually-hidden"> of this case study (opens in a new tab)</span></a>
		</div>
	</aside>
</div>

<section class="zcs-band" aria-labelledby="zcs-outcomes-title">
	<div class="z23w-container z23w-container--wide">
		<h2 class="zcs-h2" id="zcs-outcomes-title">The Results</h2>
		<ul class="zcs-outcomes">
{outcomes}
		</ul>
		<div class="zcs-compare" data-zcs-reveal>
			<table>
				<caption class="z23w-visually-hidden">{esc(s["short"])} before and after Zultys</caption>
				<thead><tr><th scope="col">Before Zultys</th><th scope="col"><span class="zcs-with">With <img src="/assets/z23w/icons/zultys-logo-white.svg" width="96" height="18" alt="Zultys"></span></th></tr></thead>
				<tbody>
{rows}
				</tbody>
			</table>
		</div>
	</div>
</section>

<section class="zcs-more" aria-labelledby="zcs-more-title">
	<div class="z23w-container z23w-container--wide">
		<div class="zcs-more__head">
			<h2 class="zcs-h2" id="zcs-more-title">More Customer Stories</h2>
			<a class="znews-more" href="/content-hub/#case-studies">Back to the Content Hub{ICON["arrow"]}</a>
		</div>
		<div class="zcs-stories">
{stories}
		</div>
	</div>
</section>

<section class="zcs-cta-wrap" aria-labelledby="zcs-cta-title">
	<div class="z23w-container z23w-container--wide">
		<div class="zcs-cta z23w-on-dark" data-zcs-reveal>
			<h2 id="zcs-cta-title">{esc(cta["heading"])}</h2>
			<p>{esc(cta["body"])}</p>
			<p class="zcs-cta__actions">
				<a class="z23w-btn z23w-btn--gradient" href="{cta["quote"]}">Get a Quote</a>
				<a class="z23w-btn z23w-btn--outline-dark" href="{cta["demo"]}">Book Demo</a>
			</p>
		</div>
	</div>
</section>
</main>

<!-- STAGING SHELL: footer (replace with the global Zultys footer) -->
{footer}
<!-- /STAGING SHELL -->
</div>
<script src="{A}/js/case.js" defer></script>
</body>
</html>
"""


def main():
    data = json.load(open(os.path.join(HERE, "case-studies.json"), encoding="utf-8"))
    for s in data["studies"]:
        bn.write(f'case-studies/{s["slug"]}/index.html', page(s, data["more_stories"], data["cta"]))
        print(f'case-studies/{s["slug"]}/index.html')


if __name__ == "__main__":
    main()
