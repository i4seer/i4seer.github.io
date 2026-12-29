# i4Seer · Seer Press

The publisher hub at `i4seer.com`. Each of the eight collections has its own independent website. This repository introduces the collections, author, and press resources; book catalogs and edition links live on the collection sites.

Run `python scripts/build_site.py` to regenerate the HTML, sitemap, press background text, and legacy redirects. Run `python scripts/verify_site.py` to validate the generated output. The publisher builder uses Pillow to generate the shared collection collages. Install it with `python -m pip install -r requirements.txt`. The verifiers use the standard library. Preview locally with `python -m http.server 8773` from this folder.

The site is static and already includes its generated pages. The retained GitHub Pages workflow publishes the repository root when changes are pushed to `main`. This refresh did not push or deploy changes.

## Main files

- `data/series.json`: names, summaries, images, audience labels, reading-order notes, and official websites.
- `data/legal-pages.json`: preserved policy page content. Changes to policy wording require a separate deliberate content review.
- `scripts/build_site.py`: shared page templates and editorial copy.
- `style.css`, `site.js`: responsive theme and mobile navigation. All series content works without JavaScript.
- `docs/artwork-sources.json`: exact current hero sources and asset hashes.
- `docs/link-verification.json`: checked domains and the Fairies live-site caveat.

The homepage opens with *Distance*. Readers can switch the featured book above the shelf. The shelf pairs each first-book cover with its series name; both the cover and label open that series homepage, in reader-age order. The collection directory filters by reading audience. The press room offers separate scene and cover downloads. The masthead uses the supplied Seer Press wordmark from `C:/SeerPress/assets`.

Update the featured book path, title, feature line and reading audience in `data/series.json`. The illustration and jacket paths for each sibling website live in `scripts/refresh_series_artwork.py`. Run `python scripts/refresh_series_artwork.py` to import the current art from `C:/SeerPress_Web`, then rebuild and run the verifier. The normal build uses local hub artwork. The existing collage URLs serve the updated covers to all collection sites.

Retired `/standalone/` and `/series/seer-fairies/` pages now redirect to Stories and Fairies. `/books/` continues to redirect to the collection directory. HTML redirects work on GitHub Pages; 301 rules are also retained in the Azure static hosting configuration. Redirect routes are excluded from the sitemap.

All eight series websites use a shared cover collage hosted on this publisher site. The image and discovery button open `https://i4seer.com/series/`. Copied sibling footer lists now link to that directory, and old `/other-series/` pages redirect there. See [the maintenance guide](SERIES-ADDING-GUIDE.md) and [shared discovery details](docs/shared-discovery.md).

**Adding a collection or changing its collage cover now requires updating and deploying only this hub.** Existing series pages request stable desktop/phone collage image URLs; they do not contain a copied collection list. Their top all-series navigation bars remain separately maintained. Run `python scripts/sync_collection_sites.py` only when installing or changing the shared discovery template, not for routine new-collection additions.

Verified October 22, 2026: Stories, Journey, Worlds, Frights, and Warns open the expected public sites. `fairies.i4seer.com` resolves but still serves a repository placeholder; the finished `C:/SEERFAIRIES_WEB` site needs its separate deployment.

## Historical notes: October 26, 2026 artwork and discovery refresh (superseded for discovery)

October 31: Fairies previews now use the updated Each-Uisge (Book 3) cover and lake illustration. To refresh just one collection, run `python scripts/refresh_series_artwork.py --series seer-fairies`, then rebuild the hub and sync collection sites as below.

Run `python scripts/refresh_series_artwork.py`, `python scripts/build_site.py`, then `python scripts/sync_collection_sites.py` after updating the local series websites. The artwork refresh needs Pillow; the builders and verifiers use the standard library. The six main series illustrations and six current published covers are recorded with source and output hashes in docs/artwork-sources.json. The publisher home, directory and press room all use these assets. Shared discovery cards pair the new illustrations with a cover thumbnail; every series points to the other five. The shared palettes follow each refreshed cover theme, while Warns retains its existing theme. Verify with scripts/verify_site.py and scripts/verify_collection_sites.py. No deployment is performed.

