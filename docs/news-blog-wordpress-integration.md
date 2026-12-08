# Blog & News: WordPress integration notes

Branch `feature/blog-news-redesign`. Staging routes: `/news-blog/`, `/news-blog/articles/<slug>/`, `/news-blog/press/<slug>/`.

## Content source: a snapshot, not a live CMS connection

The staged pages are **static**. `tools/fetch_news_content.py` read the public WordPress REST API
(`https://www.zultys.com/wp-json/wp/v2/posts`, read only) on 2026-12-08 and saved 41 published posts to
`tools/news-data.json`. `tools/build_news_pages.py` turns that file into HTML. A post published or edited in
WordPress after that date does not appear until the two scripts are run again. Nothing was written to WordPress.

Titles, dates, body copy, images and alt text are used exactly as WordPress supplies them. No article was
rewritten, and no date, author, image or description was invented.

- **Type** comes from the existing WordPress categories: `blog` (6 posts) = Authored Articles, `news` (35) = Press & Company News.
- **Author**: the API exposes no writer data (the users endpoint is closed, and the stored author is the person who
  uploaded the post). A byline is shown only where the post itself opens with a "By Name, Title" line. That is one article.
  The others show no author rather than a guessed one.
- **Images**: all 6 articles have a featured image; 3 of 35 press posts do. Press pages without one are text only.
- **Excerpt**: the opening sentences of the post, cut at a sentence end.
- **Syndicated content**: the HIPAA article states it was first published by ChannelVision Magazine; the page says so and links to it.
- **Press PDFs**: none exist, so none are offered. Print uses the print stylesheet.

For production, the same templates should be fed by WordPress directly (theme templates or a build that runs on
publish), so `news-data.json` does not become a second permanent content store.

## Needs approval: topics and categories

WordPress has only the two categories above and no tags, so the filter labels are a **proposal** held in
`tools/news-taxonomy.json` (one line per post, easy to edit). Once approved they should be created as real
WordPress categories or tags. Featured articles are not flagged anywhere yet; the page falls back to the three
most recent articles that have images. Add slugs to `featured` in the same file to choose them.

## URLs, canonicals and redirects

Today every post lives at the site root (`https://www.zultys.com/<slug>/`). Nothing has been changed there.
On staging, each detail page's canonical tag, share links, email link and structured data point at that existing
live URL, and the whole staging site is served with `noindex`, so no duplicate indexable copy exists.

Two options at launch:

1. **Keep the existing root URLs** (no redirects, no SEO risk) and only apply the new templates.
2. **Move to the sectioned URLs** below, with a 301 from each old URL and canonicals switched to the new ones.

Proposed map for option 2 (not applied):

