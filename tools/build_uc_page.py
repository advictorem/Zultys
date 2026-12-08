#!/usr/bin/env python3
"""Build unified-communications/index.html (the Zultys Unified Communications page).

Usage: python3 tools/build_uc_page.py

- Copy follows "Unified Communications Page Outline-FINAL.pdf" with the two
  approved changes: the current UC brochure from the official flyer library
  and SIX locations in the Princeton Orthopaedic Associates case study.
- Header and footer come from the Z 23W template's staging shell (dark
  variant, unchanged apart from the Get a Quote link).
- Module 4's layers and their positions come from
  assets/unified-communications/img/layers/layers.json (tools/make_uc_layers.py).
"""
import html
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
A = "/assets/unified-communications"

# Verified destinations (all return 200; see the integration doc)
DEMO = "https://www.zultys.com/request-demo/"
CONTACT = "https://www.zultys.com/contact-us/"
QUOTE = "https://zultysredesdev.wpenginepowered.com/get-a-quote/"
BROCHURE = "https://www.zultys.com/wp-content/uploads/2026/11/96-35111-Zultys-Unified-Communication-Brochure-w45W.pdf"
HAAS = "https://www.zultys.com/hardware-as-a-service/"
AI = "https://www.zultys.com/zultys-ai-receptionist/"
CASE_STUDY = "https://www.zultys.com/case-studies/princeton-orthopaedic-associates/"
ZAC = "https://www.zultys.com/zac-and-mobile-zac"
ICC = "https://www.zultys.com/integrated-contact-center"

TITLE = "Unified Communications Platform | Zultys"
DESCRIPTION = ("One unified communications platform for business calling and texting, team chat, conferencing, "
               "Integrated Contact Center and AI tools, with cloud, on-premise, virtualized or hybrid deployment.")

# Line icons: 24px grid, blue stroke, same treatment as the Z 23W Feature Highlights icons.
ICONS = {
    "cloud": '<path d="M7.2 18.5a4.2 4.2 0 0 1-.6-8.36 5.6 5.6 0 0 1 10.9 1.1 3.65 3.65 0 0 1-.3 7.26z"/>',
    "server": '<rect x="3.5" y="4" width="17" height="6.5" rx="1.6"/><rect x="3.5" y="13.5" width="17" height="6.5" rx="1.6"/><path d="M7 7.25h.01M7 16.75h.01M10.5 7.25h6M10.5 16.75h6"/>',
    "layers": '<path d="M12 3.5l8.5 4.6L12 12.7 3.5 8.1z"/><path d="M3.5 12.1l8.5 4.6 8.5-4.6M3.5 16l8.5 4.6 8.5-4.6"/>',
    "hybrid": '<path d="M6.6 11.5a3.3 3.3 0 0 1-.4-6.57 4.4 4.4 0 0 1 8.56.87 2.87 2.87 0 0 1-.24 5.7z"/><rect x="9" y="15" width="12" height="5.5" rx="1.4"/><path d="M12 17.75h.01M15 17.75h3.4M6 11.5v4.2a2 2 0 0 0 2 2h1"/>',
    "calltext": '<path d="M9.2 13.9c1.5 1.9 3.3 3.3 5.4 4.2l1.7-1.7a1 1 0 0 1 1-.25l3 .95a1 1 0 0 1 .7.95v2.2a1 1 0 0 1-1.1 1C11.7 20.7 4.3 13.3 3.75 5.1a1 1 0 0 1 1-1.1h2.2a1 1 0 0 1 .95.7l.95 3a1 1 0 0 1-.25 1z"/><path d="M13 3.5h7.5v5.3H16l-2 1.9V8.8h-1z"/>',
    "video": '<rect x="2.8" y="6.2" width="12.8" height="11.6" rx="2.2"/><path d="M15.6 10.4l5.6-3v9.2l-5.6-3z"/>',
    "headset": '<path d="M4.5 13.5V12a7.5 7.5 0 0 1 15 0v1.5"/><rect x="3.2" y="13" width="3.6" height="5.6" rx="1.4"/><rect x="17.2" y="13" width="3.6" height="5.6" rx="1.4"/><path d="M19 18.6v.6a2.6 2.6 0 0 1-2.6 2.6h-2.9"/>',
    "mobile": '<rect x="6.6" y="2.6" width="10.8" height="18.8" rx="2.4"/><path d="M10.6 5.3h2.8M11.2 18.5h1.6"/>',
    "sparkles": '<path d="M10 4.5l1.55 4.2a2 2 0 0 0 1.2 1.2l4.2 1.55-4.2 1.55a2 2 0 0 0-1.2 1.2L10 18.4l-1.55-4.2a2 2 0 0 0-1.2-1.2l-4.2-1.55 4.2-1.55a2 2 0 0 0 1.2-1.2z"/><path d="M18.5 3.2v3.6M16.7 5h3.6M19 16.6v3M17.5 18.1h3"/>',
    "chat": '<path d="M3.4 6.2a2 2 0 0 1 2-2h8.4a2 2 0 0 1 2 2v5a2 2 0 0 1-2 2H9.3L6 16.1v-2.9h-.6a2 2 0 0 1-2-2z"/><path d="M18.6 9h.1a2 2 0 0 1 2 2v4.6a2 2 0 0 1-2 2H18V20l-3-2.4h-3.5"/>',
    "voicemail": '<circle cx="6.6" cy="12" r="3.6"/><circle cx="17.4" cy="12" r="3.6"/><path d="M6.6 15.6h10.8"/>',
    "deskphone": '<rect x="8.2" y="4.6" width="12.6" height="15" rx="1.8"/><path d="M5.6 4.4h.2A1.8 1.8 0 0 1 7.6 6.2v11.4a1.8 1.8 0 0 1-1.8 1.8h-.2A1.8 1.8 0 0 1 3.8 17.6V6.200a1.8 1.8 0 0 1 1.8-1.8z"/><path d="M11.4 8h6.200M11.6 12h.01M14.5 12h.01M17.4 12h.01M11.6 15.2h.01M14.5 15.2h.01M17.4 15.2h.01"/>',
    "fax": '<path d="M7 9V3.8h10V9"/><rect x="3.2" y="9" width="17.6" height="8" rx="1.8"/><path d="M7 14.2h10v6H7zM17.300 12h.01"/>',
    "arrow": '<path d="M4.500 12h14.500M13.200 6.200l5.800 5.800-5.800 5.800"/>',
}

