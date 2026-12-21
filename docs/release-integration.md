# Software Releases page (`/release/`)

Redesign of https://www.zultys.com/release/ for the staging site. Branch: `feature/software-releases`.

## Files

| File | Role |
|---|---|
| `tools/fetch_releases.py` | Reads WordPress (read only) and writes `tools/releases-data.json` |
| `tools/releases-data.json` | Snapshot: 17 `release` posts + 10 "Other Release Notes" entries |
| `tools/release-taxonomy.json` | The seven filter categories, WordPress term mapping, verified additions |
| `tools/build_release_page.py` | Builds `release/index.html`, artwork and the search index |
| `assets/release/css/release.css` | Page styles, scoped to `.zrel` |
| `assets/release/js/release.js` | Search, filters, sort, URL state, Load More, accordion |
| `assets/release/data/search-index.json` | Release body text, fetched on the first search |
| `assets/release/img/` | Release artwork (WebP, 640 and 1200 wide) |

Refresh: `python3 tools/fetch_releases.py && python3 tools/build_release_page.py`

## WordPress content source

* `GET /wp-json/wp/v2/release` — the `release` post type that feeds zultys.com/release
  (17 posts on 2026-12-21). Titles, dates, excerpts, body text and links are copied as published.
* `GET /wp-json/wp/v2/product` — the release taxonomy: ZAC, Mobile ZAC, MX Release, MX Report,
  ZAC for Teams, Zultys for Outlook, LDAP, MX Web Administrator, AI Receptionist. Kept on each
  record as `products` (source metadata) and shown nowhere as-is.
* `GET /wp-json/wp/v2/media` — featured images. One (Enterprise Release 18.4, media 2693) is
  not public through the API; its image is taken from the `<img>` on zultys.com/release.
* "Other Release Notes" is page content, not release posts: ten links to older news posts.
  The fetch reads their titles, printed dates and links from the page HTML and their body text
  from `/wp-json/wp/v2/posts?slug=…` (for search only).
* "View ZAC Versions" links to https://www.zultys.com/archived-versions-of-zac/ (the link on the
  current page). Nothing is downloaded or hosted on Vercel.

**Status: static snapshot.** The page does not call WordPress at runtime. New releases appear
after re-running the two commands above. For production the same fields map directly onto the
`release` post type and `product` taxonomy, so the page can be rendered by the WordPress theme
(or the build can run on publish) with no separate database.

## Categories

The seven filters are mapped from the WordPress `product` terms:

| Filter | WordPress terms |
|---|---|
| ZAC | ZAC |
| Mobile ZAC | Mobile ZAC |
| MX Release | MX Release |
| AI Tools | AI Receptionist |
| MX Report | MX Report |
| Integrations | ZAC for Teams, Zultys for Outlook, LDAP |
| MX Admin | MX Web Administrator |

Additions made after reading the release text (each with the reason in `release-taxonomy.json`):

* MX Release 19.0 & ZAC 10.0.10 — AI Tools (AI captions, transcription, sentiment) and MX Admin
  (expanded Web Admin configuration).
* Mobile ZAC 2.2 — AI Tools.
* ZAC 9.4.15 and ZAC 9.4.11 — Integrations (Flex / Flex Plus CRM, Zoho click-to-dial, SAML SSO).
* Release 18, ZAC 9, Web Admin & Updated MX Report — MX Report (in the title, missing from the terms).
* The ten older entries have no terms; their categories are set from their titles and text.

Reviewed and **not** added (for an editor to decide): Yealink headset EHS (ZAC 10.2.4) as an
integration; AI Receptionist's business-system integrations; Release 18.4's Entra ID / SCIM
provisioning as MX Admin.

Resulting counts: ZAC 17, Mobile ZAC 7, MX Release 11, AI Tools 3, MX Report 6, Integrations 5, MX Admin 3.

## Behaviour

* Search, category, year and sort combine and apply to both the release modules and Other
  Release Notes. Search matches title, versions, products, categories, excerpt and full body
  text; all words must match. Version-like words match whole version parts: `10.2` finds
  10.2.4, not 10.20; `19` does not match 2019.
* URL keys: `?search=`, `?category=` (zac, mobile-zac, mx-release, ai-tools, mx-report,
  integrations, mx-admin), `?year=`, `?sort=oldest`. Back/Forward restore the view. The
  canonical URL stays `https://www.zultys.com/release/`.
* Newest first: the first matching release shows as the large module ("Latest Release" label
  only on the newest release overall), then six cards, then "Load More Releases" (6 at a time).
* Other Release Notes: years collapsed by default; while filtering, years with matches open and
  the rest hide. Expand All / Collapse All as on the Enhanced Bundles page.
* Every release is in the HTML, so the full list shows without JavaScript and to crawlers.

## Links

Every release links to its existing page on zultys.com (unchanged URLs). Release-note detail
pages are not rebuilt. The ten older entries also have redesigned copies under
`/news-blog/press/` on this staging site; the page links to the zultys.com originals.

## Artwork

The official featured image of each release. The newest (Phones.png, MX 19.0.20) ships on a
flat light-gray background; the build makes that background transparent so the devices sit on
the blue module like the rest. ZAC 9.4.15 and 9.4.11 share one official image in WordPress.

## Open items

* Approve the suggested intro copy.
* Confirm the category additions above and decide the three "not added" candidates.
* Approve linking the Content Hub "View Software Releases" button to `/release/` (changed on this branch).
* Production approval.
