"""Generates zultys-ai-receptionist/index.html.

All copy is taken verbatim from the current zultys.com AI Receptionist page
(headings converted from all caps to title case). Icons are drawn here as
inline SVG in the redesign's line style: royal blue line work with green
accents, 2px strokes at any size.

Run: python3 tools/build_ai_page.py
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
A = "/assets/ai-receptionist"

DEMO = "https://www.zultys.com/AI-Receptionist-demo-request/"
FLYER = "https://www.zultys.com/wp-content/uploads/2026/08/Zultys-AI-Receptionist-Product-Flyer-Overview_vJuly2026.pdf"
REQUEST_DEMO = "https://www.zultys.com/request-demo/"
REQUEST_QUOTE = "https://www.zultys.com/get-a-quote/"

# Voice demos. "src" is the recording's URL; leave it empty until the audio
# is uploaded and the player shows "Recording coming soon" with play disabled
# (no simulated playback). Descriptions are new copy: check them against the
# recordings before launch.
VOICE_DEMOS = [
    {"key": "healthcare", "title": "Healthcare", "src": "",
     "text": "Hear Zultys AI greet patients, answer questions about hours and locations, and get callers to the right office faster."},
    {"key": "education", "title": "Education", "src": "",
     "text": "Hear Zultys AI help parents and students with schedules, events and contacts without tying up the front office staff."},
    {"key": "automotive", "title": "Automotive", "src": "",
     "text": "Hear Zultys AI share service hours, field scheduling questions and transfer complex requests to the service team."},
]

# 24px grid. Blue line work uses currentColor; elements with class "a" are the green accent.
ICONS = {
    "healthcare": '<path d="M12 20.4s-8.2-4.7-8.2-10.7A4.5 4.5 0 0 1 12 7.1a4.5 4.5 0 0 1 8.2 2.6c0 6-8.2 10.7-8.2 10.7z"/><path class="a" d="M2.6 12.6h4.6l1.7-3.2 2.7 6.2 1.9-4.2h7.9"/>',
    "education": '<path d="M12 4.2L2.4 9l9.6 4.8L21.6 9z"/><path d="M6.4 11v5.2c0 1.6 2.5 3 5.6 3s5.6-1.4 5.6-3V11"/><path class="a" d="M21.6 9v4.4"/><circle class="a" cx="21.6" cy="15.2" r="1.3"/>',
    "automotive": '<path d="M5 16H3v-3.4c0-.9.6-1.6 1.4-1.8l2.3-.6 2.4-3.2a2 2 0 0 1 1.6-.8h4.2a2 2 0 0 1 1.6.8l2.5 3.2 1.9.5c.9.2 1.5 1 1.5 1.9V16h-2M9.4 16h5.2M6.8 10.4h10.6M12 7.2v3.2"/><circle class="a" cx="7.2" cy="16.2" r="2.1"/><circle class="a" cx="16.8" cy="16.2" r="2.1"/>',
    "always": '<circle cx="12" cy="8.6" r="4.1"/><path class="a" d="M10.2 8.7l1.3 1.3 2.5-2.6"/><path class="a" d="M5.3 6.2a7.2 7.2 0 0 1 13.4 0" stroke-dasharray="0 2.6"/><path d="M2.5 15.2h2.7v6H2.5z"/><path d="M5.2 16.3l2.9-1.4h4.4a1.5 1.5 0 0 1 0 3H9.3"/><path d="M5.2 20.2h7.7l6.6-3.9a1.4 1.4 0 0 0-1.5-2.4l-4.2 2.4"/>',
    "intelligence": '<rect x="6" y="6" width="12" height="12" rx="2.2"/><path d="M9.5 3v3M14.5 3v3M9.5 18v3M14.5 18v3M3 9.5h3M3 14.5h3M18 9.5h3M18 14.5h3"/><path class="a" d="M12 8.4c.3 2 1.3 3 3.3 3.3-2 .3-3 1.3-3.3 3.3-.3-2-1.3-3-3.3-3.3 2-.3 3-1.3 3.3-3.3z"/>',
    "scale": '<circle cx="12" cy="13.6" r="7.4"/><path d="M9.8 3h4.4M12 3v3.2M18.2 6.6l1.6-1.6"/><path class="a" d="M12 13.6l3.2-3.2"/><path class="a" d="M12 8.2v1M17.4 13.6h-1M12 19v-1M6.6 13.6h1"/>',
    "sources": '<ellipse cx="11" cy="5.6" rx="7" ry="2.6"/><path d="M4 5.6v11.8c0 1.4 3.1 2.6 7 2.6.4 0 .8 0 1.2-.1M18 5.6v5.6"/><path d="M4 11.5c0 1.4 3.1 2.6 7 2.6 1 0 2-.1 2.8-.2"/><circle class="a" cx="17.6" cy="17.4" r="4.4"/><path class="a" d="M15.8 17.5l1.3 1.3 2.4-2.6"/>',
    "transfer": '<path d="M21.5 16.4v2.9a1.9 1.9 0 0 1-2.1 1.9 18.9 18.9 0 0 1-8.2-2.9 18.6 18.6 0 0 1-5.7-5.7 18.9 18.9 0 0 1-2.9-8.3A1.9 1.9 0 0 1 4.5 2.2h2.9a1.9 1.9 0 0 1 1.9 1.6c.1.9.4 1.8.7 2.7a1.9 1.9 0 0 1-.4 2L8.3 9.7a15.2 15.2 0 0 0 5.7 5.7l1.2-1.2a1.9 1.9 0 0 1 2-.4c.9.3 1.8.6 2.7.7a1.9 1.9 0 0 1 1.6 1.9z"/><path class="a" d="M17.5 2.2l3.6 3.6-3.6 3.6M13.6 5.8h7.5"/>',
    "access": '<circle cx="9" cy="7.6" r="3.6"/><path d="M2.8 20.2c0-3.4 2.8-6.2 6.2-6.2 1.6 0 3 .6 4.1 1.5"/><path class="a" d="M17.6 11.6l3.6 1.4v2.9c0 2.4-1.5 4.4-3.6 5-2.1-.6-3.6-2.6-3.6-5v-2.9z"/><path class="a" d="M16.3 16.3l1 1 1.7-1.8"/>',
    "shield": '<path d="M12 2.6l7.4 2.9v5.9c0 4.8-3.1 8.7-7.4 10-4.3-1.3-7.4-5.2-7.4-10V5.5z"/><path class="a" d="M8.6 12l2.3 2.3 4.5-4.6"/>',
    "sentiment": '<path d="M2.8 10.5v3M6.2 7.5v9M9.6 4.5v15M13 8.5v7"/><circle class="a" cx="18" cy="16.6" r="4.2"/><path class="a" d="M16.4 17.5c.9.9 2.3.9 3.2 0M16.6 15.3h.01M19.4 15.3h.01"/>',
    "nomiss": '<path d="M21.5 16.4v2.9a1.9 1.9 0 0 1-2.1 1.9 18.9 18.9 0 0 1-8.2-2.9 18.6 18.6 0 0 1-5.7-5.7 18.9 18.9 0 0 1-2.9-8.3A1.9 1.9 0 0 1 4.5 2.2h2.9a1.9 1.9 0 0 1 1.9 1.6c.1.9.4 1.8.7 2.7a1.9 1.9 0 0 1-.4 2L8.3 9.7a15.2 15.2 0 0 0 5.7 5.7l1.2-1.2a1.9 1.9 0 0 1 2-.4c.9.3 1.8.6 2.7.7a1.9 1.9 0 0 1 1.6 1.9z"/><path class="a" d="M14.6 6.2l1.9 1.9 3.9-4"/>',
    "frontdesk": '<path d="M4.8 17.6a7.2 7.2 0 0 1 14.4 0M12 10.4V8.6M10.2 8.6h3.6"/><path d="M3 17.6h18"/><path class="a" d="M5 20.6h14"/><path class="a" d="M18.6 3.2v2.4M17.4 4.4h2.4"/>',
    "overhead": '<path d="M3 3v18h18"/><path class="a" d="M7 7.5l4.2 4.2 3-3 5.3 5.3"/><path class="a" d="M19.5 9.8v4.2h-4.2"/>',
    "dtmf": '<rect x="4.6" y="2.6" width="5.2" height="9.6" rx="2.6"/><path d="M2.6 10a4.6 4.6 0 0 0 9.2 0M7.2 14.6v3.4M5 18h4.4"/><g class="a" fill="currentColor" stroke="none"><circle cx="15" cy="5" r="1.05"/><circle cx="18" cy="5" r="1.05"/><circle cx="21" cy="5" r="1.05"/><circle cx="15" cy="8.6" r="1.05"/><circle cx="18" cy="8.6" r="1.05"/><circle cx="21" cy="8.6" r="1.05"/><circle cx="15" cy="12.2" r="1.05"/><circle cx="18" cy="12.2" r="1.05"/><circle cx="21" cy="12.2" r="1.05"/><circle cx="18" cy="15.8" r="1.05"/></g>',
}


def icon(name, cls=""):
    classes = f"zair-icon {cls}".strip()
    return (f'<svg class="{classes}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">{ICONS[name]}</svg>')


def pic(name, widths, sizes, w, h, alt, cls="", lazy=True, extra=""):
    srcset = ", ".join(f"{A}/img/{name}-{x}.webp {x}w" for x in widths)
    load = 'loading="lazy" decoding="async"' if lazy else 'fetchpriority="high" decoding="async"'
    c = f' class="{cls}"' if cls else ""
    return (f'<picture>\n\t\t\t\t\t<source type="image/webp" srcset="{srcset}" sizes="{sizes}">\n'
            f'\t\t\t\t\t<img{c} src="{A}/img/{name}.jpg" width="{w}" height="{h}" alt="{alt}" {load}{extra}>\n\t\t\t\t</picture>')


COVERAGE = [
    ("always", "Always Available", "Answers every call instantly with natural, conversational interactions — no hold music, no rigid menus."),
    ("intelligence", "Context Intelligence", "Identifies caller intent, filters spam, and transfers with context so customers never repeat themselves."),
    ("scale", "Consistent Performance at Scale", "Handles unlimited concurrent calls and captures after-hours leads — turning your phone system into a revenue engine."),
]
ORGS = [
    "Receive predictable, repetitive inbound calls (e.g., hours, directions, FAQs)",
    "Operate outside standard 9–5 business hours or need after-hours coverage",
    "Manage multiple locations and want a unified receptionist experience that scales",
    "Are leaner, cost-conscious operations and want to free up staff to focus on higher-value work",
    "Require different levels of users managing the system",
]
CALLS = [
    ("phone-approved-sources", "sources", "AI Receptionist answers questions based on approved information sources, ensuring consistent responses for your front-line customer service.",
     "Phone showing a call to Superior Care Automotive. Caller asks when the service department opens; AI Receptionist replies they are open 7 days a week from 9 AM to 6 PM."),
    ("phone-transfer", "transfer", "When AI Receptionist doesn’t have the information to answer the question, it will transfer the call to a department that can assist them.",
     "Phone showing a call to Superior Care Automotive. Caller asks about the cost of rebuilding an engine; AI Receptionist offers to connect them with the service department."),
]
RISK = [
    ("access", "Configure Data Sources and Role-Based Access",
     "Administrators define what information the AI can access, which roles can use it, and how it responds, allowing organizations to enforce security policies and compliance requirements while maintaining operational flexibility."),
    ("shield", "No Hallucinations!",
     "AI Receptionist pulls only from explicitly approved data sources and can be configured to route callers to an expert who can help, rather than generating inaccurate responses when the information is unavailable."),
]
RESULTS = [  # titles are new (short labels for the current page's bullets)
    ("sentiment", "Continuous Improvement", "Call recordings and sentiment analysis indicators for continuous service improvement."),
    ("nomiss", "No Missed Calls", "No missed calls or slow responses, reducing the number of lost leads and frustrated customers."),
    ("frontdesk", "Always-On Front Desk", "A consistent, professional “front desk” experience is always available to welcome your callers."),
    ("overhead", "Lower Overhead", "Quicker common answers lowers overhead, while freeing up valuable staff to address complex or customer-critical needs."),
]

FAQ = [  # approved copy, AI Receptionist Page Edits document
    ("What is Zultys AI Receptionist?",
     "Zultys AI Receptionist is a virtual front desk that answers your calls in natural conversation. It answers common questions, understands what callers need, and routes them to the right person."),
    ("Where does the AI get its answers?",
     "Zultys AI Receptionist only gets answers from sources you approve, such as your website, FAQs, and documents. Administrators control what the AI can access and how it responds, so it stays within your policies."),
    ("What if the AI doesn’t know the answer?",
     "Zultys AI Receptionist doesn’t guess. It will transfer the caller to a live expert plus, sends a conversation summary along with a caller sentiment analysis, so your team has the full picture right away."),
    ("Can callers reach a live person?",
     "Yes. Callers can press 0 at any time or simply ask for a person. They can also use their keypad instead of speaking."),
    ("Does Zultys AI Receptionist work after hours?",
     "Yes. You choose the hours and the AI picks up every call instantly. Nights, weekends, and holidays are covered, so you don’t miss leads or send callers to voicemail."),
    ("What languages does the Zultys AI Receptionist speak?",
     "Zultys AI Receptionist offers up to 10 language options. It detects the caller’s language automatically and switches mid-conversation, with no menus to navigate, or added frustration."),
    ("What integrations are available?",
     "Zultys AI Receptionist works alongside your existing phone system. Optional integrations are available with your CRM, calendar, scheduling platform, and other business tools; letting Zultys AI Receptionist look up customer details and book appointments in real time. These integrations have a one-time setup fee."),
    ("Is Zultys AI Receptionist secure and HIPAA compliant?",
     "Zultys AI Receptionist can be configured to meet HIPAA requirements, so healthcare organizations can handle patient calls securely."),
]

CASES = [  # anonymous case studies: no logos or company names
    ("case-orthopedic", 1400, 933, "Orthopedic Surgery Clinic",
     ["A healthcare clinic wanted to migrate from its premise-based communications system to the cloud without sacrificing reliability or functionality. At the same time, the organization sought to enhance patient experience by introducing AI-powered capabilities.",
      "The clinic migrated to Zultys Cloud Services, deployed 23 new Zultys IP desktop phones, and implemented Zultys AI Receptionist with plans to automate appointment scheduling. The practice is now able to automate routine scheduling tasks, while freeing staff to focus on delivering exceptional patient care."]),
    ("case-hvac", 1400, 933, "HVAC and Plumbing Provider",
     ["A growing HVAC and plumbing business with 13 locations needed to improve customer experience without disrupting existing operations. Staff were frequently pulled away from in-store customers to handle inbound calls with routine questions.",
      "The customer implemented Zultys AI Receptionist to automate high-volume, repetitive inquiries. Customers can now receive real-time answers, place and check orders, schedule pickups, and be routed to the appropriate location without staff intervention. The business improved operational efficiency, while delivering faster, more consistent service across all locations."]),
]


def voice_demo(d):
    t = d["title"]
    has = bool(d["src"])
    audio = f'\n\t\t\t\t\t<audio preload="metadata" src="{d["src"]}"></audio>' if has else ""
    dis = "" if has else " disabled"
    status = "Press play" if has else "Recording coming soon"
    bars = "".join("<i></i>" for _ in range(5))
    return f"""			<article class="zair-demo" data-zair-reveal>
				<span class="zair-demo__bars" aria-hidden="true">{bars}</span>
				<h3 class="zair-demo__title">{icon(d["key"], "zair-icon--demo")}<span>{t}</span></h3>
				<p class="zair-demo__text">{d["text"]}</p>
				<div class="zair-player" data-zair-player{' data-ready' if has else ''}>{audio}
					<button class="zair-player__btn" type="button" aria-label="Play the {t} demo"{dis}>
						<svg class="zair-player__play" viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5.5v13l10.5-6.5z" fill="currentColor"/></svg>
						<svg class="zair-player__pause" viewBox="0 0 24 24" aria-hidden="true"><path d="M7.5 5h3.2v14H7.5zM13.3 5h3.2v14h-3.2z" fill="currentColor"/></svg>
					</button>
					<div class="zair-player__body">
						<p class="zair-player__status" aria-live="polite">{status}</p>
						<input class="zair-player__seek" type="range" min="0" max="100" step="0.1" value="0" aria-label="{t} demo position"{dis}>
						<p class="zair-player__time"><span data-zair-cur>0:00</span> / <span data-zair-dur>{'0:00' if has else '–:––'}</span></p>
					</div>
				</div>
			</article>"""

def build():
    header = open(os.path.join(HERE, "ai-shell-header.html")).read()
    footer = open(os.path.join(HERE, "ai-shell-footer.html")).read()
    form = open(os.path.join(HERE, "ai-test-drive-form.html")).read().strip()

    coverage = "\n".join(
        f'''			<article class="zair-proof-card" data-zair-reveal style="--zair-reveal-delay:{i * 90}ms">
				<h3 class="zair-proof-card__title">{icon(ic, "zair-icon--demo")}<span>{t}</span></h3>
				<p class="zair-proof-card__copy">{d}</p>
			</article>''' for i, (ic, t, d) in enumerate(COVERAGE))
    cases = "\n".join(
        f'''			<article class="zair-case" data-zair-reveal style="--zair-reveal-delay:{i * 90}ms">
				<picture>
					<source type="image/webp" srcset="{A}/img/{n}-800.webp 800w, {A}/img/{n}-1400.webp 1400w" sizes="(max-width: 900px) 100vw, 580px">
					<img class="zair-case__img" src="{A}/img/{n}.jpg" width="{w}" height="{h}" alt="" loading="lazy" decoding="async">
				</picture>
				<div class="zair-case__body">
					<p class="zair-case__label">Case Study</p>
					<h3 class="zair-case__title">{t}</h3>
					{"".join(f"<p>{x}</p>" for x in paras)}
				</div>
			</article>''' for i, (n, w, h, t, paras) in enumerate(CASES))
    faq = "\n".join(
        f'''				<details class="zair-faq__item">
					<summary><span>{q}</span><span class="zair-faq__icon" aria-hidden="true"></span></summary>
					<div class="zair-faq__answer"><p>{ans}</p></div>
				</details>''' for q, ans in FAQ)
    orgs = "\n".join(f"\t\t\t\t\t<li>{x}</li>" for x in ORGS)
    demos = "\n".join(voice_demo(d) for d in VOICE_DEMOS)
    calls = "\n".join(
        f'''			<figure class="zair-call" data-zair-reveal style="--zair-reveal-delay:{i * 90}ms">
				<div class="zair-call__img">
				{pic(n, [640, 1000], "(max-width: 767px) 100vw, 520px", 1000, 895, alt)}
				</div>
				<figcaption>{icon(ic)}<span>{cap}</span></figcaption>
			</figure>''' for i, (n, ic, cap, alt) in enumerate(CALLS))
    risk = "\n".join(
        f'''					<div class="zair-point">
						{icon(ic)}
						<div>
							<h3 class="zair-type-feature">{t}</h3>
							<p>{d}</p>
						</div>
					</div>''' for ic, t, d in RISK)
    results = "\n".join(
        f'''			<article class="zair-result" data-zair-reveal style="--zair-reveal-delay:{i * 80}ms">
				<div class="zair-result__head"><span class="zair-result__badge">{icon(ic)}</span><h3 class="zair-result__title">{t}</h3></div>
				<p>{d}</p>
			</article>''' for i, (ic, t, d) in enumerate(RESULTS))

    sparkle = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M10 3c.6 4 2.6 6 6.6 6.6-4 .6-6 2.6-6.6 6.6-.6-4-2.6-6-6.6-6.6C7.4 9 9.4 7 10 3z"/><path d="M18 13.5c.3 1.9 1.2 2.8 3.1 3.1-1.9.3-2.8 1.2-3.1 3.1-.3-1.9-1.2-2.8-3.1-3.1 1.9-.3 2.8-1.2 3.1-3.1z"/></svg>'
    phone = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21.5 16.4v2.9a1.9 1.9 0 0 1-2.1 1.9 18.9 18.9 0 0 1-8.2-2.9 18.6 18.6 0 0 1-5.7-5.7 18.9 18.9 0 0 1-2.9-8.3A1.9 1.9 0 0 1 4.5 2.2h2.9a1.9 1.9 0 0 1 1.9 1.6c.1.9.4 1.8.7 2.7a1.9 1.9 0 0 1-.4 2L8.3 9.7a15.2 15.2 0 0 0 5.7 5.7l1.2-1.2a1.9 1.9 0 0 1 2-.4c.9.3 1.8.6 2.7.7a1.9 1.9 0 0 1 1.6 1.9z"/></svg>'
    endcall = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 9c-3.4 0-6.6.9-8.9 2.6-.8.6-1 1.7-.5 2.5l1 1.6c.5.8 1.5 1.1 2.4.8l2.4-1c.7-.3 1.1-1 1.1-1.8v-1.4c1.6-.5 3.4-.5 5 0v1.4c0 .8.4 1.5 1.1 1.8l2.4 1c.9.3 1.9 0 2.4-.8l1-1.6c.5-.8.3-1.9-.5-2.5C18.6 9.9 15.4 9 12 9z"/></svg>'
    bubble = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 18.5l1.2-3.2A7.3 7.3 0 1 1 9 18.2z"/><path d="M9 10h6M9 13h4"/></svg>'
    back = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 12H4M10 6l-6 6 6 6"/></svg>'
    xmark = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg>'
    xsmall = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" aria-hidden="true"><path d="M7 7l10 10M17 7L7 17"/></svg>'
    bulb = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 17h6M10 20h4M12 3a6 6 0 0 0-3.6 10.8c.6.5 1 1.2 1 2V16h5.2v-.2c0-.8.4-1.5 1-2A6 6 0 0 0 12 3z"/><path d="M18.5 3.5l.6 1.4 1.4.6-1.4.6-.6 1.4-.6-1.4-1.4-.6 1.4-.6z"/></svg>'
    smile = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M8.5 14.2c1.9 2 5.1 2 7 0M9 9.5h.01M15 9.5h.01"/></svg>'
    send = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round" aria-hidden="true"><path d="M21 3L3 10.5l7 2.5 2.5 7z"/><path d="M10 13l11-10"/></svg>'


    html = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Zultys AI Receptionist | Zultys</title>
<meta name="description" content="Zultys AI Receptionist: an enterprise-safe, 24/7 conversational front line that answers questions from approved sources and routes callers to the right person.">
<meta name="robots" content="noindex, nofollow">
<link rel="icon" href="{A}/icons/favicon.svg" type="image/svg+xml">
<!-- Hero entrance: hide the photo before first paint only when the script will reveal it. -->
<script>(function(d){{if(window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches)return;d.classList.add('zair-hero-anim');setTimeout(function(){{d.classList.remove('zair-hero-anim')}},4000)}})(document.documentElement)</script>
<link rel="preconnect" href="https://use.typekit.net" crossorigin>
<!-- Proxima Nova: the same Adobe Fonts kit the Zultys site loads -->
<link rel="stylesheet" href="https://use.typekit.net/gid7nhu.css">
<link rel="stylesheet" href="{A}/css/zair.css">
<!-- Staging only: stand-in header/footer. Not needed in WordPress. -->
<link rel="stylesheet" href="{A}/css/staging-shell.css">
</head>
<body>
<div class="zair" id="zair-page">
<a class="zair-skip-link" href="#zair-content">Skip to main content</a>

<!-- =====================================================================
     1: HERO (the header inside is a staging stand-in for the global nav)
     ===================================================================== -->
<div class="zair-hero zair-on-dark">

{header}

	<div class="zair-container zair-hero__inner">
		<div class="zair-hero__copy">
			<h1 class="zair-type-hero">Your Zultys AI Receptionist</h1>
			<p class="zair-type-card zair-hero__subtitle">Answer Questions and Route Calls with Enterprise-Safe AI</p>
			<p class="zair-hero__body">Gain a 24/7 conversational front line that answers questions, guides callers, and routes them to the right person when needed. Powered by natural language and uniquely configured to your business, it uses only approved sources; from your website and FAQs to documents and other references; ensuring accurate, consistent responses that nurture customer relations.</p>
			<div class="zair-hero__actions">
				<a class="zair-btn zair-btn--gradient" href="{DEMO}">Get a Demo</a>
				<a class="zair-btn zair-btn--outline-dark zair-btn--icon" href="{FLYER}" target="_blank" rel="noopener">Product Flyer<span class="zair-visually-hidden"> (PDF, opens in a new tab)</span><span class="zair-btn__icon zair-btn__icon--pdf" aria-hidden="true"></span></a>
			</div>
		</div>
		<div class="zair-hero__media">
			<!-- Background "AI at work" layer: faint wireframe panels showing the
			     receptionist reading approved sources, detecting intent and routing.
			     Decorative and illustrative only. -->
			<div class="zair-ops" aria-hidden="true">
				<div class="zair-ops__panel zair-ops__panel--wave">
					<p class="zair-ops__row"><span class="zair-ops__label">Caller</span><span class="zair-ops__bars"><i style="--h:3"></i><i style="--h:4"></i><i style="--h:5"></i><i style="--h:6"></i><i style="--h:7"></i><i style="--h:8"></i><i style="--h:9"></i><i style="--h:1"></i><i style="--h:2"></i><i style="--h:3"></i><i style="--h:4"></i><i style="--h:5"></i><i style="--h:6"></i><i style="--h:7"></i><i style="--h:8"></i><i style="--h:9"></i><i style="--h:1"></i><i style="--h:2"></i><i style="--h:3"></i><i style="--h:4"></i><i style="--h:5"></i><i style="--h:6"></i><i style="--h:7"></i><i style="--h:8"></i><i style="--h:9"></i><i style="--h:1"></i><i style="--h:2"></i><i style="--h:3"></i></span></p>
					<p class="zair-ops__row"><span class="zair-ops__label">AI voice</span><span class="zair-ops__bars zair-ops__bars--ai"><i style="--h:9"></i><i style="--h:1"></i><i style="--h:2"></i><i style="--h:3"></i><i style="--h:4"></i><i style="--h:5"></i><i style="--h:6"></i><i style="--h:7"></i><i style="--h:8"></i><i style="--h:9"></i><i style="--h:1"></i><i style="--h:2"></i><i style="--h:3"></i><i style="--h:4"></i><i style="--h:5"></i><i style="--h:6"></i><i style="--h:7"></i><i style="--h:8"></i><i style="--h:9"></i><i style="--h:1"></i><i style="--h:2"></i><i style="--h:3"></i><i style="--h:4"></i><i style="--h:5"></i><i style="--h:6"></i><i style="--h:7"></i><i style="--h:8"></i><i style="--h:9"></i></span></p>
					<p class="zair-ops__axis"><span>00:00</span><span>00:14</span><span>00:28</span><span>00:42</span></p>
				</div>
				<div class="zair-ops__panel zair-ops__panel--sources">
					<p class="zair-ops__title">Approved sources</p>
					<ul class="zair-ops__list">
						<li><i></i>northbridge.com/help</li>
						<li class="is-match"><i></i>Return &amp; exchange policy.pdf<b>Match</b></li>
						<li><i></i>FAQ · Orders &amp; shipping</li>
						<li><i></i>Store hours &amp; locations</li>
					</ul>
				</div>
				<div class="zair-ops__panel zair-ops__panel--intent">
					<p class="zair-ops__title">Intent detected</p>
					<p class="zair-ops__big">Return policy</p>
					<p class="zair-ops__meter"><span></span></p>
					<p class="zair-ops__meta"><span>Confidence</span><span>96%</span></p>
				</div>
				<div class="zair-ops__panel zair-ops__panel--steps">
					<p class="zair-ops__title">Reading instructions</p>
					<ol class="zair-ops__steps">
						<li class="is-done">Answer only from approved sources</li>
						<li class="is-active">Confirm the order details</li>
						<li>Offer a transfer to a person</li>
					</ol>
				</div>
				<div class="zair-ops__panel zair-ops__panel--routing">
					<p class="zair-ops__title">If the caller needs a person</p>
					<p class="zair-ops__pill">Billing <em>→</em> Accounts team</p>
					<p class="zair-ops__pill">Sales <em>→</em> Ext. 204</p>
					<p class="zair-ops__pill">After hours <em>→</em> Voicemail</p>
				</div>
				<div class="zair-ops__panel zair-ops__panel--sentiment">
					<p class="zair-ops__title">Caller sentiment</p>
					<svg viewBox="0 0 200 56" preserveAspectRatio="none"><path class="zair-ops__grid" d="M0 14H200M0 28H200M0 42H200"/><path class="zair-ops__line" d="M0 44 C20 42 30 36 46 38 S72 30 88 32 S118 20 134 22 S166 12 200 10"/></svg>
					<p class="zair-ops__meta"><span>Language · English</span><span>Positive ▲</span></p>
				</div>
				<span class="zair-ops__link zair-ops__link--l"><i></i></span>
				<span class="zair-ops__link zair-ops__link--r"><i></i></span>
			</div>
			<!-- Phone mockup: same device and app chrome as the homepage hero phone,
			     showing the example conversation from the current page. Decorative. -->
			<div class="zair-phone" aria-hidden="true">
				<span class="zair-phone__btn zair-phone__btn--a"></span><span class="zair-phone__btn zair-phone__btn--b"></span><span class="zair-phone__btn zair-phone__btn--c"></span>
				<div class="zair-phone__screen">
					<span class="zair-phone__notch"></span>
					<div class="zair-phone__head">
						<span class="zair-phone__back">{back}</span>
						<span class="zair-phone__avatar">{bubble}</span>
						<span class="zair-phone__who"><strong>Northbridge Outfitters</strong><span>AI Receptionist — 00:42</span></span>
						<span class="zair-phone__x">{xmark}</span>
						<span class="zair-phone__more"><i></i><i></i><i></i></span>
					</div>
					<div class="zair-phone__thread">
						<p class="zair-phone__event">9:00 AM</p>
						<p class="zair-phone__event zair-phone__event--call">{phone}Incoming call · Answered by AI</p>
						<p class="zair-msg zair-msg--ai">Hello, what can I help you with today?<small>9:00 AM</small></p>
						<div class="zair-msg-row"><span class="zair-phone__avatar zair-phone__avatar--sm zair-phone__avatar--caller">JM</span><p class="zair-msg zair-msg--caller">What’s your return policy?<small>9:00 AM</small></p></div>
						<p class="zair-msg zair-msg--ai">Unused items can be returned within 30 days with a receipt for a full refund, and exchanges are always free. <span class="zair-msg__link">Read more</span><small>9:01 AM</small></p>
						<p class="zair-msg zair-msg--ai">Is there anything else I can help you with today?<small>9:01 AM</small></p>
					</div>
					<div class="zair-phone__compose">
						<span class="zair-phone__plus">+</span>
						<span class="zair-phone__input">Type your message</span>
						<span class="zair-phone__tools">{smile}{send}</span>
					</div>
				</div>
			</div>
		</div>
	</div>
</div>

<main id="zair-content" tabindex="-1">

<!-- =====================================================================
     2: 24/7/365 RECEPTIONIST COVERAGE
     ===================================================================== -->
<section class="zair-coverage" aria-labelledby="zair-coverage-title">
	<!-- Dotted wave behind the cards, as on the Education page (vendor/zultys-wave.js) -->
	<div class="zair-coverage__wave" data-zair-wave aria-hidden="true"></div>
	<button class="zair-wave-toggle" type="button" data-zair-wave-toggle aria-label="Pause background animation" hidden></button>
	<div class="zair-container">
		<div class="zair-section-head" data-zair-reveal>
			<h2 class="zair-type-section" id="zair-coverage-title">24/7/365 Receptionist Coverage</h2>
			<p class="zair-type-lead zair-text-blue">No Turnover, No Sick Days, No Ongoing Training</p>
		</div>
		<div class="zair-coverage__grid">
{coverage}
		</div>
	</div>
</section>

<!-- =====================================================================
     3: ESPECIALLY IMPACTFUL FOR ORGANIZATIONS THAT...
     ===================================================================== -->
<section class="zair-orgs" aria-labelledby="zair-orgs-title">
	<div class="zair-container zair-orgs__inner">
		<!-- Back-end UI (interaction view) supplied by Zultys -->
		<figure class="zair-backend" data-zair-reveal>
			<picture>
				<source type="image/webp" srcset="{A}/img/backend-ui-900.webp 900w, {A}/img/backend-ui-1600.webp 1600w" sizes="(max-width: 900px) 100vw, 620px">
				<img src="{A}/img/backend-ui-900.webp" width="900" height="528" alt="Zultys AI Receptionist interaction view on a laptop, showing a call recording, its transcript with sentiment, and call details such as duration and customer satisfaction score" loading="lazy" decoding="async">
			</picture>
		</figure>
		<div data-zair-reveal style="--zair-reveal-delay:90ms">
			<h2 class="zair-type-section" id="zair-orgs-title">Zultys AI Receptionist Is Especially Impactful for Organizations That:</h2>
			<ul class="zair-checklist">
{orgs}
			</ul>
			<a class="zair-btn zair-btn--gradient" href="{DEMO}">Get a Demo</a>
		</div>
	</div>
</section>

<!-- =====================================================================
     4: CALL EXAMPLES (product images from the current page)
     ===================================================================== -->
<section class="zair-calls" aria-label="AI Receptionist call examples">
	<div class="zair-container zair-container--wide">
		<div class="zair-calls__panel">
{calls}
		</div>
	</div>
</section>

<!-- =====================================================================
     4b: VOICE DEMOS (Healthcare, Education, Automotive)
     ===================================================================== -->
<section class="zair-demos" aria-labelledby="zair-demos-title">
	<div class="zair-container zair-container--wide">
		<div class="zair-demos__head" data-zair-reveal>
			<h2 class="zair-type-section" id="zair-demos-title">Hear Zultys AI Receptionist Take the Call</h2>
			<p class="zair-demos__lead">Whatever your industry, AI Receptionist is personalized to your company: your hours, your policies, your team. Press play to hear it greet callers, answer from your approved sources, and hand off precisely when it should.</p>
		</div>
		<div class="zair-demos__grid">
{demos}
		</div>
	</div>
</section>

<!-- =====================================================================
     5: MINIMIZE RISK WHILE MAINTAINING ACCURACY
     ===================================================================== -->
<section class="zair-risk" aria-labelledby="zair-risk-title">
	<div class="zair-container zair-risk__inner">
		<div data-zair-reveal>
			<h2 class="zair-type-section" id="zair-risk-title">Minimize Risk While Maintaining Accuracy</h2>
			<p class="zair-risk__intro">Zultys AI Receptionist is practical, purpose-built AI designed to reduce risk; not create it; enabling AI adoption without customer anxiety about compliance or incorrect information.</p>
			<div class="zair-risk__points">
{risk}
			</div>
		</div>
		<figure class="zair-risk__photo" data-zair-reveal style="--zair-reveal-delay:90ms">
			{pic("minimize-risk", [800, 1400], "(max-width: 900px) 100vw, 540px", 800, 755, "Smiling man in a denim shirt holding his mobile phone beside an office window")}
		</figure>
	</div>
</section>

<!-- =====================================================================
     6: RESULTS
     ===================================================================== -->
<section class="zair-results" aria-labelledby="zair-results-title">
	<div class="zair-container zair-container--wide">
		<div class="zair-section-head" data-zair-reveal>
			<h2 class="zair-type-section" id="zair-results-title">Results That Improve Both Service and Efficiency</h2>
		</div>
		<div class="zair-results__grid">
{results}
		</div>
	</div>
</section>

<!-- =====================================================================
     CASE STUDIES (anonymous)
     ===================================================================== -->
<section class="zair-cases" aria-labelledby="zair-cases-title">
	<div class="zair-container zair-container--wide">
		<div class="zair-section-head" data-zair-reveal>
			<h2 class="zair-type-section" id="zair-cases-title">Businesses Rely on Zultys</h2>
			<p class="zair-cases__lead">From healthcare to home services, Zultys AI Receptionist lets organizations streamline their call handling process, to directly improve customer experience.</p>
		</div>
		<div class="zair-cases__grid">
{cases}
		</div>
	</div>
</section>

<!-- =====================================================================
     FAQ
     ===================================================================== -->
<section class="zair-faq" aria-labelledby="zair-faq-title">
	<div class="zair-container zair-faq__inner">
		<div class="zair-faq__intro" data-zair-reveal>
			<h2 class="zair-type-section" id="zair-faq-title">Frequently Asked Questions</h2>
			<p>Can’t find your answer? Our team is happy to help.</p>
			<a class="zair-btn zair-btn--outline-light" href="{REQUEST_DEMO}">Talk to an Expert</a>
		</div>
		<div class="zair-faq__list" data-zair-reveal style="--zair-reveal-delay:90ms">
{faq}
		</div>
	</div>
</section>

<!-- =====================================================================
     7: TEST DRIVE FORM (same design as the Z 23W Request a Quote form; staging only, not connected)
     ===================================================================== -->
<section class="zair-quote zair-on-dark" id="zair-test-drive" aria-labelledby="zair-quote-title">
	<div class="zair-container">
		<div class="zair-quote__inner">
			<div class="zair-quote__head" data-zair-reveal>
				<h2 class="zair-type-section" id="zair-quote-title">Test Drive Zultys AI Receptionist</h2>
				<p class="zair-quote__lead">Experience industry-specific AI receptionist workflows tailored to real business scenarios.</p>
				<p class="zair-quote__note">Fields marked with <span class="zair-field__req" aria-hidden="true">*</span><span class="zair-visually-hidden">an asterisk</span> are required.</p>
			</div>

			{form}

		</div>
	</div>
</section>

</main>

{footer}
</div>

<!-- Same file the site enqueues as assets/redesign/homepage-wave.js; skip this tag in WordPress if it is already loaded. -->
<script src="{A}/js/vendor/zultys-wave.js" defer></script>
<script src="{A}/js/zair.js" defer></script>
</body>
</html>
'''
    out = os.path.join(ROOT, "zultys-ai-receptionist", "index.html")
    open(out, "w").write(html)
    print(out, len(html))


if __name__ == "__main__":
    build()