DEPLOY = [("cloud", "Cloud / Hosted"), ("server", "On-Premise"),
          ("layers", "Virtualized"), ("hybrid", "Hybrid / Hardware as a Service")]

STATS = [("99.9999%", "Cloud Uptime"), ("10+ Years", "Without a Full Cloud Outage"),
         ("100%", "U.S.-Based, Award-Winning Support")]

FEATURES = [
    ("calltext", "Business Calling &amp; Texting", "Make and receive business calls on any device and send texts."),
    ("video", "Conferencing", "Host audio and video meetings with screen and file sharing."),
    ("headset", "Integrated Contact Center", "Easily route customer calls and monitor queues in real time."),
    ("mobile", "Mobile ZAC", "Take your calls and messages on the go with iOS or Android."),
    ("sparkles", "AI Productivity Tools", "AI Receptionist, closed captions, sentiment analysis, and more."),
    ("chat", "Team Chat &amp; Presence", "See who’s available and start one-on-one or group chat/calls."),
    ("voicemail", "Visual Voicemail &amp; Call Recording", "Get voicemail alerts, read transcripts, and replay recorded calls."),
    ("deskphone", "IP Phone Suite", "Mix and match Zultys IP phones featuring integrated ZAC."),
    ("fax", "Built-In Fax with ZAC", "Schedule, send, and receive secure faxes. Mailbox view keeps track."),
]

AI_POINTS = [
    ("Prioritize Caller Intent", "AI Auto Attendant routes calls to the appropriate person or department, reducing frustration."),
    ("Empower Reps", "Support teams with real-time captions and transcripts, sentiment analysis, and customer-specific information."),
    ("Learn from Calls", "Use centralized call logs and semantic searches to uncover actionable insights."),
    ("24/7 AI Receptionist", "Use natural language to answer questions, route calls, filter spam, and connect with supported CRM workflows."),
    ("Integrations Without Limits", "Connect Zultys-enhanced capabilities with supported integrations and AI APIs, including Microsoft Teams, Zapier, and others."),
]