| Published | Current URL | Proposed URL | Proposed topic |
|---|---|---|---|
| 2026-11-05 | `/securing-business-communications-why-modern-tls-encryption-matters-more-than-ever/` | `/news-blog/articles/securing-business-communications-why-modern-tls-encryption-matters-more-than-ever/` | Security & Compliance |
| 2026-08-04 | `/zultys-recognized-with-2026-visionary-spotlight-award-for-customer-service/` | `/news-blog/press/zultys-recognized-with-2026-visionary-spotlight-award-for-customer-service/` | Awards & Recognition |
| 2026-06-26 | `/zultys-to-celebrate-top-channel-partners-at-2027-circle-of-excellence-in-punta-de-mita/` | `/news-blog/press/zultys-to-celebrate-top-channel-partners-at-2027-circle-of-excellence-in-punta-de-mita/` | Events & Milestones |
| 2026-04-09 | `/zultys-introduces-ai-powered-productivity-tools-with-latest-release-19-and-launches-new-zultys-ai-receptionist-product/` | `/news-blog/press/zultys-introduces-ai-powered-productivity-tools-with-latest-release-19-and-launches-new-zultys-ai-receptionist-product/` | Product Releases |
| 2025-10-09 | `/zultys-peter-gasparro-earns-back-to-back-recognition-as-midwest-regional-channel-manager-of-the-year/` | `/news-blog/press/zultys-peter-gasparro-earns-back-to-back-recognition-as-midwest-regional-channel-manager-of-the-year/` | Awards & Recognition |
| 2025-09-09 | `/how-zultys-supports-hipaa-compliance-and-why-it-matters-for-partners/` | `/news-blog/articles/how-zultys-supports-hipaa-compliance-and-why-it-matters-for-partners/` | Security & Compliance |
| 2025-08-18 | `/zultys-earns-classlink-telephony-certification-expanding-opportunities-in-education-and-sled-markets/` | `/news-blog/press/zultys-earns-classlink-telephony-certification-expanding-opportunities-in-education-and-sled-markets/` | Company Announcements |
| 2025-06-16 | `/zultys-enterprise-release-18-4-zac-9-4-mobile-zac-1-4-built-for-scale-designed-for-simplicity-2/` | `/news-blog/press/zultys-enterprise-release-18-4-zac-9-4-mobile-zac-1-4-built-for-scale-designed-for-simplicity-2/` | Product Releases |
| 2025-04-04 | `/zultys-announces-hardware-as-a-service-offering-at-channel-partners-conference-and-expo/` | `/news-blog/press/zultys-announces-hardware-as-a-service-offering-at-channel-partners-conference-and-expo/` | Product Releases |
| 2024-11-21 | `/zultys-delivers-powerful-release-18-2-with-new-integrations-and-application-enhancements/` | `/news-blog/press/zultys-delivers-powerful-release-18-2-with-new-integrations-and-application-enhancements/` | Product Releases |
| 2024-11-21 | `/zultys-18-2-system-release-application-updates-and-new-outlook-teams-integrations/` | `/news-blog/press/zultys-18-2-system-release-application-updates-and-new-outlook-teams-integrations/` | Product Releases |
| 2024-04-09 | `/innovative-leap-in-unified-communications-zultys-announces-major-update-with-release-18-zac-9-mobile-zac-web-admin-mx-report/` | `/news-blog/press/innovative-leap-in-unified-communications-zultys-announces-major-update-with-release-18-zac-9-mobile-zac-web-admin-mx-report/` | Product Releases |
| 2024-04-09 | `/mobile-zac-our-new-iphone-android-app/` | `/news-blog/press/mobile-zac-our-new-iphone-android-app/` | Product Releases |
| 2024-04-09 | `/elevating-the-user-experience-with-release-18-zac-9-web-admin-updated-mx-report/` | `/news-blog/press/elevating-the-user-experience-with-release-18-zac-9-web-admin-updated-mx-report/` | Product Releases |
| 2024-01-23 | `/zultys-welcomes-new-area-sales-director-to-propel-growth-and-enhance-market-presence/` | `/news-blog/press/zultys-welcomes-new-area-sales-director-to-propel-growth-and-enhance-market-presence/` | Company Announcements |
| 2023-08-08 | `/how-to-modernize-your-phone-system-without-losing-any-critical-capabilities/` | `/news-blog/articles/how-to-modernize-your-phone-system-without-losing-any-critical-capabilities/` | Business Communications |
| 2023-04-10 | `/zac-8-4-23-now-available-for-download/` | `/news-blog/press/zac-8-4-23-now-available-for-download/` | Product Releases |
| 2022-07-19 | `/zultys-receives-2022-unified-communications-product-of-the-year-award/` | `/news-blog/press/zultys-receives-2022-unified-communications-product-of-the-year-award/` | Awards & Recognition |
| 2022-06-16 | `/zultys-signs-on-as-a-gold-sponsor-for-itexpo-2022-the-techsupershow/` | `/news-blog/press/zultys-signs-on-as-a-gold-sponsor-for-itexpo-2022-the-techsupershow/` | Events & Milestones |
| 2022-05-17 | `/zultys-announces-strategic-partnership-with-jenne-cloud-services-brokerage/` | `/news-blog/press/zultys-announces-strategic-partnership-with-jenne-cloud-services-brokerage/` | Partnerships |
| 2022-04-12 | `/keep-your-teams-inspired-and-your-clients-happy-from-anywhere/` | `/news-blog/articles/keep-your-teams-inspired-and-your-clients-happy-from-anywhere/` | Remote & Hybrid Work |
| 2022-03-24 | `/zultys-receives-2022-product-of-the-year-award-and-remote-work-pioneer-award/` | `/news-blog/press/zultys-receives-2022-product-of-the-year-award-and-remote-work-pioneer-award/` | Awards & Recognition |
| 2021-10-15 | `/work-anywhere-work-everywhere-work-with-everyone-with-zultys-mx-system-release-17-and-zac-8-uc-client/` | `/news-blog/press/work-anywhere-work-everywhere-work-with-everyone-with-zultys-mx-system-release-17-and-zac-8-uc-client/` | Product Releases |
| 2020-07-14 | `/zultys-presents-its-single-secure-collaboration-tools-as-a-hipaa-compliant-solution-along-with-its-release-of-16-and-zac-7-feature-enhancements/` | `/news-blog/press/zultys-presents-its-single-secure-collaboration-tools-as-a-hipaa-compliant-solution-along-with-its-release-of-16-and-zac-7-feature-enhancements/` | Product Releases |
| 2019-08-16 | `/zultys-release-15-enhances-both-the-user-experience-and-administration-of-zultys-uc-solution/` | `/news-blog/press/zultys-release-15-enhances-both-the-user-experience-and-administration-of-zultys-uc-solution/` | Product Releases |
| 2018-09-20 | `/zac-5-0-introduces-secure-and-convenient-way-to-share-files/` | `/news-blog/press/zac-5-0-introduces-secure-and-convenient-way-to-share-files/` | Product Releases |
| 2018-07-12 | `/zac-4-0-unites-team-chat-and-conference-calling/` | `/news-blog/press/zac-4-0-unites-team-chat-and-conference-calling/` | Product Releases |
| 2018-05-24 | `/zultys-announces-mx-release-14-for-award-winning-mx-platform/` | `/news-blog/press/zultys-announces-mx-release-14-for-award-winning-mx-platform/` | Product Releases |
| 2017-08-16 | `/zac-now-handles-call-groups-and-full-screen-mode/` | `/news-blog/press/zac-now-handles-call-groups-and-full-screen-mode/` | Product Releases |
| 2017-07-24 | `/zultys-cloud-services-receives-a-2017-communications-solutions-product-of-the-year-award/` | `/news-blog/press/zultys-cloud-services-receives-a-2017-communications-solutions-product-of-the-year-award/` | Awards & Recognition |
| 2017-07-18 | `/mx-unified-communications-solution-release-13/` | `/news-blog/press/mx-unified-communications-solution-release-13/` | Product Releases |
| 2017-04-10 | `/zultys-receives-2017-product-of-the-year-award/` | `/news-blog/press/zultys-receives-2017-product-of-the-year-award/` | Awards & Recognition |
| 2017-03-27 | `/special-program-for-toshiba-dealers/` | `/news-blog/press/special-program-for-toshiba-dealers/` | Company Announcements |
| 2017-02-21 | `/zultys-and-centurylink-announce-partnership/` | `/news-blog/press/zultys-and-centurylink-announce-partnership/` | Partnerships |
| 2017-01-11 | `/zac-is-adding-new-features/` | `/news-blog/press/zac-is-adding-new-features/` | Product Releases |
| 2017-01-03 | `/zultys-introduces-mx-e/` | `/news-blog/press/zultys-introduces-mx-e/` | Product Releases |
| 2016-10-20 | `/creating-a-community-of-employees/` | `/news-blog/articles/creating-a-community-of-employees/` | Business Communications |
| 2016-10-11 | `/securematics-and-zultys-form-partnership/` | `/news-blog/press/securematics-and-zultys-form-partnership/` | Partnerships |
| 2016-10-06 | `/the-future-of-business-collaboration/` | `/news-blog/articles/the-future-of-business-collaboration/` | Unified Communications |
| 2016-09-22 | `/welcome-to-the-team-zac/` | `/news-blog/press/welcome-to-the-team-zac/` | Product Releases |
| 2016-08-15 | `/zultys-introduces-mx-release-12-0-unified-communications-software/` | `/news-blog/press/zultys-introduces-mx-release-12-0-unified-communications-software/` | Product Releases |