## Domain links prepared October 31, 2026

This local project targets `https://i4seer.com/`. Website links, metadata and page generators use the i4seer.com collection subdomains. The publisher bar links to i4Seer Home and all six collections, with a compact Collections menu on smaller screens. Family links open in the same tab; Amazon links remain unchanged. Local CNAME files are prepared for the target addresses. Deployment, GitHub Pages settings, DNS, redirects and validation are handled by the site owner. No deployment or validation is performed by this update. Historical verification records in docs retain their original addresses and dates.

## November 30, 2026 — Let It In

Let It In is the seventh collection in the publisher registry, with adult science
fiction horror, seven connected novels in reading order, and all books coming soon.
The home hero, home collection cards and jump links, series directory, press room,
press background download, footer, and publisher bar link to
`https://letitin.i4seer.com/`. Artwork and the numbered first cover come from
`C:/SEERLETITIN_WEB`. Refresh only this artwork with
`python scripts/refresh_series_artwork.py --series let-it-in`, then rebuild.

The shared discovery templates accept the expanded registry when the owner next
runs the synchronization command. The six original collection sites now also link
to Let It In in their desktop publisher bars and mobile Collections menus. Their
navigation snapshots live in `data/seer-family.json`, independently of the discovery
card registry. Run each site's `scripts/family_navigation.py` to regenerate its
publisher navigation. GitHub, deployment, and validation remain with the owner.

## November 30, 2026 — Journey completed

Journey is a complete ten-book series, with all ten novels published in Kindle
and paperback as confirmed by the author. Its registry description, highlights,
home and directory cards, press resources, and About text reflect this status.
The hub's Journey cover thumbnail and series illustration are refreshed from the
updated Journey website. All ten Journey website covers are refreshed from the
book project. No other series' publication status is changed.


## December 15, 2026 — Seer After Dark

Seer After Dark is the eighth collection. Its owner-confirmed destination is
`https://afterdark.i4seer.com/`. The home cover showcase and jump links, home
cards, series directory, press artwork and download, publisher background,
About copy, shared footer and desktop/mobile publisher navigation include it.
The eight home cover previews are arranged in two rows of four, following the registry order.

The cover and background come from The Dogman in `C:/SEERAFTERDARK_WEB`.
Refresh just these assets with
`python scripts/refresh_series_artwork.py --series seer-after-dark`, then run
`python scripts/build_site.py`. No publication dates, ISBNs or sales links
have been invented; the card says publication details are to be announced.

This update changes the publisher hub only. The sibling series sites and
After Dark hosting files are unchanged. No Git operations, DNS changes,
GitHub changes or deployment were performed. The configured link is the
owner's intended domain; live hosting validation remains with the owner.
See `docs/after-dark-integration.json` for local checks and artwork records.


## December 15, 2026 — central collection collage

The current discovery implementation supersedes the older card-grid and local directory instructions below. `scripts/build_site.py` generates both collage image exports from `data/series.json`, using local cover thumbnails. `scripts/build_collection_collage.py --refresh-covers` optionally refreshes those thumbnails from their recorded local sources. Collage rows grow with the registry; no fixed collection count is required.

For this first rollout, deploy **SEERWEB first**, then the eight series sites. The new shared image URLs must exist on i4Seer before the series pages use them. For later collections, rebuild and deploy only the hub to update these discovery images and the central directory. Browsers may briefly retain the previous image while their cache refreshes. No site deployment, Git or DNS action is performed by these scripts.


## Current artwork refresh — December 29, 2026

This publisher website is now `C:/SeerPress_Web/I4SEER_WEB`. Refresh the eight series websites first, then run `python scripts/refresh_series_artwork.py --sites C:/SeerPress_Web` followed by `python scripts/build_site.py` and `python scripts/verify_site.py`. This imports current covers, scenes and previews, and regenerates both stable collection collages. Keep the reader-age series order. The normal hub build uses local saved artwork.


## Let It In — complete

The author confirmed all seven novels are published on December 29, 2026. The World They Kept is the concluding novel. The shelf badge, featured-book category, collection entry and press copy use `series_complete` and the completed-series registry description. The shelf still links to series homepages in reader-age order.