CARDS = [
    ("card-zac", (640, 425), (1200, 798), "ZAC", "ZAC running on a laptop, showing the call log and contact list",
     "ZAC (Zultys Advanced Communicator) lets your team collaborate from anywhere, and on any device. Integrated tools give them everything they need for calling, texting, team chat, conferencing, integrated fax, and more.",
     "Explore ZAC", ZAC),
    ("card-mobile-zac", (640, 504), (1200, 946), "Mobile ZAC", "Mobile ZAC chat on an Android phone and an iPhone",
     "Take your business number and the full power of ZAC with you. Call, text, chat, and join conferences right from your iPhone or Android device. Your customers won’t see a personal number, what could be more professional.",
     "Explore Mobile ZAC", ZAC),
    ("card-contact-center", (640, 407), (1200, 763), "Integrated Contact Center", "The Contact Center log in ZAC on a laptop",
     "Handle every customer conversation with your own built-in contact center tools, including queues, routing, and real-time reporting. Everything is fully integrated into ZAC; letting agents and teams work from one interface.",
     "Explore Contact Center", ICC),
]

# Module 4 arrangements.
# Landscape: the supplied artwork's own arrangement (layers.json), used on
# tablets where the showcase runs full width.
# Portrait: used beside the feature list on desktop and on phones, where the
# showcase is taller than it is wide. Elements that overlap in the artwork
# move together as a group so their overlaps stay exactly as supplied:
# each group is scaled and placed as a whole (scale, left %, top % of stage).
PORTRAIT_HEIGHT = 1.34  # stage height as a multiple of its width
GROUPS = {
    "window": (["presence", "desktop", "chat", "sparkles"], 1.19, 2, 2.5),
    "phone": (["recording", "transcription", "call", "phone"], 1.62, 1.5, 49.5),
    "voicemail": (["voicemail"], 1.9, 63, 66),
    "fax": (["fax"], 1.9, 81, 66.5),
}
# Entrance order (brief 7C): desktop, phone, presence, notifications, icons, sparkles
ORDER = ["desktop", "phone", "presence", "recording", "transcription", "call", "chat", "voicemail", "fax", "sparkles"]


ZAC_ICON = f'<img class="zuc-card__app" src="{A}/img/zac-app-icon-160.webp" width="160" height="160" alt="" loading="lazy" decoding="async">'


def icon(name, cls="zuc-icon"):
    return (f'<svg class="{cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONS[name]}</svg>')


def shell_parts():
    tpl = open(os.path.join(HERE, "z23w-page.template.html"), encoding="utf-8").read()
    blocks = re.findall(r"<!-- STAGING SHELL:[^>]*-->\n(.*?)\n\s*<!-- /STAGING SHELL -->", tpl, re.S)
    if len(blocks) != 2:
        raise SystemExit("Expected a header and a footer staging-shell block in the Z 23W template")
    header, footer = blocks
    if 'href="#z23w-quote"' not in header:
        raise SystemExit("Header no longer contains the Get a Quote anchor")
    return header.replace('href="#z23w-quote"', f'href="{QUOTE}"'), footer


def portrait(meta):
    """Portrait position (left %, top %, width %) for every layer."""
    sw, sh = meta["stage"]["width"], meta["stage"]["height"]
    by = {l["name"]: l for l in meta["layers"]}
    out = {}
    for names, scale, left, top in GROUPS.values():
        gx = min(by[n]["left"] for n in names)
        gy = min(by[n]["top"] for n in names)
        for n in names:
            l = by[n]
            y = (l["top"] - gy) / 100 * sh / sw * scale  # in stage widths
            out[n] = (round(left + (l["left"] - gx) * scale, 3),
                      round(top + y / PORTRAIT_HEIGHT * 100, 3),
                      round(l["w"] * scale, 3))
    return out


