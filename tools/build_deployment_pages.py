#!/usr/bin/env python3
"""Build zultys-cloud-services/index.html and on-premise-and-virtual/index.html.

Cloud Services follows the Z 23W page (gradient hero with the product hanging below it,
highlights, media card, cards). On-Premise and Virtual uses the Business Phone Systems photo
header and a comparison table styled like the User Bundles table. Copy is the existing
zultys.com pages (the on-premise hero paragraph is the edited version supplied).
Usage: python3 tools/build_deployment_pages.py
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_news_pages as bn
from build_uc_page import shell_parts, QUOTE

A = "/assets/deployment"
esc = bn.esc
DEMO = "https://zultysredesdev.wpenginepowered.com/request-demo/"
CHECK = ('<span class="zdep-yes"><svg viewBox="0 0 20 20" aria-hidden="true"><circle cx="10" cy="10" r="10" fill="currentColor" opacity=".14"/>'
         '<path d="M5.6 10.4l2.9 2.9 5.9-6.3" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>'
         '<span class="z23w-visually-hidden">Yes</span></span>')


def icon(paths):
    return f'<svg class="z23w-highlight__icon" viewBox="0 0 32 32" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{paths}</svg>'


WHY = [
    ("Enterprise Capabilities", "Enterprise-class communication tools and features", '<rect x="5" y="4" width="13" height="24" rx="2"/><path d="M18 12h7a2 2 0 0 1 2 2v14H18M9.500 10h4M9.500 15h4M9.500 20h4M22 18h1M22 23h1"/>'),
    ("Easily Scalable", "Add phones and services as your business grows, supports over 10,000 users", '<path d="M5 27h22M9 27V17M16 27V11M23 27V5"/>'),
    ("Cost Saving", "There is no large upfront hardware investment required", '<circle cx="16" cy="16" r="11.500"/><path d="M19.600 12.300c-.700-1.200-2-1.900-3.600-1.900-2.100 0-3.600 1.100-3.600 2.700s1.400 2.400 3.600 2.900 3.800 1.300 3.800 3-1.600 2.800-3.800 2.800c-1.700 0-3.100-.800-3.900-2.200M16 8v2.400M16 21.800V24"/>'),
    ("Reliable", "Multiple redundant data centers operating 24/7/365 for system protection", '<path d="M16 3.500l10 3.800v7.900c0 6-4 10.600-10 13.300-6-2.700-10-7.300-10-13.300V7.300z"/><path d="M11.500 16l3.200 3.200 5.800-6.200"/>'),
    ("Business Continuity", "Continuous operation even if your power is out or internet connection is down", '<path d="M26.500 16a10.500 10.500 0 1 1-3.100-7.400"/><path d="M27 5v5.500h-5.500M16 10v6.300l4 2.400"/>'),
]
# Shortened descriptions (requested 22 Dec); the originals are on zultys.com/zultys-cloud-services/
STRATEGY = [
    ('Initial Cost Savings', 'No large upfront investment in an office communications system.'),
    ('Ongoing Cost Savings', 'Pay per employee for only what you use. Add or remove features as your needs change.'),
    ('Mobility', 'MX Mobile puts call control, office directory, IM, Presence, and Visual Voicemail on your smart phone.'),
    ('Work Anywhere', 'Work from home, remote offices, or on the road, just as if you were in the office.'),
    ('Presence and IM', 'See availability at a glance and exchange secure instant messages with colleagues.'),
    ('Enterprise Capabilities', 'UC with an integrated contact center, without infrastructure investments.'),
    ('Scalability', 'Easily add phones and services, up to 10,000, as your business grows.'),
    ('Multiple Location Connectivity', 'Tie multiple locations together, mixing premise-based and cloud systems.'),
    ('Easy Set-up and Admin', 'Be up and running quickly, with simple administration for users, monitoring, and changes.'),
    ('Reliability', 'Multiple redundant data centers, supervised and maintained 24/7/365.'),
]
POINT_ICONS = {'Initial Cost Savings': '<circle cx="16" cy="16" r="11.500"/><path d="M19.600 12.300c-.700-1.200-2-1.900-3.600-1.900-2.100 0-3.600 1.100-3.600 2.700s1.400 2.400 3.600 2.900 3.800 1.300 3.800 3-1.600 2.800-3.800 2.800c-1.700 0-3.100-.800-3.900-2.200M16 8v2.400M16 21.800V24"/>', 'Ongoing Cost Savings': '<path d="M4.500 5v22.500H27"/><path d="M9 11l5.500 5.500 4-3.500 7 7.500"/><path d="M25.500 15v5.500H20"/>', 'Mobility': '<rect x="9.500" y="3.500" width="13" height="25" rx="3"/><path d="M14 24.500h4"/><path d="M13.500 8.500h5"/>', 'Work Anywhere': '<path d="M16 28.500s9-7.800 9-15a9 9 0 0 0-18 0c0 7.200 9 15 9 15z"/><circle cx="16" cy="13.500" r="3.500"/>', 'Presence and IM': '<path d="M5 7.500a3 3 0 0 1 3-3h16a3 3 0 0 1 3 3v11a3 3 0 0 1-3 3h-9l-6 5.500v-5.500H8a3 3 0 0 1-3-3z"/><circle cx="16" cy="13" r="3"/>', 'Enterprise Capabilities': '<rect x="5" y="4" width="13" height="24" rx="2"/><path d="M18 12h7a2 2 0 0 1 2 2v14H18M9.500 10h4M9.500 15h4M9.500 20h4M22 18h1M22 23h1"/>', 'Scalability': '<path d="M5 27h22M9 27V19M16 27V13M23 27V7"/><path d="M19.500 7H23v3.500"/>', 'Multiple Location Connectivity': '<circle cx="16" cy="7" r="3.500"/><circle cx="6.500" cy="24" r="3.500"/><circle cx="25.500" cy="24" r="3.500"/><path d="M14.300 10l-6 11M17.700 10l6 11M10 24h12"/>', 'Easy Set-up and Admin': '<path d="M5 9h13M24 9h3M5 16h4M15 16h12M5 23h11M22 23h5"/><circle cx="21" cy="9" r="3"/><circle cx="12" cy="16" r="3"/><circle cx="19" cy="23" r="3"/>', 'Reliability': '<path d="M16 3.500l10 3.800v7.900c0 6-4 10.600-10 13.300-6-2.700-10-7.300-10-13.300V7.300z"/><path d="M11.500 16l3.200 3.200 5.800-6.200"/>'}
# Deployment models graphic, redrawn with the Unified Communications page's line icons and the
# brand blues: on-premise, cloud and hybrid around one continuous cycle.
def _node(x, y, icon, label):
    return (f'<g transform="translate({x} {y})"><circle r="47" fill="#fff" filter="url(#zdep-m-s)"/><circle r="47" stroke="url(#zdep-m-g)" stroke-width="3"/>'
            f'<g transform="translate(-24 -24) scale(2)" stroke="#2a73cb" stroke-width="1.500" stroke-linecap="round" stroke-linejoin="round">{icon}</g>'
            f'<text y="78" text-anchor="middle" fill="#000640" stroke="#fff" stroke-width="7" stroke-linejoin="round" paint-order="stroke" font-size="17" font-weight="700" letter-spacing="-.3">{label}</text></g>')


MODELS = ('<svg viewBox="0 0 420 440" fill="none" role="img" aria-label="The MX Series deployment models: on-premise, cloud and hybrid">'
          '<defs><linearGradient id="zdep-m-g" x1="0" y1="1" x2="1" y2="0"><stop offset="0" stop-color="#99c7eb"/><stop offset="1" stop-color="#b3afe0"/></linearGradient>'
          '<linearGradient id="zdep-m-a" x1="0" y1="1" x2="1" y2="0"><stop offset="0" stop-color="#2a73cb"/><stop offset=".6" stop-color="#99c7eb"/><stop offset="1" stop-color="#a5d8b0"/></linearGradient>'
          '<filter id="zdep-m-s" x="-40%" y="-40%" width="180%" height="180%"><feDropShadow dx="0" dy="5" stdDeviation="7" flood-color="#000640" flood-opacity=".16"/></filter></defs>'
          # the cycle arrow turns slowly counter-clockwise behind the three fixed nodes
          '<g class="zdep-models__ring"><path d="M80 200A130 130 0 1 0 165.500 77.800" stroke="url(#zdep-m-a)" stroke-width="15" stroke-linecap="round"/>'
          '<path d="M157.300 55.300L134.500 88.500 174.300 96.200z" fill="#2a73cb" stroke="#2a73cb" stroke-width="6" stroke-linejoin="round"/></g>'
          + _node(80, 200, '<rect x="3.500" y="4" width="17" height="6.500" rx="1.600"/><rect x="3.500" y="13.500" width="17" height="6.500" rx="1.600"/><path d="M7 7.250h.01M7 16.750h.01M10.500 7.250h6M10.500 16.750h6"/>', "On-Premise")
          + _node(340, 200, '<path d="M7.200 18.500a4.200 4.200 0 0 1-.600-8.360 5.600 5.600 0 0 1 10.900 1.100 3.650 3.650 0 0 1-.300 7.260z"/>', "Cloud")
          + _node(210, 330, '<path d="M6.600 11.500a3.300 3.300 0 0 1-.400-6.570 4.400 4.400 0 0 1 8.560.870 2.870 2.870 0 0 1-.240 5.700z"/><rect x="9" y="15" width="12" height="5.500" rx="1.400"/><path d="M12 17.750h.01M15 17.750h3.400M6 11.500v4.200a2 2 0 0 0 2 2h1"/>', "Hybrid")
          + '</svg>')
COLS = ["MX-E/MX-E+/MX-E++", "MX-SE II", "MX Virtual"]
ROWS = [
    ("User Capacity", "300/1000/2000 Users", "50 Users", "40,000+ Users"),
    ("Free SIP trunk support", "Yes", "Yes", "Yes"),
    ("Maximum SIP trunks (can also be split with Analog+PCM)", "300/1000/2000", "30", "1000"),
    ("Number of available extension slots can accommodate the following: Single T1/PRI/E1, Dual T1/PRI/E1, FXO 8, FXO 4, FXS 8, FXS 4", "3", "1*", "Full Utilization Via Gateway"),
    ("Complete IP phone system functionality", "Yes", "Yes", "Yes"),
    ("Hard-disk mirroring", "RAID-1", "RAID-1", "Yes"),
    ("Redundancy and Disaster Recovery", "Yes", "Yes", "Yes"),
    ("Multiple Languages & Dialects", "26", "26", "26"),
    ("Support for Windows, Apple and Linux operating systems", "Yes", "Yes", "Yes"),
    ("Integrated Voice Mail", "1000 Hours", "100 Hours", "1000 Hours"),
    ("Fax Server: Termination Origination & Storage", "Yes", "Yes", "Yes"),
    ("ZAC Unified Communications Client", "Yes", "Yes", "Yes"),
    ("Presence Instant Messaging & Chat", "Yes", "Yes", "Yes"),
    ("MXconnect™ (use with any phone) and Softphone", "Yes", "Yes", "Yes"),
    ("Least-Cost Call Routing", "Yes", "Yes", "Yes"),
    ("Find Me / Follow Me & Simultaneous Ring", "17 Destinations", "17 Destinations", "17 Destinations"),
    ("Call Recording – Automatic and On Demand", "Yes", "Yes", "Yes"),
    ("Mobile ZAC Unified Communications option for mobile phones", "Yes", "Yes", "Yes"),
    ("Integrated Contact Center/Contact Center support", "Yes", "Yes", "Yes"),
    ("Multiple ACDs Hunt Groups and Operator Groups", "100/256/400", "12", "256"),
    ("Support for SIP & CSTA", "Yes", "Yes", "Yes"),
    ("MXconference™ integrated audio conferencing feature", "Yes", "Yes", "Yes"),
    ("Archiving – Call Recording / Voice Mail / IM / Fax", "Yes", "Yes", "Yes"),
    ("Multiple Automated Attendants", "100/256/400", "12", "128"),
    ("MX Report Call Detail Reports and Call Attached Data", "Yes", "Yes", "Yes"),
    ("Paging Groups", "100/256/300", "12", "256"),
]


def devices(cls, eager=False, name="devices"):
    """The supplied device trio (desk phone, ZAC on a laptop, Mobile ZAC). name="devices-cta" is
    the blue card's picture: laptop and mobile only, Contact Center Log and call screens."""
    load = ' fetchpriority="high"' if eager else ' loading="lazy" decoding="async"'
    h, alt = (1179, "ZAC Contact Center Log on a laptop and a Mobile ZAC call on a phone") if name == "devices-cta" else (972, "Zultys ZIP 49GA desk phone, ZAC on a laptop and Mobile ZAC on a phone")
    return f"""		<div class="zdep-devices {cls}"><img src="{A}/img/{name}-1800.webp" srcset="{A}/img/{name}-900.webp 900w, {A}/img/{name}-1800.webp 1800w" sizes="(max-width: 899px) 92vw, 800px" width="1800" height="{h}" alt="{alt}"{load}></div>"""


