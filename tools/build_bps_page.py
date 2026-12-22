#!/usr/bin/env python3
"""Build business-phone-systems/index.html.

Z 23W page design system and modules, with the redesign Partner page's photo header.
Copy is the existing https://www.zultys.com/business-phone-systems/ page, unchanged; the
HaaS option explanations are from https://www.zultys.com/hardware-as-a-service/.
Usage: python3 tools/build_bps_page.py
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_news_pages as bn
from build_uc_page import shell_parts, QUOTE

A = "/assets/business-phone-systems"
esc = bn.esc
CANONICAL = "https://www.zultys.com/business-phone-systems/"
DEMO = "https://zultysredesdev.wpenginepowered.com/request-demo/"
TITLE = "Business Phone Systems | Zultys"
DESC = "Zultys offers a comprehensive business phone solution through its MX series product line."
CHEV = '<svg class="zbps-chev" viewBox="0 0 11.7271 6.70117" fill="none" aria-hidden="true"><path d="M1 1l4.86 4.7L10.73 1" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>'

OPTIONS = [
    ("Standalone HaaS", "", "One primary on-premise appliance or virtual instance deployed via Hardware as a Service."),
    ("HaaS with HaaS Backup", "", "Multiple on-premise appliances or virtual instances to create failover."),
    ("HaaS and Hosted for Multi-Site", "Hybrid Offering", "A mix of HaaS and hosted is deployed across different locations to meet the unique needs of each site."),
    ("HaaS with Hosted Backup", "Hybrid Offering", "On-premise HaaS deployment backed up by a hosted instance for redundancy."),
    ("Hosted with HaaS Backup", "Hybrid Offering", "Primary system in the cloud with an on-premise HaaS system as a backup solution."),
]
VIRTUAL = ('<svg class="zbps-virtual" viewBox="20 -12 200 160" fill="none" stroke="#fff" stroke-width="5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
           '<path d="M78 84H66a27 27 0 0 1-3-53.800A42 42 0 0 1 143 24a33 33 0 0 1 34 60h-15"/>'
           '<rect x="84" y="62" width="72" height="24" rx="6"/><rect x="84" y="92" width="72" height="24" rx="6"/><path d="M98 74h.1M98 104h.1M116 74h26M116 104h26M120 116v18M84 138h72"/></svg>')
HARDWARE = [
    ("MXvirtual", VIRTUAL,
     "Zultys MXvirtual is a fully integrated Unified Communication solution and IP phone system in a VMware-Ready virtual appliance. Innovative, reliable, and scalable, MXvirtual integrates voice, video, data, and mobility to optimize collaboration and communications for businesses of all sizes."),
    ("MX-E", ("mx-e", 1040, "MX-E IP phone system, front view"),
     "MX-E is an enterprise-class all-in-one IP phone system that is designed to accommodate a maximum of 300 users on its standard model, and up to 2000 users on its highest-grade model. MX-E is innovative and reliable and ready for continuous heavy usage by any size corporation, with redundancy for major components such as power supplies, cooling fans, and storage drives."),
    ("MX-SE II", ("mx-se-ii", 1040, "MX-SE II IP phone system, front view"),
     "The MX-SE II is a robust IP phone system that enables high quality VoIP and Unified Communications services for up to 50 users in a smaller office or branch location environment. The MX-SE II IP phone system also may be part of an MXnetwork that seamlessly links up multiple offices into an enterprise-wide Unified Communications system."),
]


def media(m):
    if isinstance(m, str):
        return m
    from PIL import Image
    w, h = Image.open(f"{bn.ROOT}{A}/img/{m[0]}-{m[1]}.webp").size
    return (f'<img src="{A}/img/{m[0]}-520.webp" srcset="{A}/img/{m[0]}-520.webp 520w, {A}/img/{m[0]}-{m[1]}.webp {m[1]}w" '
            f'sizes="(max-width: 767px) 80vw, 330px" width="{w}" height="{h}" alt="{esc(m[2])}" loading="lazy" decoding="async">')


def main():
    header, footer = shell_parts()
    options = "\n".join(
        f'''				<details class="zbps-option" name="zbps-haas"{" open" if i == 0 else ""}>
					<summary><span><strong>{esc(t)}</strong>{f"<em>{esc(k)}</em>" if k else ""}</span>{CHEV}</summary>
					<p>{esc(d)}</p>
				</details>''' for i, (t, k, d) in enumerate(OPTIONS))
    cards = "\n".join(
        f'''			<li class="zbps-card" data-zbps-reveal style="--d:{i * 90}ms">
				<div class="zbps-card__media">{media(m)}</div>
				<div class="zbps-card__body">
					<h3 class="z23w-type-card">{esc(t)}</h3>
					<p>{esc(d)}</p>
				</div>
			</li>''' for i, (t, m, d) in enumerate(HARDWARE))
    ld = {"@context": "https://schema.org", "@type": "WebPage", "name": "Business Phone Systems", "description": DESC, "url": CANONICAL}
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(TITLE)}</title>
<meta name="description" content="{esc(DESC)}">
<meta name="robots" content="noindex, nofollow">
<link rel="canonical" href="{CANONICAL}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Zultys">
<meta property="og:title" content="{esc(TITLE)}">
<meta property="og:description" content="{esc(DESC)}">
<meta property="og:url" content="{CANONICAL}">
<meta property="og:image" content="{bn.OG_FALLBACK}">
<script type="application/ld+json">{json.dumps(ld)}</script>
<link rel="icon" href="/assets/z23w/icons/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://use.typekit.net" crossorigin>
<link rel="stylesheet" href="https://use.typekit.net/gid7nhu.css">
<link rel="preload" as="image" href="{A}/img/hero-2004.webp">
<!-- Shared design system and staging header/footer -->
<link rel="stylesheet" href="/assets/z23w/css/z23w.css">
<link rel="stylesheet" href="/assets/z23w/css/staging-shell.css">
<!-- Business Phone Systems only -->
<link rel="stylesheet" href="{A}/css/bps.css">
</head>
<body>
<div class="z23w zbps" id="zbps-page">
<a class="z23w-skip-link" href="#zbps-content">Skip to main content</a>

<!-- Module 1: photo header, as on the redesign's Partner page -->
<div class="zbps-hero z23w-on-dark">
	<div class="zbps-hero__photo"><img src="{A}/img/hero-2004.webp" width="2004" height="1056" alt="Smiling professional using a mobile phone in a bright office" fetchpriority="high"></div>
	<!-- STAGING SHELL: header, dark variant (replace with the global Zultys header) -->
{header}
	<!-- /STAGING SHELL -->
	<div class="z23w-container zbps-hero__inner">
		<div class="zbps-hero__copy">
			<h1 class="zbps-hero__title">Business Phone Systems</h1>
			<p class="zbps-hero__sub">Flexible Deployment Options to Fit Your Needs</p>
			<p class="zbps-hero__text">Our integrated business phone systems are available as an <span class="zbps-nowrap">on-premise</span>, virtualized, hybrid, or HaaS deployment. All our systems use the same software, so no matter how you choose to implement it for your business, you have the same robust features, ease of use, and a single pane of glass user experience.</p>
			<p class="zbps-actions"><a class="z23w-btn" href="{DEMO}">Request Demo</a> <a class="z23w-btn z23w-btn--outline-dark" href="{QUOTE}">Request Quote</a></p>
		</div>
	</div>
</div>

<main id="zbps-content">
<!-- Module 2: Zultys Cloud Services (the Z 23W blue media card) -->
<section class="zbps-cloud" aria-labelledby="zbps-cloud-title">
	<div class="z23w-container z23w-container--wide">
		<div class="zbps-cloud__card z23w-on-dark" data-zbps-reveal>
			<div class="zbps-cloud__copy">
				<h2 class="z23w-type-section" id="zbps-cloud-title">Zultys Cloud Services</h2>
				<p>For the ultimate in ease and convenience, you can choose a fully hosted and managed Zultys MX system with packages designed for standard business users, premium features for comprehensive Unified Communications capabilities, and Integrated Contact Center packages ideal for customer service, sales, and support organizations.</p>
				<p class="zbps-actions"><a class="z23w-btn z23w-btn--gradient" href="https://www.zultys.com/zultys-cloud-services/">Learn More<span class="z23w-visually-hidden"> about Zultys Cloud Services</span></a></p>
			</div>
			<div class="zbps-cloud__art"><img src="{A}/img/laptop-975.webp" srcset="{A}/img/laptop-560.webp 560w, {A}/img/laptop-975.webp 975w" sizes="(max-width: 899px) 88vw, 600px" width="975" height="561" alt="ZAC on a laptop during a video call" loading="lazy" decoding="async"></div>
		</div>
	</div>
</section>

<!-- Module 3: Hardware as a Service -->
<section class="zbps-haas" aria-labelledby="zbps-haas-title">
	<div class="z23w-container zbps-haas__inner">
		<div class="zbps-haas__copy" data-zbps-reveal>
			<h2 class="z23w-type-section" id="zbps-haas-title">Hardware as a Service</h2>
			<p class="z23w-type-lead z23w-text-blue">A Full-Featured, True Hybrid Unified Communications Solution</p>
			<p>Hardware as a Service (HaaS) is a premise-based deployment that can also be deployed as a true hybrid Unified Communications offering. It emulates the traditional UCaaS delivery model by including business telephone services and predictable per-user, per-month pricing, giving businesses a flexible alternative to large capital expenditures. Designed for flexibility, HaaS supports a variety of deployment options — from fully on-premise setups to hybrid configurations combining on-site and cloud-based systems.</p>
			<p class="zbps-actions"><a class="z23w-btn z23w-btn--gradient" href="https://www.zultys.com/hardware-as-a-service/">Learn More About HaaS</a></p>
		</div>
		<div class="zbps-haas__panel" data-zbps-reveal style="--d:90ms">
			<h3 class="zbps-haas__label">HaaS Deployment Options</h3>
{options}
		</div>
	</div>
</section>

<!-- Module 4: On-Premise Hardware (Z 23W feature cards) -->
<section class="zbps-hardware" aria-labelledby="zbps-hardware-title">
	<div class="zbps-wave" data-zbps-wave aria-hidden="true"></div>
	<button class="z23w-wave-toggle" type="button" data-zbps-wave-toggle aria-label="Pause background animation" hidden></button>
	<div class="z23w-container z23w-container--wide">
		<h2 class="z23w-type-section zbps-center" id="zbps-hardware-title">On-Premise Hardware</h2>
		<ul class="zbps-cards">
{cards}
		</ul>
		<p class="zbps-actions zbps-actions--center"><a class="z23w-btn" href="https://www.zultys.com/on-premise-and-virtual/">Learn More<span class="z23w-visually-hidden"> about on-premise hardware</span></a></p>
	</div>
</section>

<!-- Module 5: closing call to action (shared closing module, this page's own headline) -->
<section class="zbps-cta z23w-on-dark" aria-labelledby="zbps-cta-title">
	<div class="z23w-container z23w-container--wide">
		<div class="zbps-cta__card" data-zbps-reveal>
			<img class="zbps-cta__mark" src="/assets/phones/img/zultys-mark-white.svg" width="116" height="58" alt="" loading="lazy">
			<h2 class="zbps-cta__title" id="zbps-cta-title">Get started with smarter communications today.</h2>
			<p class="zbps-actions zbps-actions--center"><a class="z23w-btn z23w-btn--gradient" href="{DEMO}">Request Demo</a> <a class="z23w-btn z23w-btn--outline-dark" href="{QUOTE}">Request Quote</a></p>
		</div>
	</div>
</section>
</main>

<!-- STAGING SHELL: footer (replace with the global Zultys footer) -->
{footer}
<!-- /STAGING SHELL -->
</div>
<script src="/assets/z23w/js/vendor/zultys-wave.js" defer></script>
<script src="{A}/js/bps.js" defer></script>
</body>
</html>
"""
    bn.write("business-phone-systems/index.html", html)


if __name__ == "__main__":
    main()
