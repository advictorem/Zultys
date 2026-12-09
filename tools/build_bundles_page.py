#!/usr/bin/env python3
"""Build bundles/index.html (the Zultys User Bundles comparison page).

Usage: python3 tools/build_bundles_page.py

- Comparison data comes from tools/bundles-data.json (checked against the
  proposal PDFs by tools/validate_bundles_data.py). Nothing about the
  matrices is written by hand in this file.
- The header and footer are taken from the Z 23W template's staging shell,
  so the announcement text, navigation and footer links have one source.
  The header gets a page-only light variant (class zbun-header--light);
  the Z 23W page is not touched.
"""
import html
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SITE = "https://zultysredesdev.wpenginepowered.com"
QUOTE = SITE + "/get-a-quote/"
DEMO = SITE + "/request-demo/"

TITLE = "Zultys User Bundles | Compare Classic &amp; Enhanced Options"
DESCRIPTION = ("Compare Zultys Classic and Enhanced user bundles, explore phone system, unified "
               "communications, AI, and integration features, and find the right option for your business.")
INTRO = ("Find the right combination of communications capabilities for your business. Explore Zultys "
         "Classic and Enhanced user bundles, compare features, and choose the options that fit your "
         "team’s needs.")

CHECK = ('<svg class="zbun-check" viewBox="0 0 20 20" aria-hidden="true"><circle cx="10" cy="10" r="10" fill="currentColor" opacity=".14"/>'
         '<path d="M5.6 10.4l2.9 2.9 5.9-6.3" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>')
CHEVRON = ('<svg class="zbun-chevron" viewBox="0 0 12 7" aria-hidden="true"><path d="M1 1l5 5 5-5" fill="none" '
           'stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>')

# What each source marker means to a reader. The PDFs carry no legend, so the
# "$" wording is ours and needs Zultys approval (see the integration doc).
LEGEND = [("yes", "Included"), ("usd", "Available at additional cost"), ("no", "Not included")]


def esc(text):
    return html.escape(text, quote=True)


def shell_parts():
    """Header and footer blocks from the Z 23W template's staging shell."""
    tpl = open(os.path.join(HERE, "z23w-page.template.html"), encoding="utf-8").read()
    blocks = re.findall(r"<!-- STAGING SHELL:[^>]*-->\n(.*?)\n\s*<!-- /STAGING SHELL -->", tpl, re.S)
    if len(blocks) != 2:
        raise SystemExit("Expected a header and a footer staging-shell block in the Z 23W template")
    header, footer = blocks
    swaps = [
        ('class="z23w-shell-header"', 'class="z23w-shell-header zbun-header--light"'),
        ('<img src="/assets/z23w/icons/zultys-logo-white.svg" width="113" height="22" alt="Zultys">',
         '<img src="/assets/bundles/icons/zultys-logo-color.png" width="136" height="25" alt="Zultys">'),
        ("/assets/z23w/icons/caret.svg", "/assets/z23w/icons/caret-navy.svg"),
        ("/assets/z23w/icons/phone.svg", "/assets/bundles/icons/phone-navy.svg"),
        ("/assets/z23w/icons/close.svg", "/assets/bundles/icons/close-navy.svg"),
        ('href="#z23w-quote"', f'href="{QUOTE}"'),
    ]
    for old, new in swaps:
        if old not in header:
            raise SystemExit(f"Header no longer contains: {old}")
        header = header.replace(old, new)
    return header, footer


def note_link(family, mark):
    notes = {n["mark"]: i for i, n in enumerate(family["footnotes"], 1)}
    text = next(n["text"] for n in family["footnotes"] if n["mark"] == mark)
    return (f'<sup class="zbun-mark"><a href="#zbun-fn-{family["id"]}-{notes[mark]}" '
            f'aria-label="Footnote: {esc(text)}">{mark}</a></sup>')