RING = ('<svg class="zdep-ring" viewBox="0 0 200 200" fill="none" aria-hidden="true"><defs><linearGradient id="zdep-ring-g" x1="0" y1="1" x2="1" y2="0">'
        '<stop offset="0" stop-color="#99c7eb"/><stop offset="1" stop-color="#9fdcab"/></linearGradient></defs>'
        # clockwise arrow: a 318 degree arc that starts at about one o'clock and ends in an arrowhead
        '<path d="M133.300 9.800A96 96 0 1 1 81.700 5.800" stroke="url(#zdep-ring-g)" stroke-width="6" stroke-linecap="round"/>'
        '<path d="M70.500 -3.500L84.500 5.400 71.500 15.600" stroke="#99c7eb" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/></svg>')


def packages(with_devices=True):
    art = ("\n" + devices("zdep-devices--card", name="devices-cta")) if with_devices else ""
    mod = " zdep-packages--devices" if with_devices else ""
    return _packages().replace("{ART}", art).replace("{MOD}", mod)


def _packages():
    return f"""<!-- User packages (the Z 23W blue card) -->
<section class="zdep-packages{{MOD}}" aria-labelledby="zdep-packages-title">
	<div class="z23w-container z23w-container--wide">
		<div class="zdep-packages__card z23w-on-dark" data-zbps-reveal>
			<div>
				<h2 class="z23w-type-section" id="zdep-packages-title">Find The User Package That’s Right For Your Business</h2>
				<p>We have multiple options to choose from depending on the features you want. Mix and match packages to deploy a system perfectly tailored for your needs.</p>
			</div>
			<a class="z23w-btn z23w-btn--gradient" href="/bundles/">See User Packages</a>{{ART}}
		</div>
	</div>
</section>"""


