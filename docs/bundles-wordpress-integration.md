# Zultys User Bundles page (`/bundles`): integration notes

Staging route: `/bundles/` (file `bundles/index.html`, generated). Branch: `feature/bundles-page`.

## What is in the repo

| Path | Purpose |
|---|---|
| `tools/bundles-data.json` | The two feature matrices (Classic, Enhanced): packages, categories, features, the marker in each column, footnotes. The only place the comparison content lives. |
| `tools/validate_bundles_data.py` | Reads both proposal PDFs by position and checks every row, package name and footnote against the JSON. Run it whenever the JSON or the PDFs change. The PDFs are not kept in the repo. |
| `tools/build_bundles_page.py` | Builds `bundles/index.html` from the JSON. Header and footer are taken from the Z 23W template's staging shell, so the announcement text and links have one source. |
| `assets/bundles/css/bundles.css` | Page styles, scoped to `.zbun`. Loads after `assets/z23w/css/z23w.css` and reuses its tokens, type roles, container and buttons. |
| `assets/bundles/js/bundles.js` | Tabs, accordion groups, Expand all, phone scroll cue. No content. |
| `assets/bundles/icons/` | Full-colour logo (supplied artwork), navy phone and close icons for the light header. |

Rebuild: `python3 tools/build_bundles_page.py`.
Check data: `python3 tools/validate_bundles_data.py <classic.pdf> <enhanced.pdf>`.

## Moving it into WordPress

- Ship `bundles.css`, `bundles.js`, `assets/bundles/icons/zultys-logo-color.png` and everything inside `<main id="zbun-content">`. Keep the wrapper classes `z23w zbun` so tokens and buttons resolve (or load the theme's own `--z26-*` tokens and button styles).
- Do not ship `staging-shell.css` or the header/footer blocks marked `STAGING SHELL`; the theme renders those.
- **Light header.** The page needs the header's light variant: white background, full-colour logo, navy links, carets, sales line and menu button, light announcement pill, navy outline on Book Demo. In staging this is the class `zbun-header--light` on the shared header plus swapped icon files; nothing global changes. In the theme, add the equivalent page-level variant (for example a body class on this template) rather than changing the default header. The announcement text should keep coming from the theme's shared component.
- The small script in `<head>` must stay ahead of the stylesheets: it applies `?bundle=classic|enhanced` before first paint and lets collapsed groups hide only when scripts run (without scripts every row shows).
- Remove the `noindex` meta and header when the page goes live.

## Behaviour

- `CLASSIC | ENHANCED` is an ARIA tablist (arrow keys, Home, End). One table shows at a time; both are in the HTML. The choice is written to the URL as `?bundle=`.
- Each category is a `<tbody>` with a button row. Phone System opens by default. Opening or closing a group applies to both tables, so switching bundles keeps the same groups open. Feature counts are computed from the data.
- The package header row sticks to the top of the window from 768px up. Below 768px the table scrolls sideways inside its frame with the feature names pinned left.
- Footnotes live inside each panel, so Classic shows one note and Enhanced three. Markers in the table link to them.

## Content notes for Zultys to confirm

- **Legend wording.** The PDFs have no key. The page labels the `$` marker "Available at additional cost" and a blank cell "Not included" (shown as a dash). Confirm or replace with Zultys's commercial wording; the labels are the `LEGEND` list in the generator and the screen-reader text in `cell()`.
- **"Proposal" status.** Both PDFs are marked PROPOSAL (Sep 2026). The page reproduces them as supplied.
- **Classic PDF, `$` rows.** Zultys AI Receptionist is `$` in all three Classic and Enhanced packages; Zultys Flex Plus and Salesforce Integration are blank for the entry package and `$` for the other two. Reproduced as shown.
- **Contact-center rows** sit under Unified Communications, as in the PDFs (they follow the page break there).
- **Buttons.** Get a Quote links to `/get-a-quote/` and Book Demo to `/request-demo/` on the redesign site. The Z 23W page's header Get a Quote jumps to its on-page form instead; this page has no form.
- **Search icon.** The shared staging header has no search icon, so none was added here.
