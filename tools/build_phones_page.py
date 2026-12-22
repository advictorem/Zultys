#!/usr/bin/env python3
"""Build phones-and-accessories/index.html (the Zultys phone library).

Usage: python3 tools/build_phones_page.py

Copy and links come from tools/phones.json, images from tools/process_phone_images.py.
The page shell (light header, footer, fonts, tokens) is the Blog & News one, unchanged.
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_news_pages as bn

A = "/assets/phones"
esc = bn.esc


def phone_card(p, i):
    n = p["image"]
    if p.get("accessory"):
        action = f'<p class="zpha-card__compat">{esc(p["compatibility"])}</p>'
        label = '\n\t\t\t\t<p class="zpha-card__type">Accessory</p>'
    else:
        action = f'<a class="z23w-btn z23w-btn--gradient zpha-card__cta" href="{esc(p["url"])}">Learn More<span class="z23w-visually-hidden"> about the {esc(p["name"])}</span></a>'
        label = ""
    load = 'fetchpriority="high"' if i < 3 else 'loading="lazy"'
    return f"""			<li class="zpha-card" data-zpha-reveal style="--i:{i % 3}">{label}
				<div class="zpha-card__media"><img src="{A}/img/{n}-1060.webp" srcset="{A}/img/{n}-530.webp 530w, {A}/img/{n}-1060.webp 1060w" sizes="(max-width: 767px) 86vw, (max-width: 1100px) 44vw, 380px" width="1060" height="800" alt="{esc(p["alt"])}" {load} decoding="async"></div>
				<h2 class="zpha-card__name">{esc(p["name"])}</h2>
				<p class="zpha-card__text">{esc(p["description"]).replace("Wi-Fi", '<span class="zpha-nb">Wi-Fi</span>')}</p>
				{action}
			</li>"""


def main():
    d = json.load(open(os.path.join(bn.ROOT, "tools", "phones.json"), encoding="utf-8"))
    c = d["cta"]
    title = "Zultys Phones & Accessories | Integrated IP Phone Suite"
    desc = "Explore the Zultys Integrated IP Phone Suite. Compare business IP phones and accessories designed for flexible, productive communications."
    canonical = "https://www.zultys.com/phones-and-accessories/"
    ld = {"@context": "https://schema.org", "@type": "CollectionPage", "name": "Zultys Phones & Accessories", "description": desc, "url": canonical,
          "mainEntity": {"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": p["name"]} for i, p in enumerate(d["products"])]}}
    body = f"""<!-- Module 1: introduction -->
<section class="zpha-intro" aria-labelledby="zpha-title">
	<div class="z23w-container z23w-container--wide">
		<h1 class="zpha-title" id="zpha-title">{esc(d["heading"])}</h1>
		<p class="zpha-lead">{esc(d["intro"])}</p>
	</div>
</section>

<!-- Modules 2 and 3: five phones and one accessory (no button, compatibility note instead) -->
<section class="zpha-library" aria-label="Phones and accessories">
	<!-- Animated dotted wave between the intro and the phones: the Z 23W page's phone-suite wave (vendor/zultys-wave.js) -->
	<div class="zpha-wave" data-zpha-wave aria-hidden="true"></div>
	<button class="z23w-wave-toggle zpha-wave-toggle" type="button" data-zpha-wave-toggle aria-label="Pause background animation" hidden></button>
	<div class="z23w-container z23w-container--wide">
		<ul class="zpha-grid">
{chr(10).join(phone_card(p, i) for i, p in enumerate(d["products"]))}
		</ul>
	</div>
</section>

<!-- Module 4: the ZAC page's "right for you" module with this page's headline -->
<section class="zpha-cta z23w-on-dark" aria-labelledby="zpha-cta-title">
	<div class="z23w-container z23w-container--wide">
		<div class="zpha-cta__card" data-zpha-reveal>
			<img class="zpha-cta__mark" src="{A}/img/zultys-mark-white.svg" width="116" height="58" alt="" loading="lazy">
			<h2 class="zpha-cta__title" id="zpha-cta-title">{esc(c["heading"])}</h2>
			<p class="zpha-cta__actions">
				<a class="z23w-btn z23w-btn--gradient" href="{c["demo"]["url"]}">{esc(c["demo"]["label"])}</a>
				<a class="z23w-btn z23w-btn--outline-dark" href="{c["expert"]["url"]}">{esc(c["expert"]["label"])}</a>
			</p>
		</div>
	</div>
</section>"""
    h = bn.page(title, desc, canonical, body, jsonld=ld, page_class="zpha")
    css = '<link rel="stylesheet" href="/assets/news/css/news.css">'
    js = '<script src="/assets/news/js/news.js" defer></script>'
    assert css in h and js in h
    h = h.replace("<!-- Blog & News only -->", "<!-- Blog & News: light header and base styles reused as-is -->")
    h = h.replace(css, css + f'\n<!-- Phones & Accessories only -->\n<link rel="stylesheet" href="{A}/css/phones.css">')
    h = h.replace(js, js + f'\n<script src="/assets/z23w/js/vendor/zultys-wave.js" defer></script>\n<script src="{A}/js/phones.js" defer></script>')
    bn.write("phones-and-accessories/index.html", h)
    print(len(d["products"]), "products")


if __name__ == "__main__":
    main()