def closing():
    return f"""<!-- Closing call to action (shared closing module) -->
<section class="zbps-cta z23w-on-dark" aria-labelledby="zbps-cta-title">
	<div class="z23w-container z23w-container--wide">
		<div class="zbps-cta__card" data-zbps-reveal>
			<img class="zbps-cta__mark" src="/assets/phones/img/zultys-mark-white.svg" width="116" height="58" alt="" loading="lazy">
			<h2 class="zbps-cta__title" id="zbps-cta-title">Get started with smarter communications today.</h2>
			<p class="zbps-actions zbps-actions--center"><a class="z23w-btn z23w-btn--gradient" href="{DEMO}">Request Demo</a> <a class="z23w-btn z23w-btn--outline-dark" href="{QUOTE}">Request Quote</a></p>
		</div>
	</div>
</section>"""


def shell(title, desc, canonical, hero, main, preload=""):
    header, footer = shell_parts()
    ld = {"@context": "https://schema.org", "@type": "WebPage", "name": title.split(" | ")[0], "description": desc, "url": canonical}
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="robots" content="noindex, nofollow">
<link rel="canonical" href="{canonical}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Zultys">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{bn.OG_FALLBACK}">
<script type="application/ld+json">{json.dumps(ld)}</script>
<link rel="icon" href="/assets/z23w/icons/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://use.typekit.net" crossorigin>
<link rel="stylesheet" href="https://use.typekit.net/gid7nhu.css">{preload}
<!-- Shared design system and staging header/footer -->
<link rel="stylesheet" href="/assets/z23w/css/z23w.css">
<link rel="stylesheet" href="/assets/z23w/css/staging-shell.css">
<!-- Shared with Business Phone Systems (photo header, closing module), then these two pages -->
<link rel="stylesheet" href="/assets/business-phone-systems/css/bps.css">
<link rel="stylesheet" href="{A}/css/deployment.css">
</head>
<body>
<div class="z23w zbps zdep" id="zbps-page">
<a class="z23w-skip-link" href="#zdep-content">Skip to main content</a>