def stage():
    meta = json.load(open(os.path.join(ROOT, "assets/unified-communications/img/layers/layers.json")))
    pos = portrait(meta)
    assert set(pos) == set(ORDER) == {l["name"] for l in meta["layers"]}
    # Paint order is the file order (desktop lowest); the delay index follows ORDER.
    out = []
    for l in meta["layers"]:
        m = pos[l["name"]]
        out.append(
            f'<img class="zuc-layer zuc-layer--{l["name"]}" src="{A}/img/layers/{l["name"]}.webp" width="{l["width"]}" height="{l["height"]}" '
            f'alt="" loading="lazy" decoding="async" style="--l:{l["left"]}%;--t:{l["top"]}%;--w:{l["w"]}%;'
            f'--pl:{m[0]}%;--pt:{m[1]}%;--pw:{m[2]}%;--i:{ORDER.index(l["name"])}">')
    ratio = f'{meta["stage"]["width"]} / {meta["stage"]["height"]}'
    return "\n\t\t\t\t\t".join(out), ratio


def build():
    header, footer = shell_parts()
    layers, ratio = stage()
    deploy = "\n".join(
        f'\t\t\t\t<li class="zuc-deploy__item" data-zuc-reveal style="--d:{i * 90}ms">{icon(k)}<span>{t}</span></li>'
        for i, (k, t) in enumerate(DEPLOY))
    stats = "\n".join(
        f'\t\t\t<div class="zuc-stat" data-zuc-reveal style="--d:{i * 110}ms"><dt>{label}</dt><dd>{num}</dd></div>'
        for i, (num, label) in enumerate(STATS))
    features = "\n".join(
        f'\t\t\t\t\t<li class="zuc-feature">{icon(k)}<div><h3>{t}</h3><p>{d}</p></div></li>' for k, t, d in FEATURES)
    ai = "\n".join(
        f'\t\t\t<li class="zuc-ai__item" data-zuc-reveal style="--d:{i * 80}ms"><img class="zuc-ai__icon" src="{A}/img/ai-sparkle.svg" width="21" height="21" alt="">'
        f'<div><h3>{t}</h3><p>{d}</p></div></li>' for i, (t, d) in enumerate(AI_POINTS))
    cards = "\n".join(
        f'''\t\t\t<article class="zuc-card" data-zuc-reveal style="--d:{i * 110}ms">
				<div class="zuc-card__media"><img src="{A}/img/{img}-{s[0]}.webp" srcset="{A}/img/{img}-{s[0]}.webp {s[0]}w, {A}/img/{img}-{l[0]}.webp {l[0]}w" sizes="(max-width: 767px) 86vw, 330px" width="{s[0]}" height="{s[1]}" alt="{alt}" loading="lazy" decoding="async"></div>
				<h3 class="zuc-card__title">{ZAC_ICON if img == "card-zac" else ""}{t}</h3>
				<p class="zuc-card__text">{html.escape(body, quote=False)}</p>
				<a class="zuc-link" href="{href}">{cta}{icon("arrow", "zuc-link__arrow")}</a>
			</article>''' for i, (img, s, l, t, alt, body, cta, href) in enumerate(CARDS))

    page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{TITLE}</title>
<meta name="description" content="{DESCRIPTION}">
<meta name="robots" content="noindex, nofollow">
<link rel="icon" href="/assets/z23w/icons/favicon.svg" type="image/svg+xml">
<!-- Scroll reveals and the Module 4 layer entrance only hide content when scripts run. -->
<script>document.documentElement.classList.add('zuc-js')</script>
<link rel="preconnect" href="https://use.typekit.net" crossorigin>
<link rel="preload" as="image" href="{A}/img/hero-laptop-1600.webp" imagesrcset="{A}/img/hero-laptop-900.webp 900w, {A}/img/hero-laptop-1600.webp 1600w" imagesizes="(max-width: 767px) 110vw, 760px" fetchpriority="high">
<!-- Proxima Nova: the same Adobe Fonts kit the Zultys site loads -->
<link rel="stylesheet" href="https://use.typekit.net/gid7nhu.css">
<!-- Shared design system (tokens, type, buttons) and the staging header/footer -->
<link rel="stylesheet" href="/assets/z23w/css/z23w.css">
<link rel="stylesheet" href="/assets/z23w/css/staging-shell.css">
<!-- This page only -->
<link rel="stylesheet" href="{A}/css/uc.css">
</head>
<body>
<div class="z23w zuc" id="zuc-page">
<a class="z23w-skip-link" href="#zuc-content">Skip to main content</a>

