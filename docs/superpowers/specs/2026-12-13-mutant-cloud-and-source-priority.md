# Mutant Cloud and source priority

Analysis and implementation · 13 December 2026

## Integration

Add **Mutant Cloud** as an opt-in source that FM-1 Flasher reads directly from https://mutant.cloud/catalog.json. Keep the cache on the device. Awesome FM-1 links to the original API. The checkout also includes a separately generated, filtered package index in `mutant/catalog.json`. Both subscriptions use the same validation and grouping rules. Let the user move any firmware source up or down. Display one row per exact package, using the highest-ranked matching offer, and keep every original offer available in details.

The baseline below predates these changes. The comparison uses the three original Android defaults to measure the added coverage once, even when both Mutant sources are enabled.

- **Awesome FM-1** at `f614d76` builds the reviewed [catalog](../../../scripts/catalog.py) and [repository index](../../../scripts/repository.py). The [site](../../../scripts/build_site.py) renders a static list of recommended releases. The [daily workflow](../../../.github/workflows/third-party.yml) publishes external feeds separately. Keep the separate Mutant index outside `projects/`, `catalogs/`, the signed index and discovery cleanup. The latter discards matches by repository, code or name, which would lose valid packages and alternate offers.
- **[Android FM-1 Flasher](https://github.com/ekim-pl/android-fm1-flasher)** at `d47b19c` owns the interactive library. `CatalogSource.androidDefaults()` defines built-ins. `CatalogDatabase.sources()` orders them by a fixed list, then custom ID. `CatalogBrowser.results()` counts source-specific keys, and `FlasherApp.kt` renders that count. The [preset file](../../../config/app-source-presets.json) in this repo is only referenced by a test here. Its legacy defaults differ from the current Android app. Editing that file alone would leave the app unchanged.

This design targets the Android source manager and shared browser. The portable backend currently disables source management. Building a new web search UI or a new portable source manager would be separate work.

## What the public feed contains

Use [catalog.json](https://mutant.cloud/catalog.json), which supplies individual packages, absolute `pkg` URLs, SHA-256, product, size and category. [firmware.json](https://mutant.cloud/firmware.json) includes tools, other devices and nested release assets. The [upstream documentation](https://github.com/konsumer/mutantcloud#links) describes device filters and [how the catalog is assembled](https://github.com/konsumer/mutantcloud#how-it-works). One unfiltered request covers both families. Validate each package’s `product` independently of listing tags.

I measured the feed stamped **2026-12-12 22:43 UTC** (1,656,297 bytes, SHA-256 `5f80060d92654999df67368d0be0406bfb3aa9a5faf342981514fbddecd82fbb`). Live counts will change.

| Model | Eligible Mutant offers | Unique Mutant packages | Already in defaults | Added | Combined unique |
|---|---:|---:|---:|---:|---:|
| FM-1 | 943 | 921 | 371 | 550 | 1,024 |
| SMK-37 Pro | 158 | 150 | 2 | 148 | 151 |
| SMK-37 Elite | 142 | 135 | 2 | 133 | 136 |
| **Total** | **1,243** | **1,206** | **375** | **831** | **1,311** |

**Method.** Start with 1,366 entries in `firmwares[]` plus the separate FM-1 `stock` object once. Exclude 119 MKE-P37, one STARRYKEY37 PLAY, one Pocket AMP, two nonnumeric product suffixes and one 6,317,378-byte package. The remaining metadata passed the local catalog schema after representing stock as a named offer. The app accepts FM-1, SMK-37 Pro and SMK-37 Elite with 1–16 decimal digits after the underscore. The repository schema also accepts SMK-37+VA, which the app does not recognize.

For comparison, take the three default Android sources from this checkout, using the same model and size rules. They contribute 26 reviewed offers, 5 Awesome M-VAVE offers and 455 Awesome The Firmware Hub offers including stock. Use only the Hub sections the current parser reads. These 486 offers represent 480 distinct `(product, sha256)` pairs. Intersect that set with Mutant’s 1,206 pairs to obtain the overlap. This models an empty local library. Counts measure metadata coverage. No binaries were fetched or tested.

The separate filtered index in the working tree has a newer Aisling build (`FM-1_353010901`) than the measured direct response (`FM-1_353010900`). Both sets contain 1,206 distinct packages. The original build already appears in another default source. Including the newer build gives 1,312 distinct packages in the combined checkout. The two builds must stay separate.

## Why exact package identity matters

- **SLOOP** appears as `sloop` in both the reviewed feed and Hub, and as `sloop` and `sloop3` in Mutant. All four declare `FM-1_900` and SHA-256 starting `b0446effb`. Labels include 2.8.5 and 3.3.7-beta, and categories differ. Show one row. Retain all four offers and their individual labels. Display three distinct source names.
- **Fomajam** and its Bluetooth build both declare `FM-1_961` but have different hashes. Show two FM-1 rows, plus separate Pro and Elite rows. Mutant alone has 75 distinct hashes for `FM-1_900`. Neither product, project, name, repository nor version suffices by itself.

The grouping unit is an identical package, including aliases within one source. Different versions with different bytes remain separate. A project-level view would require explicit project and variant mappings. Never infer equivalence from similar names.

## Feed contract

1. Use the app's conditional requests and offline storage. Preserve the upstream ID, timestamp, author, name, version, date, kind, beta, repo, license label, size, hash, product and HTTPS package URL. Link to Mutant Cloud and the publisher. Keep each offer's credit visible when grouped. The [upstream notice](https://github.com/konsumer/mutantcloud#license) distinguishes code from maker listings. Keep the complete upstream response, descriptions, images and firmware outside Git, Pages, the app bundle and signed exports. The separate index retains selected package fields, publisher attribution and links. Its contents are excluded from the project license grants. See [Awesome FM-1 licenses](../../../LICENSE.md).
2. Keep `stock` separate for the existing parser, validate it independently and reserve `mvave-stock` for it. Never grant recovery privileges based on a source label. Keep `old` and `new` chip declarations. Treat missing, `any` and unfamiliar values as unknown. Validate the incoming count before filtering. Keep only the three supported models and valid sizes in the generated index and the Android database. The index count excludes the separate stock object. Store aggregate exclusion counts for Android diagnostics. Reject malformed or incomplete snapshots, duplicate IDs, unsafe URLs and invalid hashes before replacing the previous feed.
3. Use an explicit JSON provider with restricted package permissions. Of the 1,243 eligible offers, 1,188 had a GitHub release URL under the declared repository. One such path used an encoded separator and fails the strict path check. The other 55 URLs need separate scope checks. Offer a publisher link when blocked. Never copy a different offer’s URL, chip declaration, permissions or credentials. Existing conflict checks still see all original records.

## Ordering, filtering and actions

1. The direct-only configuration adds Mutant Cloud after Awesome The Firmware Hub, initially disabled. The combined configuration also has Awesome FM-1 Mutant Cloud enabled in fourth place, before the optional direct feed. Preserve all existing enabled states. Put custom sources after built-ins by default. Allow moving either kind, including disabled sources. Persist the ordered IDs locally, retain disabled positions, remove deleted IDs, append new subscriptions, and reset order with Restore defaults. Moving a source works offline without refreshing.
2. Build the current tab’s candidates using existing rules. Catalog uses active offers and eligible locals. Favorites keeps starred keys including disabled sources. Downloads uses saved versions even offline. Keep the existing per-key preference for current versus saved versions. Group these candidates by exact product and full validated hash. Fall back to the source-specific key for missing identity. The number of groups is the unfiltered denominator.
3. Within each group, require **one offer to pass all active filters** including source, model, category, all search terms, favorite and downloaded status. Keep favorite and downloaded membership tied to the existing offer key. A matching lower-priority offer can surface. Discard empty groups. Pick the first matching source by user order, breaking ties by source ID and entry ID. Unranked local offers come last. Apply the selected list sort to the winners. The numerator is the number of surviving groups.
4. Example with only SLOOP and one unrelated synth in the tab — default order shows reviewed SLOOP and the other synth, **2 of 2**. Groove shows Hub SLOOP, **1 of 2**. Selecting Mutant and Groove shows Mutant SLOOP, **1 of 2**. Selecting the reviewed source and Groove shows **0 of 2**. Moving Mutant first changes the unfiltered SLOOP label and source, with the total still **2**.
5. Show the primary source and number of other distinct sources. Details expose every eligible alternative in priority order, including variant labels. Mark which offer is starred or saved. The star acts on the selected offer only. Opening, downloading, using, removing or updating targets the exact selected key and applicable hash. Never silently switch a blocked download to an alternate. Preserve saved keys, jobs, withdrawal checks and per-source diagnostics. Update actions remain per subscription. Grouping changes library totals only.

## Firmware details

Open the selected package as a separate page. Put a source-approved poster first, then the title, author, source, description when provided, offer selector and actions. A local graphic derived from the package hash and model stands in for missing or blocked artwork. The direct subscription supports Mutant Cloud’s `image` field and the existing `card` field. The initial artwork grant covers only `https://mutant.cloud/shots/`. Switching offers must keep the original permissions and display the selected publisher’s information. Returning to the library restores search, filters, sort and scroll position.

Use compact secondary text on the sources screen. Keep the priority controls visible and put addresses, color and configuration in expandable details. Distinguish an empty catalog from a search with no results and clear filters without changing the user’s sort. Use separate pages for noncritical information and inline options for selections.

## Rollout

The direct client and the separate package index can be used independently. To return to the three-source baseline, disable both Mutant subscriptions. Local packages remain available. A failed refresh must keep the last valid snapshot and expose its age. The [implementation plan](../plans/2026-12-13-mutant-cloud-and-source-priority.md) includes migration and regression tests.