{hero.replace("{header}", header)}

<main id="zdep-content">
{main}
</main>

<!-- STAGING SHELL: footer (replace with the global Zultys footer) -->
{footer}
<!-- /STAGING SHELL -->
</div>
<script src="/assets/z23w/js/vendor/zultys-wave.js" defer></script>
<script src="/assets/business-phone-systems/js/bps.js" defer></script>
</body>
</html>
"""


def cloud():
    why = "\n".join(f'\t\t\t<article class="z23w-highlight" data-zbps-reveal style="--d:{i * 70}ms">{icon(p)}<h3 class="z23w-type-card">{esc(t)}</h3><p>{esc(d)}</p></article>' for i, (t, d, p) in enumerate(WHY))
    strategy = "\n".join(f'\t\t\t<li class="zdep-point" data-zbps-reveal style="--d:{(i % 5) * 60}ms"><svg class="zdep-point__icon" viewBox="0 0 32 32" fill="none" stroke="currentColor" stroke-width="1.500" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{POINT_ICONS[t]}</svg><h3>{esc(t)}</h3><p>{esc(d)}</p></li>' for i, (t, d) in enumerate(STRATEGY))
    hero = f"""<!-- Module 1: Z 23W gradient hero; the devices hang below it -->
<div class="z23w-hero zdep-cloud-hero">
	<!-- STAGING SHELL: header, dark variant (replace with the global Zultys header) -->
{{header}}
	<!-- /STAGING SHELL -->
	<div class="z23w-container z23w-hero__inner">
		<div class="z23w-hero__copy">
			<h1 class="z23w-type-hero">Zultys Cloud Services</h1>
			<p class="z23w-type-card z23w-hero__subtitle">The power of cloud business communications in one seamless solution.</p>
			<p class="z23w-hero__body">A secure, reliable, and scalable enterprise-class communication solution, without the enterprise-class cost.</p>
			<div class="z23w-hero__actions"><a class="z23w-btn z23w-btn--gradient" href="{DEMO}">Request Demo</a></div>
		</div>
{devices("zdep-devices--hero", eager=True)}
	</div>
