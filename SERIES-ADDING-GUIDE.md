# Maintaining the Seer Press collections

Home, Series, Press, the publisher footer and shared cover collages use `data/series.json`.

1. Add the series artwork and a current cover thumbnail to `images/series/`. Preserve cover proportions. Use existing `image`, `cover`, dimensions and alt fields as a guide.
2. Add or edit the registry entry, including slug, name, category, audience, copy, artwork, cover title, official website, host, book_path, feature_line and reader_groups. An optional `nav_name` controls its short label on this hub. Keep publication claims tied to confirmed information.
3. Record artwork source and output hashes in `docs/artwork-sources.json`. For supported local projects, use `python scripts/refresh_series_artwork.py --series SLUG`. New projects need their source paths added to that refresher once. The normal build requires only this site's local assets.
4. Install the publisher image dependency once: `python -m pip install -r requirements.txt`.
5. Run `python scripts/build_site.py`, then `python scripts/verify_site.py`. The collage grows automatically to fit every registry entry, including a ninth collection.
6. Preview the home, `/series/`, press page and both collage exports on a web server, then deploy **the I4SEER_WEB hub** to update discovery across existing series sites.

The shared image and button on every series site open `https://i4seer.com/series/`. The image filenames stay stable so later hub updates require no series-site edit. The installer adds the current collage revision as a query parameter during a refresh to bypass older cached requests. An older revision query still loads the same publisher-hosted file after cache expiry. See `docs/shared-discovery.md` for deployment order and local-preview behavior.

## First rollout and template changes

Deploy the publisher before deploying the eight series sites for this first rollout. To install or change the shared section itself, run `python scripts/sync_collection_sites.py` from I4SEER_WEB, then `python scripts/verify_collection_sites.py`, and deploy affected sites. Use `--site SLUG` to install it into one supported local project. Each site can refresh its installed markup with `python scripts/update_collections.py`; existing native builders also apply it.

The installer does not copy the publisher cover images or collection registry into series sites. `data/seer-discovery.json` identifies only the local theme and placement. Older `data/seer-collections.json` snapshots and local card images are retained for compatibility with artwork tools, but no longer drive these discovery sections.

## Separate navigation and book catalogs

The top all-series navigation bars remain separately maintained and will still need their own update if you want a new series named there. They are independent of the automatic collage. Full book catalogs, edition links, publication news and lore belong on the independent series sites. Keep existing bookmark redirects.

The After Dark destination is the owner's confirmed `https://afterdark.i4seer.com/`. Hosting configuration, GitHub settings, DNS, deployment and live validation remain with the owner.


## Reader order

Keep the publisher registry and all desktop/mobile series menus in this owner-selected reader order: Worlds, Journey, Frights, Fairies, Stories, Warns, After Dark, Let It In. The publisher homepage collection grid, audience-filtered results, series directory, publisher footer and shared collage follow the registry order. The homepage introduces Seer Press; every collection card uses its first cover, series name, tagline, audience groups and completion flag.