<!-- =====================================================================
     MODULE 1: HERO
     ===================================================================== -->
<div class="z23w-hero z23w-on-dark zuc-hero">

	<!-- STAGING SHELL: header, dark variant (replace with the global Zultys header) -->
{header}
	<!-- /STAGING SHELL -->

	<div class="z23w-container zuc-hero__inner">
		<div class="z23w-hero__copy zuc-hero__copy">
			<h1 class="z23w-type-hero">One Unified Communications Platform</h1>
			<p class="z23w-type-card z23w-hero__subtitle zuc-hero__subtitle">New Capabilities &amp; Improved Experiences for Teams, and Your Customers</p>
			<p class="z23w-hero__body">Calling, texting, team chat, conferencing, and Integrated Contact Center in one AI-enabled platform, so your teams can serve customers from anywhere.</p>
			<div class="z23w-hero__actions zuc-actions">
				<a class="z23w-btn z23w-btn--gradient" href="{DEMO}">Schedule Demo</a>
				<a class="z23w-btn z23w-btn--outline-dark z23w-btn--icon" href="{BROCHURE}" target="_blank" rel="noopener">Review UC Brochure<span class="z23w-visually-hidden"> (PDF, opens in a new tab)</span><span class="z23w-btn__icon z23w-btn__icon--pdf" aria-hidden="true"></span></a>
			</div>
		</div>
		<div class="zuc-hero__media" role="img" aria-label="ZAC on a blue laptop, with the call log, contacts and dial pad, beside Mobile ZAC on a phone showing scheduled conferences">
			<img class="zuc-hero__laptop" src="{A}/img/hero-laptop-1600.webp" srcset="{A}/img/hero-laptop-900.webp 900w, {A}/img/hero-laptop-1600.webp 1600w" sizes="(max-width: 767px) 110vw, 760px" width="1600" height="925" alt="" fetchpriority="high" decoding="async">
			<img class="zuc-hero__phone" src="{A}/img/hero-phone-379.webp" srcset="{A}/img/hero-phone-300.webp 300w, {A}/img/hero-phone-379.webp 379w" sizes="(max-width: 767px) 30vw, 190px" width="379" height="770" alt="" decoding="async">
		</div>
	</div>
</div>

<main id="zuc-content">

<!-- =====================================================================
     MODULE 2: FLEXIBLE DEPLOYMENT
     ===================================================================== -->
<section class="zuc-deploy" aria-labelledby="zuc-deploy-title">
	<div class="z23w-container zuc-deploy__inner">
		<div class="zuc-deploy__copy" data-zuc-reveal>
			<h2 class="z23w-type-section" id="zuc-deploy-title">Always Flexible, Choose Your Deployment Approach</h2>
			<p class="zuc-body">Enjoy the exact same product, interface, and user experience across your preferred deployment strategy — regardless of system type or customer size. Choose from on-premise, virtualized, hosted, or opt for Zultys’ true hybrid approach powered by our unique innovative Hardware as a Service (HaaS) model.</p>
			<div class="zuc-actions">
				<a class="z23w-btn z23w-btn--gradient" href="{CONTACT}">Talk to a Deployment Expert</a>
				<a class="z23w-btn z23w-btn--outline-light" href="{HAAS}">Learn About HaaS</a>
			</div>
		</div>
		<ul class="zuc-deploy__list" aria-label="Deployment approaches">
{deploy}
		</ul>
	</div>
</section>

<!-- =====================================================================
     MODULE 3: RELIABILITY AND SUPPORT
     ===================================================================== -->
<section class="zuc-stats" aria-labelledby="zuc-stats-title">
	<div class="z23w-container">
		<h2 class="z23w-type-section zuc-stats__title" id="zuc-stats-title" data-zuc-reveal>Reliability and Support You Can Count On</h2>
		<dl class="zuc-stats__grid">
{stats}
		</dl>
	</div>