def cell(family, value):
    m = re.match(r"^(•|\$)?(\**)$", value)
    if not m:
        raise SystemExit(f"Unknown cell value {value!r}")
    marker, stars = m.group(1), m.group(2)
    note = note_link(family, stars) if stars else ""
    if marker == "•":
        return f'<td><span class="zbun-status zbun-status--yes">{CHECK}<span class="z23w-visually-hidden">Included</span>{note}</span></td>'
    if marker == "$":
        return (f'<td><span class="zbun-status zbun-status--usd"><span aria-hidden="true">$</span>'
                f'<span class="z23w-visually-hidden">Available at additional cost</span>{note}</span></td>')
    return '<td><span class="zbun-status zbun-status--no"><span aria-hidden="true">—</span><span class="z23w-visually-hidden">Not included</span></span></td>'


def table(family, first):
    fid = family["id"]
    out = [f'<table class="zbun-table">',
           f'<caption class="z23w-visually-hidden">{esc(family["label"])} bundles: features included with '
           f'{esc(", ".join(family["packages"][:-1]))} and {esc(family["packages"][-1])}</caption>',
           '<colgroup><col class="zbun-col-feature"><col><col><col></colgroup>',
           '<thead><tr><th scope="col" class="zbun-th-feature">Features</th>'
           + "".join(f'<th scope="col">{esc(p)}</th>' for p in family["packages"]) + "</tr></thead>"]
    for i, cat in enumerate(family["categories"]):
        collapsed = "" if i == 0 else " data-zbun-collapsed"
        out.append(f'<tbody data-zbun-cat="{cat["id"]}"{collapsed}>')
        out.append(f'<tr class="zbun-cat"><th colspan="4" scope="colgroup"><button class="zbun-cat__btn" type="button" '
                   f'aria-expanded="{"true" if i == 0 else "false"}" data-zbun-cat-toggle>'
                   f'<span class="zbun-cat__name">{esc(cat["name"])}</span>'
                   f'{CHEVRON}</button></th></tr>')
        for f in cat["features"]:
            # A footnote mark that the source PDF prints beside the checkmarks is shown once,
            # beside the feature name, when every marked cell in the row carries the same mark.
            mark, cells = f["note"], f["cells"]
            stars = {v.lstrip("•$") for v in cells if "*" in v}
            if not mark and len(stars) == 1:
                mark, cells = stars.pop(), [v.rstrip("*") for v in cells]
            note = note_link(family, mark) if mark else ""
            out.append(f'<tr class="zbun-row"><th scope="row">{esc(f["name"])}{note}</th>'
                       + "".join(cell(family, v) for v in cells) + "</tr>")
        out.append("</tbody>")
    out.append("</table>")
    notes = "".join(f'<li id="zbun-fn-{fid}-{i}"><span class="zbun-notes__mark">{n["mark"]}</span> {esc(n["text"])}</li>'
                    for i, n in enumerate(family["footnotes"], 1))
    hidden = "" if first else " hidden"
    return (f'<div class="zbun-panel" id="zbun-panel-{fid}" role="tabpanel" aria-labelledby="zbun-tab-{fid}" data-zbun-panel="{fid}"{hidden}>\n'
            f'<div class="zbun-scroll" data-zbun-scroll><div class="zbun-scroll__inner" role="region" tabindex="0" '
            f'aria-label="{esc(family["label"])} bundle comparison table">\n'
            + "\n".join(out) + "\n</div></div>\n"
            f'<ul class="zbun-notes" aria-label="{esc(family["label"])} bundle footnotes">{notes}</ul>\n</div>')


def build():
    data = json.load(open(os.path.join(HERE, "bundles-data.json"), encoding="utf-8"))
    families = data["families"]
    header, footer = shell_parts()
    tabs = "".join(
        f'<button class="zbun-toggle__tab" type="button" role="tab" id="zbun-tab-{f["id"]}" '
        f'aria-controls="zbun-panel-{f["id"]}" aria-selected="{"true" if i == 0 else "false"}" '
        f'{"" if i == 0 else "tabindex=\"-1\" "}data-zbun-tab="{f["id"]}">{esc(f["label"])}</button>'
        for i, f in enumerate(families))
    legend = "".join(
        f'<li><span class="zbun-status zbun-status--{k}" aria-hidden="true">{CHECK if k == "yes" else ("$" if k == "usd" else "—")}</span>{esc(label)}</li>'
        for k, label in LEGEND)
    panels = "\n".join(table(f, i == 0) for i, f in enumerate(families))
    ids = json.dumps([f["id"] for f in families])

    page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{TITLE}</title>
