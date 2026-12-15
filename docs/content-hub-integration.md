# Content Hub: integration notes

Branch `feature/content-hub`. Staging route: `/content-hub/`.

## What drives each module

| Module | Source | Updates |
|---|---|---|
| 1 Featured Content | `featured` in `tools/content-hub.json`: slugs of any article or press release | Editor choice. Empty = the 4 most recent posts that have an image |
| 2 Recent Press Releases | WordPress `news` category, newest first (`press_releases.count`, now 8) | Automatic |
| 3 All Posts | Every published post (articles + press), 6 per page | Automatic |
| 4 Whitepapers | `whitepapers` in `tools/content-hub.json` | Editor list |
| 5 Featured Case Studies | `case_studies` in `tools/content-hub.json` (all 3 from the WordPress `case-studies` type) | Editor list |
| 6 Software Releases | `releases` in `tools/content-hub.json` → https://www.zultys.com/release/ | Editor link |
| 7 Brand Center | `brand_center` in `tools/content-hub.json` | "Visit Brand Center" destination pending |

Rebuild after any change: `python3 tools/build_content_hub.py`.

## CMS status

The page is **static**: posts come from the same WordPress snapshot as `/news-blog`
(`tools/news-data.json`, read from the public REST API on 8 Dec 2026), and the editorial
settings live in `tools/content-hub.json`. Nothing is connected live and nothing is written
to WordPress.

For production the same fields map onto WordPress without a second content store:

- Featured: an ACF options page with one "primary" post field and a reorderable "secondary"
  relationship field (max 3), or a `featured` taxonomy term plus menu order.
- Press releases / All Posts: `WP_Query` on the existing categories (server-side pagination).
- Whitepapers, case studies, Brand Center files: ACF repeaters on the same options page, each
  row with title, summary, file / URL and image. Case studies already exist as the
  `case-studies` post type (REST: `/wp-json/wp/v2/case-studies`).

## Decisions to confirm

- **All Posts includes press releases.** Only 6 authored articles exist, so an articles-only
  grid would be a single page. The current zultys.com/news-blog listing mixes both, so All
  Posts does too, with each card labelled *Article* or *Press Release*. Switch to articles only
  by filtering on type in `all_posts()`.
- **Topics** are the proposed set in `tools/news-taxonomy.json` (shared with `/news-blog`),
  still awaiting approval. WordPress has no tags.
- **Intro sentence** is the brief's suggestion, not approved copy.
- **Whitepaper 2 title**: the brief says "AI Receptionist: …"; the PDF cover says
  "AI Receptionists: …". The page uses the brief's wording.
- **Case-study summaries** are condensed from each case study's own Profile section.
- **Case-study photos** come from the redesign site (automotive, finance) and the staging
  site (POA). Logos are the case studies' featured images on zultys.com.

## Pending

- Brand Center: the "Visit Brand Center" button has no destination yet. It shows but is not a
  working link; set `brand_center.url` in `tools/content-hub.json` when the page exists.
- Only 3 case studies exist, so on desktop all fit and the arrows hide themselves; they appear
  on tablet and phone, or as soon as a 4th study is added.

## Found while auditing (not changed)

- The Princeton Orthopaedic case study page on zultys.com opens with a quote from
  Bret Bonnet of Quality Logo Products, which belongs to a different customer.
- Both whitepaper PDFs are large (20 MB and 13 MB); compressed versions would download faster.

## Links

Articles and press releases open the redesigned templates under `/news-blog/`, whose canonical
tags point at the existing zultys.com URLs. Case studies, whitepapers and software releases link
straight to zultys.com. The hub's canonical is the intended `https://www.zultys.com/content-hub/`;
staging is served `noindex`.

## Case study pages

`tools/build_case_studies.py` builds `/case-studies/<slug>/` from `tools/case-studies.json`
(currently Princeton Orthopaedic Associates). Copy comes from the revised case-study PDF
(Nov 2026), which says **seven** locations; the zultys.com page says six and the Unified
Communications page says eight. The web page's Quality Logo Products quotes are not used.
The header photo is from princetonorthopaedic.com: confirm POA's permission before launch.
Canonical: the existing zultys.com URL.