</section>

<!-- =====================================================================
     MODULE 4: ONE PLATFORM (fixed feature list + layered ZAC showcase)
     The list is static content. The showcase is ten separate layers cut
     from the supplied Unified-Communications artwork; they fade up in
     sequence once, when the panel scrolls into view, and then stay put.
     ===================================================================== -->
<section class="zuc-platform" aria-labelledby="zuc-platform-title">
	<div class="z23w-container z23w-container--wide">
		<div class="zuc-platform__panel">
			<div class="zuc-platform__copy">
				<div class="zuc-platform__copy-inner">
				<h2 class="z23w-type-card zuc-platform__title" id="zuc-platform-title">One Platform Team Collaboration &amp; Customer Engagement</h2>
				<p class="zuc-body">Zultys brings the tools your teams need into one AI-enabled communications solution. Across desktop, web and mobile, ZAC keeps employees connected and ready to respond to customers wherever they work.</p>
				<div class="zuc-features-wrap">
					<ul class="zuc-features" id="zuc-features" tabindex="0" aria-label="Platform capabilities (scrollable list)">
{features}
					</ul>
					<div class="zuc-features-rail" aria-hidden="true"><span data-zuc-thumb></span></div>
					<button class="zuc-features-more" type="button" aria-controls="zuc-features" data-zuc-more>Scroll for more<svg viewBox="0 0 12 8" aria-hidden="true"><path d="M1 1.5l5 5 5-5" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg></button>
				</div>
				</div>
			</div>
			<div class="zuc-showcase">
				<div class="zuc-stage" style="--ratio:{ratio};--portrait:1 / {PORTRAIT_HEIGHT}" data-zuc-stage role="img" aria-label="ZAC across devices: a desktop text conversation with a customer, a video call on Mobile ZAC, a team presence list showing who is available, notices that call recording and transcription have started, and call, chat, voicemail and fax icons">
					{layers}
				</div>
			</div>
		</div>
	</div>
</section>

<!-- =====================================================================
     MODULE 5: AI-ENHANCED CALL EXPERIENCE
     ===================================================================== -->
<section class="zuc-ai" aria-labelledby="zuc-ai-title">
	<div class="z23w-container z23w-container--wide">
		<div class="zuc-ai__head" data-zuc-reveal>
			<h2 class="z23w-type-section" id="zuc-ai-title">Unlock Your <span class="zuc-nowrap">AI-Enhanced</span> Call Experience</h2>
			<p class="z23w-type-lead z23w-text-blue zuc-ai__lead">Before the Call, On the Call, After the Call, and When Team Members Aren’t Available</p>
		</div>
		<figure class="zuc-ai__media" data-zuc-reveal style="--d:120ms">
			<img class="zuc-ai__photo" src="{A}/img/ai-photo-1300.webp" srcset="{A}/img/ai-photo-760.webp 760w, {A}/img/ai-photo-1300.webp 1300w" sizes="(max-width: 1000px) 100vw, 960px" width="1300" height="867" alt="A smiling professional working on a laptop at his desk" loading="lazy" decoding="async">
			<img class="zuc-ai__panel" src="{A}/img/ai-voicemail-panel-480.webp" srcset="{A}/img/ai-voicemail-panel-300.webp 300w, {A}/img/ai-voicemail-panel-480.webp 480w" sizes="(max-width: 767px) 30vw, 260px" width="480" height="950" alt="ZAC voicemail list with the filter menu open" loading="lazy" decoding="async">
		</figure>
		<ol class="zuc-ai__list">
{ai}
		</ol>
		<div class="zuc-actions zuc-actions--center" data-zuc-reveal>
			<a class="z23w-btn z23w-btn--gradient" href="{AI}">Learn More About Zultys AI</a>
		</div>
	</div>
</section>

<!-- =====================================================================
     MODULE 6: HEALTHCARE CASE STUDY (six locations: final approved number)
     ===================================================================== -->