<meta name="description" content="{esc(DESCRIPTION)}">
<meta name="robots" content="noindex, nofollow">
<link rel="icon" href="/assets/z23w/icons/favicon.svg" type="image/svg+xml">
<!-- Before first paint: mark that scripts run (so collapsed groups can hide) and
     apply ?bundle=classic|enhanced so a deep link opens on the right table. -->
<script>(function(d){{d.classList.add('zbun-js');var b=new URLSearchParams(location.search).get('bundle');if({ids}.indexOf(b)>-1)d.setAttribute('data-zbun-bundle',b)}})(document.documentElement)</script>
<link rel="preconnect" href="https://use.typekit.net" crossorigin>
<!-- Proxima Nova: the same Adobe Fonts kit the Zultys site loads -->
<link rel="stylesheet" href="https://use.typekit.net/gid7nhu.css">
<!-- Shared design system (tokens, type, buttons) and the staging header/footer -->
<link rel="stylesheet" href="/assets/z23w/css/z23w.css">
<link rel="stylesheet" href="/assets/z23w/css/staging-shell.css">
<!-- This page only -->
<link rel="stylesheet" href="/assets/bundles/css/bundles.css">
</head>
<body>
<div class="z23w zbun" id="zbun-page">
<a class="z23w-skip-link" href="#zbun-content">Skip to main content</a>

<!-- STAGING SHELL: header, light variant for this page (replace with the global Zultys header) -->
{header}
<!-- /STAGING SHELL -->

<main id="zbun-content">

<!-- =====================================================================
     1: CLASSIC / ENHANCED TOGGLE + INTRODUCTION
     ===================================================================== -->
<section class="zbun-intro">
	<div class="z23w-container">
		<h1 class="z23w-type-section zbun-intro__title">Zultys User Bundles</h1>
		<p class="zbun-intro__lead">{esc(INTRO)}</p>
		<div class="zbun-toggle" role="tablist" aria-label="Bundle family" data-zbun-toggle>{tabs}</div>
	</div>
</section>

<!-- =====================================================================
     2: COMPARISON (one table per bundle family; the toggle shows one)
     Generated from tools/bundles-data.json.
     ===================================================================== -->
<section class="zbun-compare" aria-label="Bundle comparison">
	<div class="z23w-container">
		<div class="zbun-toolbar">
			<ul class="zbun-legend" aria-label="Key">{legend}</ul>
			<button class="zbun-expand" type="button" data-zbun-expand-all><svg class="zbun-expand__icon" viewBox="0 0 16 16" aria-hidden="true"><path d="M4 3l4 4 4-4M4 9l4 4 4-4" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/></svg><span data-zbun-expand-label>Expand all</span></button>
		</div>
		<p class="zbun-swipe" aria-hidden="true">Swipe sideways to compare all three bundles</p>
{panels}
	</div>
</section>

<!-- =====================================================================
     3: CLOSING CALL TO ACTION
     ===================================================================== -->
<section class="zbun-cta" aria-labelledby="zbun-cta-title">
	<div class="z23w-container z23w-container--wide">
		<div class="zbun-cta__card">
			<h2 class="z23w-type-section zbun-cta__title" id="zbun-cta-title">Find the Right Bundle for Your Business</h2>
			<p class="zbun-cta__lead">Our team can help you explore the options and choose the communications capabilities that fit your organization.</p>
			<p class="zbun-cta__actions">
				<a class="z23w-btn z23w-btn--gradient" href="{QUOTE}">Get a Quote</a>
				<a class="z23w-btn z23w-btn--outline-dark" href="{DEMO}">Book Demo</a>
			</p>
		</div>
	</div>
</section>

</main>

<!-- STAGING SHELL: footer (replace with the global Zultys footer) -->
{footer}
<!-- /STAGING SHELL -->
</div>

<script src="/assets/bundles/js/bundles.js" defer></script>
</body>
</html>
"""
    out = os.path.join(ROOT, "bundles", "index.html")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, "w", encoding="utf-8").write(page)
    print(len(page), "bytes ->", os.path.relpath(out, ROOT))


if __name__ == "__main__":
    build()