</div>"""
    main = f"""<!-- Module 2: why hosted (Z 23W highlights) -->
<section class="z23w-highlights zdep-why" aria-labelledby="zdep-why-title">
	<div class="z23w-container z23w-container--wide">
		<h2 class="z23w-type-section zbps-center" id="zdep-why-title">Why So Many Businesses Are Choosing Hosted Communications</h2>
		<div class="z23w-highlights__grid zdep-why__grid">
{why}
		</div>
	</div>
</section>

<!-- Module 3: connected 24/7/365 -->
<section class="zdep-split" aria-labelledby="zdep-connected-title">
	<div class="z23w-container zdep-split__inner">
		<div data-zbps-reveal>
			<h2 class="z23w-type-section" id="zdep-connected-title">Keep Your Business Connected 24/7/365</h2>
			<p>With a Zultys Cloud Service solution, your communications system resides in a server located in a remote, state-of-the-art data center, and you access it through the internet. Servers are fully redundant with failover protection, backed up by multiple data centers, and are supervised around the clock.</p>
			<p>With Cloud Services, you can be up and running very quickly because there is no on-site installation or infrastructure needed. Ongoing administration is simple with the MX Admin interface that enables user management, monitoring, and the ability for you to make changes to your service at any time.</p>
		</div>
		<div class="zdep-portrait" data-zbps-reveal style="--d:90ms"><img src="{A}/img/connected.webp" width="1100" height="1100" alt="Hands typing on a laptop keyboard" loading="lazy" decoding="async">{RING}</div>
	</div>
</section>

{packages(with_devices=True)}

