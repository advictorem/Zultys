# Zultys Unified Communications page (`/unified-communications`): integration notes

Staging route: `/unified-communications/` (file `unified-communications/index.html`, generated). Branch: `feature/unified-communications`.

## What is in the repo

| Path | Purpose |
|---|---|
| `tools/build_uc_page.py` | Builds the page. All copy, links, icons and the Module 4 arrangements are in this file. Header and footer come from the Z 23W template's staging shell (dark variant). |
| `tools/make_uc_layers.py` | Splits the supplied `Unified-Communications.png` into ten transparent layers plus `layers.json` (their positions). Prints a self-check comparing the re-stacked layers with the source. |
| `tools/tint_uc_laptop.py` | Gives the hero laptop a soft iMac-style blue: muted navy-to-blue lid, silver base with a light blue sheen. The screen is untouched. |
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
- Desktop and tablet use the artwork's own arrangement (as in the supplied PNG) on the light blue to lavender gradient. On desktop the artwork is drawn larger than its panel and breaks out past the panel's right edge (never past the viewport). The showcase sets the panel height (min 620px); the feature list scrolls inside the left column with an always-visible rail, a fade, and a "Scroll for more" button that pages the list (all hidden when the list is fully shown). Below 900px the list shows in full above the showcase. Phones use a portrait arrangement of the same layers; overlapping elements move together so the overlaps stay as supplied (`GROUPS` in the generator).
- Fills: where one element covers another, the hidden part of the lower layer is filled so no hole shows during the fade (white under the presence card and chat badge; a blurred continuation of the phone image under the two notices and the call badge). These areas are covered again once the entrance ends. No interface content was drawn.

## Image and video sources

| Module | Asset | Source |
|---|---|---|
| 1 Hero | ZAC laptop (blue-tinted body) + Mobile ZAC phone | Redesign assets `home-zac-teams.webp` (tinted by `tools/tint_uc_laptop.py`), `hero-phone-final.webp` |
| 4 | Ten layers | Supplied `Unified-Communications.png` |
| 5 AI | Photo of a man at a laptop + ZAC voicemail panel | Supplied images (redesign asset `d03cb.webp` and the voicemail screen) |
| 6 Case study | POA logo; doctor photo (phones); looping clip (768px and up) | Supplied `POA_horizontal-logo.png`, `Princeton-Orthopaedic-Associates-2026-Dr-Campell.jpg`, `POA-TECHNOLOGY.mp4` |
| 7 Cards | ZAC app icon beside the ZAC card title | Redesign asset `e521e.png` (ZAC page) |
| 7 Cards | ZAC laptop, Android + iPhone, Contact Center log on the blue-to-green panel gradient | Redesign assets `f0931.png`, `zac-android-ios-parity.webp`, `home-contact-center.webp` |

**Case-study video.** `video/poa-technology.mp4`: the supplied clip trimmed to 10.75 s (the fade to black at the end removed so the loop is seamless), audio removed, 1280px H.264, 618 KB (was 2.1 MB). It is muted, loops, has a poster frame, and loads only on screens 768px and wider (phones show the doctor photo and never download it). It plays only while on screen, stays paused for visitors with reduced motion, and has a small pause/play button (WCAG 2.2.2).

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
- **Hero body.** Shortened at the client's request to: "Calling, texting, team chat, conferencing, and Integrated Contact Center in one AI-enabled platform, so your teams can serve customers from anywhere."
- **Statistic colours.** The numbers use a light blue to lavender gradient set deep enough (#4a90d9 to #857fd2) for 3:1 contrast as large text; they fall back to plain text colour in Windows high-contrast mode.
- **Statistics.** 99.9999% uptime, 10+ years without a full cloud outage and 100% U.S.-based, award-winning support are marketing claims shown as supplied; they need business approval.
- **Fax line.** "Schedule, send, and receive secure faxes. Mailbox view keeps track." is kept as written; the second sentence needs an editorial finish.
- **Case study copy.** At the client's request the label reads "Healthcare Case Study", the headline is "Unifying Six Locations and Improving Customer Service" (six locations, per the approved change; the outline said eight), and "Healthcare Case Study: Zultys Unified Communications in Action" was removed.
- **Copy edits made.** Module 4 intro and Module 5 items use the wording from the approved brief (tidied versions of the outline). The outline's "ZAC Business Calling & Texting" is "Business Calling & Texting"; "feauturing" is corrected.
- **Deployment options.** Shown as names only (Cloud / Hosted, On-Premise, Virtualized, Hybrid / Hardware as a Service); no descriptions were supplied, so none were written.
- **Search icon.** The shared staging header has none, so none was added.
- **Testimonial slider.** Not built, as instructed.
