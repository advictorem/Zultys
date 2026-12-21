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

The FILTER BY menu lists the original WordPress `product` terms exactly as tagged on
zultys.com/release: ZAC, Mobile ZAC, MX Release, MX Report, MX Web Administrator, ZAC for Teams,
Zultys for Outlook, LDAP, AI Receptionist. Nothing is added, merged or renamed;
`tools/release-taxonomy.json` only sets the menu order. The ten Other Release Notes entries have
no terms on zultys.com, so a category filter never matches them (search, year and sort do).

Counts: ZAC 11, Mobile ZAC 7, MX Release 5, MX Report 2, MX Web Administrator 1, ZAC for Teams 2,
Zultys for Outlook 1, LDAP 1, AI Receptionist 1.

## Behaviour

* Layout: search on its own row, centred; below it Filter By (left), Sort (one arrow button that switches newest / oldest) and Year (right). No result count is shown
  (a screen-reader-only status still announces it).
* Filter By is a menu of checkboxes; several can be checked and a release tagged with any of
  them matches. Search matches title, versions, terms, excerpt and full body text; all words
  must match. Version-like words match whole version parts (`10.2` finds 10.2.4, not 10.20).
* URL keys: `?search=`, `?category=zac,mobile-zac`, `?year=`, `?sort=oldest`. Back/Forward
  restore the view. The canonical URL stays `https://www.zultys.com/release/`.
* One horizontal blue module for every release (copy left, artwork right, tags top right);
  "Latest Release" label on the newest only. Seven show first, then "Load More Releases".
  On phones the artwork is hidden and the description is cut to two lines.
* Other Release Notes: all years open by default, Collapse All / Expand All.
* "Subscribe via RSS" links to the existing WordPress feed, https://www.zultys.com/release/feed/.

## Interior pages

* `/release/<slug>/` — one page per release (17), in the Blog & News article layout
  (`bn.page`, news.css). Body text and images are the published WordPress content, cleaned of
  builder markup only; body images load from zultys.com. Canonical = the zultys.com URL.
* `/archived-versions-of-zac/` — same layout, content copied from the WordPress page. Download
  links still point to mirror.zultys.biz; no binaries are hosted on Vercel.
* The ten older entries link to their existing redesigned pages under `/news-blog/press/`.

## Artwork

The official featured image of each release. The newest (Phones.png, MX 19.0.20) ships on a
flat light-gray background; the build makes that background transparent so the devices sit on
the blue module like the rest. ZAC 9.4.15 and 9.4.11 share one official image in WordPress.

## Open items

* Approve the suggested intro copy.
* Approve linking the Content Hub "View Software Releases" button to `/release/`.