<!-- Module 5: unified communications strategy -->
<section class="zdep-strategy" aria-labelledby="zdep-strategy-title">
	<div class="z23w-container z23w-container--wide">
		<div class="z23w-section-head">
			<h2 class="z23w-type-section" id="zdep-strategy-title">A Unified Communications Strategy for Your Business Environment</h2>
			<p class="z23w-type-lead z23w-text-blue">Whether you have 10 employees or 10,000, a single location or 100 offices, Zultys Cloud Services (ZCS) can be designed to fit your needs and won’t increase demands on your IT staff.</p>
		</div>
		<ul class="zdep-points">
{strategy}
		</ul>
	</div>
</section>

<!-- Module 6: reliability -->
<section class="zdep-split zdep-split--flip zdep-reliability" aria-labelledby="zdep-reliability-title">
	<div class="zbps-wave" data-zbps-wave aria-hidden="true"></div>
	<button class="z23w-wave-toggle" type="button" data-zbps-wave-toggle aria-label="Pause background animation" hidden></button>
	<div class="z23w-container zdep-split__inner">
		<div class="zdep-portrait" data-zbps-reveal><img src="{A}/img/reliability.webp" width="1100" height="1100" alt="Smiling professional holding a phone and a laptop outside an office building" loading="lazy" decoding="async"></div>
		<div data-zbps-reveal style="--d:90ms">
			<h2 class="z23w-type-section" id="zdep-reliability-title">Delivering 99.999 Reliability</h2>
			<p class="z23w-type-lead">We give you the peace of mind of knowing your communications system is reliable, secure, and fully operational whenever you need it.</p>
		</div>
	</div>
</section>