<section class="zuc-case" aria-labelledby="zuc-case-title">
	<div class="z23w-container zuc-case__inner">
		<figure class="zuc-case__media" data-zuc-reveal>
			<!-- Phones get the still photo; wider screens get the looping clip from
			     Princeton Orthopaedic Associates (muted, 11 s, 618 KB, loaded only there). -->
			<img class="zuc-case__photo" src="{A}/img/poa-doctor-760.webp" srcset="{A}/img/poa-doctor-760.webp 760w, {A}/img/poa-doctor-1400.webp 1400w" sizes="(max-width: 767px) 100vw, 680px" width="1400" height="933" alt="A Princeton Orthopaedic Associates physician smiling as she examines a patient’s wrist" loading="lazy" decoding="async">
			<div class="zuc-case__video" data-zuc-video hidden>
				<video muted loop playsinline preload="none" poster="{A}/img/poa-video-poster.webp" data-src="{A}/video/poa-technology.mp4" aria-label="Imaging equipment at a Princeton Orthopaedic Associates office (silent video)"></video>
				<button class="zuc-video-toggle" type="button" aria-label="Pause video" data-zuc-video-toggle>
					<svg class="zuc-video-toggle__pause" viewBox="0 0 16 16" aria-hidden="true"><path d="M4.5 3h2.4v10H4.5zM9.1 3h2.4v10H9.1z" fill="currentColor"/></svg>
					<svg class="zuc-video-toggle__play" viewBox="0 0 16 16" aria-hidden="true"><path d="M5 3.2v9.6L12.6 8z" fill="currentColor"/></svg>
				</button>
			</div>
		</figure>
		<div class="zuc-case__copy" data-zuc-reveal style="--d:100ms">
			<img class="zuc-case__logo" src="{A}/img/poa-logo.png" width="400" height="144" alt="Princeton Orthopaedic Associates" loading="lazy" decoding="async">
			<p class="zuc-eyebrow">Healthcare Case Study</p>
			<h2 class="z23w-type-card zuc-case__title" id="zuc-case-title">Unifying Six Locations and Improving Customer Service</h2>
			<p class="zuc-body">Princeton Orthopaedic Associates replaced its aging phone system with Zultys, seamlessly connecting six locations and improving communications to support exceptional patient care.</p>
			<div class="zuc-actions">
				<a class="z23w-btn z23w-btn--gradient z23w-btn--icon" href="{CASE_STUDY}">Read Customer Story<span class="z23w-btn__icon z23w-btn__icon--arrow" aria-hidden="true"></span></a>
			</div>
		</div>
	</div>
</section>

<!-- =====================================================================
     MODULE 7: EVERYTHING YOUR TEAM NEEDS
     ===================================================================== -->
<section class="zuc-products" aria-labelledby="zuc-products-title">
	<div class="z23w-container">
		<h2 class="z23w-type-section zuc-products__title" id="zuc-products-title" data-zuc-reveal>Everything Your Team Needs, in One Platform</h2>
		<div class="zuc-products__grid">
{cards}
		</div>
	</div>
</section>

<!-- =====================================================================
     MODULE 8: FINAL CALL TO ACTION
     ===================================================================== -->
<section class="zuc-cta" aria-labelledby="zuc-cta-title">
	<div class="z23w-container z23w-container--wide">
		<div class="zuc-cta__card z23w-on-dark" data-zuc-reveal>
			<h2 class="z23w-type-section zuc-cta__title" id="zuc-cta-title">See What Zultys’ Unified Communications Platform Can Do for Your Business</h2>
			<div class="zuc-actions zuc-actions--center">
				<a class="z23w-btn z23w-btn--gradient" href="{DEMO}">Schedule Demo</a>
				<a class="z23w-btn z23w-btn--outline-dark" href="{CONTACT}">Contact Sales</a>
			</div>
		</div>
	</div>
</section>

</main>

<!-- STAGING SHELL: footer (replace with the global Zultys footer) -->
{footer}
<!-- /STAGING SHELL -->
</div>

<script src="{A}/js/uc.js" defer></script>
</body>
</html>
"""
    out = os.path.join(ROOT, "unified-communications", "index.html")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, "w", encoding="utf-8").write(page)
    print(len(page), "bytes ->", os.path.relpath(out, ROOT))


if __name__ == "__main__":
    build()
