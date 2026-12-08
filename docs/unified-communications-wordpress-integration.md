# Zultys Unified Communications page (`/unified-communications`): integration notes

Staging route: `/unified-communications/` (file `unified-communications/index.html`, generated). Branch: `feature/unified-communications`.

## What is in the repo

| Path | Purpose |
|---|---|
| `tools/build_uc_page.py` | Builds the page. All copy, links, icons and the Module 4 arrangements are in this file. Header and footer come from the Z 23W template's staging shell (dark variant). |
| `tools/make_uc_layers.py` | Splits the supplied `Unified-Communications.png` into ten transparent layers plus `layers.json` (their positions). Prints a self-check comparing the re-stacked layers with the source. |
| `tools/process_uc_assets.py` | Trims, resizes and converts the other images to WebP. Source file names (existing redesign assets) are listed in the script. |
| `assets/unified-communications/css/uc.css` | Page styles, scoped to `.zuc`; loads after `assets/z23w/css/z23w.css` and reuses its tokens, type roles, hero gradient and buttons. |
| `assets/unified-communications/js/uc.js` | Scroll reveals and the one-time start of the Module 4 entrance. No content. |
| `assets/unified-communications/img/` | Page images; `img/layers/` holds the Module 4 layers. |

Rebuild: `python3 tools/build_uc_page.py`. The source artwork is not kept in the repo.

## Moving it into WordPress

- Ship `uc.css`, `uc.js`, `assets/unified-communications/img/` and everything from the hero's inner container through `</main>`. Keep the wrapper classes `z23w zuc`.
- Do not ship `staging-shell.css` or the blocks marked `STAGING SHELL`. The page uses the standard dark header over the hero gradient, not the light variant made for `/bundles`.
- Keep the one-line script in `<head>` (`zuc-js`): reveals and the Module 4 layers are hidden only when scripts run, so nothing is lost without them.
- Remove the `noindex` meta and header at launch.

## Module 4 (feature list + layered showcase)

- The nine features are a plain list: no links, buttons, tabs or ARIA roles.
- The showcase is ten `<img>` layers inside `.zuc-stage` (`role="img"` with one description; the layers have empty `alt`). CSS holds each layer's final position and delay (`--i` × 140ms, 620–720ms ease-out, 24px rise). `uc.js` sets `data-zuc-stage="in"` once, when 30% of the stage is on screen; nothing moves afterwards. With reduced motion the composition shows complete at once.
- Order: desktop window, phone, presence card, recording notice, transcription notice, call badge, chat badge, voicemail, fax, sparkles.
- Two arrangements, both from the same layers: the artwork's own landscape layout (tablets, 768–900px) and a portrait layout (beside the list on desktop, and on phones). In the portrait layout, elements that overlap in the artwork (presence card and chat badge on the window; notices and call badge on the phone) are scaled and moved together as a group so the overlaps stay as supplied. Groups and scales are `GROUPS` in the generator.
- Fills: where one element covers another, the hidden part of the lower layer is filled so no hole shows during the fade (white under the presence card and chat badge; a blurred continuation of the phone image under the two notices and the call badge). These areas are covered again once the entrance ends. No interface content was drawn.

## Image sources

| Module | Image | Source |
|---|---|---|
| 1 Hero | ZAC on a laptop + Mobile ZAC phone (two layers) | Redesign assets `home-zac-teams.webp`, `hero-phone-final.webp` |
| 4 | Ten layers | Supplied `Unified-Communications.png` |
| 5 AI | Call screen with a live caption | Redesign asset `home-ai-289c6.webp` |
| 6 Case study | Healthcare professional at a laptop | Redesign asset `home-industry-a57b0.webp` (stock image, not a photo of the customer) |
| 7 Cards | ZAC laptop, Android + iPhone, Contact Center log | Redesign assets `f0931.png`, `zac-android-ios-parity.webp`, `home-contact-center.webp` |

## Links (all checked, HTTP 200)

- Schedule Demo: `https://www.zultys.com/request-demo/`
- Review UC Brochure: `https://www.zultys.com/wp-content/uploads/2026/11/96-35111-Zultys-Unified-Communication-Brochure-w45W.pdf` (the current brochure in the Product Flyers & Brochures library; opens in a new tab). The obsolete URL in the outline is not used.
- Talk to a Deployment Expert, Contact Sales: `https://www.zultys.com/contact-us/`
- Learn About HaaS: `https://www.zultys.com/hardware-as-a-service/`
- Read Customer Story: `https://www.zultys.com/case-studies/princeton-orthopaedic-associates/`
- Explore ZAC / Mobile ZAC: `https://www.zultys.com/zac-and-mobile-zac`; Explore Contact Center: `https://www.zultys.com/integrated-contact-center`
- Learn More About Zultys AI: `https://www.zultys.com/zultys-ai-receptionist/` (see below)

## For Zultys to confirm

- **AI destination.** zultys.com has no general Zultys AI page (`/zultys-ai/` redirects to a release note and `/ai-functionalities/` is a legal terms page), so "Learn More About Zultys AI" goes to the AI Receptionist page. Change `AI` in the generator if a better destination exists.
- **Statistics.** 99.9999% uptime, 10+ years without a full cloud outage and 100% U.S.-based, award-winning support are marketing claims shown as supplied; they need business approval.
- **Fax line.** "Schedule, send, and receive secure faxes. Mailbox view keeps track." is kept as written; the second sentence needs an editorial finish.
- **Six locations.** The case study says six locations in the subhead and the body, per the approved change (the outline PDF said eight).
- **Copy edits made.** Module 4 intro and Module 5 items use the wording from the approved brief (tidied versions of the outline). The outline's "ZAC Business Calling & Texting" is "Business Calling & Texting"; "feauturing" is corrected.
- **Deployment options.** Shown as names only (Cloud / Hosted, On-Premise, Virtualized, Hybrid / Hardware as a Service); no descriptions were supplied, so none were written.
- **Search icon.** The shared staging header has none, so none was added.
- **Testimonial slider.** Not built, as instructed.