<!-- Module 7: designed to fit you (photo above the text), local support with the quote card -->
<section class="zdep-fit" aria-label="Designed to fit you">
	<div class="z23w-container z23w-container--wide zdep-fit__grid">
		<article class="zdep-fit__story" data-zbps-reveal>
			<div class="zdep-fit__photo"><img src="{A}/img/data-center-1400.webp" srcset="{A}/img/data-center-800.webp 800w, {A}/img/data-center-1400.webp 1400w" sizes="(max-width: 899px) 92vw, 600px" width="1400" height="910" alt="Rows of drives with green status lights in a data center rack" loading="lazy" decoding="async"></div>
			<div class="zdep-fit__text">
				<h2 class="z23w-type-card">The Infinite Possibilities of the Cloud, Designed to Fit You</h2>
				<p class="zdep-fit__lead">One size doesn’t fit all. The right phone system lets you focus on running your business, not on your communications.</p>
				<p>It gives you the tools to boost productivity, grow profitability, and improve customer support and engagement. Zultys Cloud Solutions draw on more than a decade of delivering enterprise-class communications to organizations of every size across the United States. Our fully redundant data centers are supervised around the clock, keeping you connected and your teams’ work moving. We have the system and the experience to help you communicate smarter.</p>
			</div>
		</article>
		<div class="zdep-fit__side">
			<article class="zdep-fit__text" data-zbps-reveal style="--d:90ms">
				<h2 class="z23w-type-card">Support That Makes A Lasting Impact</h2>
				<p class="zdep-fit__lead">With Zultys, you are supported by your local certified Agent or Partner reseller, and not just some voice on the phone.</p>
				<p>From system design to training your personnel, adding additional users, billing questions, and general ongoing support and maintenance, your local Zultys contact is there for you.</p>
			</article>
			<figure class="zdep-quote" data-zbps-reveal style="--d:140ms">
				<blockquote>
					<svg class="zdep-quote__mark" viewBox="0 0 77.944 60.4428" fill="none" aria-hidden="true"><path d="M1.500 38.194C1.500 51.252 10.264 58.943 19.923 58.943C28.687 58.943 36.200 51.431 36.200 42.308C36.200 33.544 29.939 27.642 22.427 27.642C20.638 27.642 19.029 27.999 18.313 28.178C20.102 21.739 27.614 14.048 33.338 11.186L21.891 1.885C9.370 10.828 1.500 23.528 1.500 38.194ZM41.744 38.194C41.744 51.252 50.509 58.943 60.167 58.943C68.932 58.943 76.444 51.431 76.444 42.308C76.444 33.544 70.363 27.642 62.672 27.642C60.883 27.642 59.273 27.999 58.558 28.178C60.525 21.739 67.859 14.048 73.582 11.186L62.135 1.885C49.614 10.828 41.744 23.528 41.744 38.194Z" stroke="#fff" stroke-width="3"/></svg>
					<p>I want to personally thank each one of you who has been helping with our customer's transition and all the other changes you have made on our behalf. Your hard work and willingness to help us have meant so much. I am literally in tears and want to say THANK YOU!”</p>
				</blockquote>
				<!-- generic telephone mark (not the partner's own logo) -->
				<p class="zdep-quote__by"><svg viewBox="0 0 48 48" fill="none" aria-hidden="true"><circle cx="24" cy="24" r="22" stroke="#fff" stroke-width="2.500"/><path d="M19.300 13.200l2.400 5.400a1.600 1.600 0 0 1-.400 1.800l-2 1.800c1.500 3 3.800 5.300 6.800 6.800l1.800-2a1.600 1.600 0 0 1 1.800-.400l5.400 2.400a1.600 1.600 0 0 1 .900 1.800 6.200 6.200 0 0 1-6.100 4.900c-9.100 0-16.500-7.400-16.500-16.500a6.200 6.200 0 0 1 4.900-6.100 1.600 1.600 0 0 1 1.800.900z" fill="#fff"/></svg><span>Zultys Partner, Northeast Texas Business Telecommunications Provider</span></p>
			</figure>
		</div>
	</div>
</section>

{closing()}"""
    bn.write("zultys-cloud-services/index.html", shell(
        "Zultys Cloud Services | Zultys", "The power of cloud business communications in one seamless solution.",
        "https://www.zultys.com/zultys-cloud-services/", hero, main))


def onprem():
    def cell(v):
        return f"<td>{CHECK if v == 'Yes' else esc(v)}</td>"
    rows = "\n".join(f'\t\t\t\t\t<tr><th scope="row">{esc(r[0])}</th>{"".join(cell(v) for v in r[1:])}</tr>' for r in ROWS)
    hero = f"""<!-- Module 1: photo header, same as Business Phone Systems -->
<div class="zbps-hero zdep-prem-hero z23w-on-dark">
	<div class="zbps-hero__photo"><img src="{A}/img/onprem-hero-2400.webp" width="2400" height="1266" alt="IT professional working on a laptop in a server room" fetchpriority="high"></div>
	<!-- STAGING SHELL: header, dark variant (replace with the global Zultys header) -->
{{header}}
	<!-- /STAGING SHELL -->
	<div class="z23w-container zbps-hero__inner">
		<div class="zbps-hero__copy">
			<h1 class="zbps-hero__title">On-Premise and Virtual</h1>
			<p class="zbps-hero__sub">Flexibility of Deployment</p>
			<p class="zbps-hero__text">Our systems can be deployed as a premise-based, virtualized, hosted, or hybrid solution. Only with Zultys does the system software work the same across any deployment type allowing users to seamlessly handle all types of customer communications in one easy-to-use platform.</p>
			<p class="zbps-actions"><a class="z23w-btn" href="{DEMO}">Request Demo</a> <a class="z23w-btn z23w-btn--outline-dark" href="{QUOTE}">Request Quote</a></p>
		</div>
	</div>
</div>"""
    main = f"""<!-- Module 2: manage your phone system your way -->
<section class="zdep-split zdep-manage" aria-labelledby="zdep-manage-title">
	<div class="z23w-container zdep-split__inner">
		<div data-zbps-reveal>
			<h2 class="z23w-type-section" id="zdep-manage-title">Manage Your Phone System Your Way</h2>
			<p>The Zultys family of advanced Open Standards SIP-based IP phone systems offers businesses of all sizes a feature-rich, energy-efficient path to IP telephony and Unified Communications. Our on-premise and virtual solutions do more in one system than any other IP phone system on the market! The MX-E and MX-SE II premise-based IP phone systems include a SIP gateway right out of the box. Zultys MX Virtual is a fully integrated Unified Communication solution and IP phone system in a VMware-Ready virtual appliance.</p>
		</div>
		<div class="zdep-hardware" data-zbps-reveal style="--d:90ms">
			<img src="/assets/business-phone-systems/img/mx-e-1040.webp" srcset="/assets/business-phone-systems/img/mx-e-520.webp 520w, /assets/business-phone-systems/img/mx-e-1040.webp 1040w" sizes="(max-width: 899px) 76vw, 440px" width="1040" height="289" alt="MX-E IP phone system, front view" loading="lazy" decoding="async">
			<img src="/assets/business-phone-systems/img/mx-se-ii-1040.webp" srcset="/assets/business-phone-systems/img/mx-se-ii-520.webp 520w, /assets/business-phone-systems/img/mx-se-ii-1040.webp 1040w" sizes="(max-width: 899px) 76vw, 440px" width="1040" height="197" alt="MX-SE II IP phone system, front view" loading="lazy" decoding="async">
		</div>
	</div>
</section>

{packages()}

<!-- Module 4: feature rich advanced IP phone system -->
<section class="zdep-split zdep-split--flip zdep-rich" aria-labelledby="zdep-rich-title">
	<div class="z23w-container zdep-split__inner">
		<div class="zdep-models" data-zbps-reveal>{MODELS}</div>
		<div data-zbps-reveal style="--d:90ms">
			<h2 class="z23w-type-section" id="zdep-rich-title">Feature Rich Advanced IP Phone System</h2>
			<p>The MX Series of IP phone systems deliver enterprise class IP telephony services that support high quality VoIP and Unified Communications services. Each MX system comes with built-in SIP trunk support and a complete Unified Communications system.</p>
			<p>The MX-E is available in three different models; the base MX-E model supports 300 users, while the MX-E+ can support up to 1000 users, and the MX-E++ is designed to accommodate businesses with up to 2000 users on a single appliance. Meanwhile, the MX-SE II IP phone system was designed for small or medium businesses or to house employees of a smaller branch office of a multi-location enterprise with up to 50 users.</p>
			<p>Cloud-based MX Virtual offers businesses the flexibility to choose the size and resource allocation of the VMware-certified server hosting their phone systems. MX Virtual can scale anywhere between a small instance with just a handful of users and an enterprise-class instance that supports 40,000 users or more.</p>
			<p class="zbps-actions"><a class="z23w-btn z23w-btn--gradient" href="https://www.zultys.com/wp-content/uploads/2024/05/96-35311-Zultys-MX-Series-Brochure-2.pdf" target="_blank" rel="noopener">Learn More<span class="z23w-visually-hidden"> (MX Series brochure, PDF, opens in a new tab)</span></a></p>
		</div>
	</div>
</section>

<!-- Module 5: comparison chart, styled like the User Bundles table -->
<section class="zdep-compare" aria-labelledby="zdep-compare-title">
	<div class="zbps-wave" data-zbps-wave aria-hidden="true"></div>
	<button class="z23w-wave-toggle" type="button" data-zbps-wave-toggle aria-label="Pause background animation" hidden></button>
	<div class="z23w-container">
		<h2 class="z23w-visually-hidden" id="zdep-compare-title">MX Series feature comparison</h2>
		<div class="zdep-table-wrap" tabindex="0" role="region" aria-labelledby="zdep-compare-title">
			<table class="zdep-table">
				<thead><tr><th scope="col" class="zdep-th-feature">Available Features</th>{"".join(f'<th scope="col">{esc(c)}</th>' for c in COLS)}</tr></thead>
				<tbody>
{rows}
				</tbody>
			</table>
		</div>
		<p class="zdep-notes"><span>*</span>MX-SE II does not support Dual T1/PRI/E1 interface cards</p>
	</div>
</section>

{closing()}"""
    bn.write("on-premise-and-virtual/index.html", shell(
        "On-Premise and Virtual | Zultys", "Zultys systems can be deployed as a premise-based, virtualized, hosted, or hybrid solution.",
        "https://www.zultys.com/on-premise-and-virtual/", hero, main,
        preload=f'\n<link rel="preload" as="image" href="{A}/img/onprem-hero-2400.webp">'))


if __name__ == "__main__":
    cloud()
    onprem()