The existing index `https://www.zultys.com/news-blog/` keeps its URL.

## Issues found in the existing content (not changed)

- **Insecure http:// link** in 11 posts: `elevating-the-user-experience-with-release-18-za`, `securematics-and-zultys-form-partnership`, `zultys-and-centurylink-announce-partnership`, `zultys-announces-strategic-partnership-with-jenn`, `zultys-cloud-services-receives-a-2017-communicat`, `zultys-presents-its-single-secure-collaboration-`, `zultys-receives-2017-product-of-the-year-award`, `zultys-receives-2022-product-of-the-year-award-a`, `zultys-receives-2022-unified-communications-prod`, `zultys-signs-on-as-a-gold-sponsor-for-itexpo-202`, `zultys-welcomes-new-area-sales-director-to-prope`
- **Malformed link (`http://LinkedIn`)** in 1 posts: `zultys-receives-2022-unified-communications-prod`
- **Old staging domain (zultys.wpengine.com)** in 13 posts: `creating-a-community-of-employees`, `keep-your-teams-inspired-and-your-clients-happy-`, `mx-unified-communications-solution-release-13`, `welcome-to-the-team-zac`, `zac-4-0-unites-team-chat-and-conference-calling`, `zac-5-0-introduces-secure-and-convenient-way-to-`, `zac-is-adding-new-features`, `zac-now-handles-call-groups-and-full-screen-mode`, `zultys-announces-mx-release-14-for-award-winning`, `zultys-cloud-services-receives-a-2017-communicat`, `zultys-introduces-mx-release-12-0-unified-commun`, `zultys-presents-its-single-secure-collaboration-`, `zultys-receives-2017-product-of-the-year-award`

These were left as they are, since fixing them means editing post content in WordPress.

## Search, filters and sharing

- All posts are in the page HTML. Script filters, sorts and paginates them; state is in the URL
  (`type`, `q`, `topic`, `year`, `sort`, `page`), so any view can be linked.
- Search covers title, excerpt, topic and author immediately, and full body text once
  `/assets/news/data/search.json` has loaded (requested when the search box is first focused).
- Share links are ordinary links to LinkedIn, Facebook and X share URLs, a `mailto:` link, a copy button
  (Clipboard API with a fallback) and `window.print()`. No third-party script or service is loaded.

## Rebuild

```
python3 tools/fetch_news_content.py --images
python3 tools/build_news_pages.py
```
