# Mutant Cloud and source priority implementation plan

> **For agentic workers:** Use `superpowers:executing-plans` or `superpowers:subagent-driven-development` to implement the tasks. Track steps with the checkboxes.

**Goal** — Add Mutant Cloud for FM-1 and both SMK-37 models and show each package once under the user's preferred matching source.

**Architecture** — Awesome FM-1 links to Mutant Cloud and has a separate filtered index. FM-1 Flasher can request the upstream feed directly and validates it locally. FM-1 Flasher stores user order independently of source records and builds grouped rows at browse time. Downloads and favorites retain their original source keys.

**Tech stack** — Python 3.12 in CI, jsonschema, GitHub Actions and Pages, Kotlin Multiplatform, Compose, Android SQLite and Gradle.

**Spec** — [Analysis, measured overlap and acceptance examples](../specs/2026-12-13-mutant-cloud-and-source-priority.md)

## Global constraints

- Keep the reviewed catalog, signed repository, independent discovery feeds and publisher-hosted binaries unchanged.
- Accept only `FM-1`, `SMK-37 Pro` and `SMK-37 Elite` with 1–16 decimal digits after the underscore. Apply the 960–4,194,304 byte package limits and 64 lowercase hex digit SHA-256 rule.
- Preserve `CatalogEntry.key`, source-specific permissions, freshness, withdrawals, conflict checks, favorites, downloads and jobs. All matching and ordering must work offline.
- Use the existing English, Polish and Simplified Chinese resource paths. Preserve the three original defaults. The separate filtered index is a fourth default in the combined configuration.

## Review focus

1. A lower-ranked offer alone matches a filter, or two offers each match half a query. Only a complete match counts.
2. A project publishes standard, Bluetooth and keyboard builds. Different bytes or products remain separate.
3. Only the alternate is saved or starred. Reordering cannot redirect a local action.
4. An upgrade encounters a custom subscription at the new preset URL. Its identity and settings survive.
5. A partial response, stock collision or malformed package cannot erase the last good feed.

---

## Work boundaries

Task 5 runs in `awesome-fm1`. All other tasks run in the sibling `android-fm1-flasher` checkout. In app paths below, each prefix ends in `pl/ekim/fm1_flasher/`.

| Prefix | Directory before the package |
|---|---|
| S | `shared/src/commonMain/kotlin/` |
| ST | `shared/src/commonTest/kotlin/` |
| C | `composeApp/src/commonMain/kotlin/` |
| A | `app/src/main/java/` |
| AT | `app/src/test/java/` |
| IT | `app/src/androidTest/java/` |

### Task 1 — Group matching offers in the shared browser

**Files** — `S/CatalogBrowser.kt`, `ST/CatalogBrowserTest.kt`, `AT/CatalogBrowserTest.kt`, `IT/ComposeCatalogUpdatesTest.kt`.

**Interface** — Add `CatalogBrowser.Row(groupKey: String, primary: CatalogEntry, offers: List<CatalogEntry>)`. Return `Results(rows: List<Row>, totalInTab: Int)` with a derived `entries` property for existing callers. Retain the current `results(...)` and `entries(...)` function signatures.

- [x] Add `matchingOfferWinsOnce` with the four synthetic SLOOP offers and an unrelated synth from the spec. Give unrelated existing fixtures distinct valid hashes where they currently copy the same bytes. Change old result-constructor assertions to check entries and total separately.

```kotlin
// browse() invokes results() on this fixture, with the supplied filters.
assertEquals(2, browse().totalInTab)
assertEquals(2, browse().rows.size)
assertEquals(hub.key, browse(groove).rows.single().primary.key)
assertEquals(4, browse(groove).rows.single().offers.size)
assertEquals(0, browse(groove.copy(sourceId = reviewed.sourceId)).rows.size)
assertEquals(2, browse(groove.copy(sourceId = reviewed.sourceId)).totalInTab)
```

- [x] Add `distinctBuildsSurvive` for standard, BT, Pro and Elite (four rows), missing hashes (two unrelated keys remain two), and conflicting products for one hash (two rows, conflict preserved). In `matchingOfferWinsOnce`, use one term from each of two aliases and expect zero results. Test all four sort modes and reversed input.
- [x] Confirm duplicate results with the shared and Android JVM suites before implementing the row API.
- [x] Preserve the existing tab candidate builder. Group by `pkg/<product>/<sha256>` when valid and `key/<entry.key>` otherwise. Rank by index in `catalog.sources`, then source ID and entry ID. Compute the denominator before filters. Keep all tab candidates in each row’s ordered offers. Select the first passing the complete existing predicate and omit groups without a match. Sort by primary with group key as the final tie-breaker. For downloaded sorting, use the most recent saved time among matching offers. Index source rank, favorites and saved keys once per query.
- [x] Rerun both suites. Expect green results including offline Downloads, disabled Favorites and update detection.

### Task 2 — Show alternatives and dispatch actions to the correct offer

**Files** — `C/FlasherApp.kt`, `C/FirmwareDetailScreen.kt`, `C/ColorDropdown.kt`, `IT/ComposeCatalogUpdatesTest.kt`, `app/src/main/res/{values,values-pl,values-b+zh+Hans}/source_strings.xml`. Regenerate `A/ResourceKeys.kt` and `C/CoreStrings.kt`.

**Interface** — Consume Task 1 rows. Keep the selected offer key within its package group and preserve the list scroll state while viewing details. Use existing `AppAction` IDs.

- [x] Add `testAlternateActionsKeepTheirKey`. Render A and B sharing a package, with only B saved and starred. Assert one row, A as primary, B identified as saved, and B alone under either status filter. Assert `USE`, `REMOVE` and `FAVORITE` on B send B's key after reordering. With A blocked, require explicit selection of B before downloading. Check a stale selection after a hash change closes or asks for reselection.
- [x] Run the ComposeCatalogUpdatesTest instrumentation suite on a test device. Expect missing alternative controls.
- [x] Key Compose items by `groupKey`. Render `rows.size` and `totalInTab`, primary metadata, distinct other-source count and alternate saved/starred indicators. Order details by priority, flag the matching primary and distinguish same-source aliases by entry ID. Resolve actions from the explicitly selected offer, including local versus current versions. Keep blocked actions disabled and show their existing reason. Preserve per-source counts and update operations.
- [x] Run `python3 tools/sync-resources.py`, then `python3 tools/sync-resources.py --check` and repeat the device test. Expect the existing Polish count test and the new action test to pass.

### Task 3 — Persist and edit source order

**Files** — `A/CatalogDatabase.kt`, `A/ComposeActivity.kt`, `A/FlasherService.kt`, `C/AppBackend.kt`, `C/PortableAppBackend.kt`, `C/SourceSettings.kt`, Task 2 resource files, `IT/CatalogDatabaseTest.kt`, `IT/ComposeCatalogUpdatesTest.kt`.

**Interface** — Add `CatalogDatabase.moveSource(id: String, delta: Int): Unit` and `AppActionKind.SOURCE_MOVE` with source ID and value `-1` or `1`. Existing `sources()` returns the ordered records.

- [x] Add `testSourceOrderSurvivesReopen` covering movement across built-ins and custom sources, disabled slots, removal, new subscriptions, corrupt or duplicated IDs, boundary moves and Restore defaults. Assert a reorder changes neither source revision nor network calls. Within the same test, assert B moves above A, the winner changes and total stays one.
- [x] Compile the instrumentation tests before adding the move API and verify the missing method failure.
- [x] Store a JSON array under `app_settings.source_order` in a transaction. Reconcile against nondeleted IDs, ignore stale and repeated IDs, append missing IDs deterministically, and retain deleted records for historical lookups. With no preference use current default order, then custom IDs. Append new custom IDs on creation, prune on removal, and clear the preference on reset. Never rewrite a source snapshot during a move.
- [x] Add accessible Move up and Move down controls with disabled boundaries. Dispatch through ComposeActivity and FlasherService, then publish the cached library. Hide controls where source management is unavailable and handle the new action in the portable backend. Refresh translations with Task 2’s generator.
- [x] Repeat device tests and `./gradlew :shared:jvmTest :app:testDebugUnitTest`. Verify order survives restart and the source filter follows the same order.

### Task 4 — Validate the direct feed on Android

**Files** — `A/Catalog.kt`, `A/CatalogSync.kt`, `S/CatalogSource.kt`, `AT/CatalogSyncTest.kt`.

- [x] Use synthetic JSON to exercise aliases, Pro, Elite, MKE-P37, invalid suffix, oversize, string and list categories, missing or ambiguous chip and the separate stock object. Assert only the supported rows appear and both aliases survive in storage.
- [x] Test malformed JSON, count mismatch, empty snapshots, duplicate IDs, stock ID collision, invalid hashes and non-HTTPS packages. Confirm a failure leaves cached data intact.
- [x] Run `./gradlew :app:testDebugUnitTest` before and after the provider-specific parser changes. Preserve existing source behavior and conditional validation. Validate the original array count before filtering. Exclude unsupported Mutant products and sizes before storing the snapshot and retain only exclusion counts. Never publish or bundle the complete source response.

### Task 5 — Document licensing and link directly to the external catalog

**Files** — `LICENSE.md`, `README.md`, `docs/firmware-repository.md`, `scripts/build_site.py`, `website/locales.json`, `tests/test_site.py`.

- [x] Cover original code under MIT and original reviewed metadata under CC BY 4.0. Preserve upstream attribution and document exclusions for third-party material.
- [x] Test that all three locales link to the external catalog and licensing information. Keep existing feed bytes unchanged and exclude the original Mutant response from publication.
- [x] Run the Python suite, catalog and repository checks and Pages build. Document direct subscription and keep the legacy preset fixture separate.

### Task 6 — Add the Android preset and verify the full flow

**Files** — `S/CatalogSource.kt`, `S/CatalogModels.kt`, `A/CatalogRepository.kt`, `A/CatalogDatabase.kt`, `AT/CatalogSyncTest.kt`, `AT/CatalogSourcesTest.kt`, `IT/CatalogDatabaseTest.kt`, app `README.md`. Use the parser from Task 4.

**Interface** — `CatalogSource.MUTANT = "mutant-cloud"`, name `Mutant Cloud`, provider `JSON_URL`, disabled, 24-hour default, URL `https://mutant.cloud/catalog.json`.

- [x] Add `testV6UpgradePreservesCustomMutant` for a pre-existing URL, preferences, credentials reference, favorites and cached packages. Update the exact default list and version assertions. Add `mutantUsesOnlyApprovedPackageRoutes` for matching GitHub release paths, CDN redirects, mismatched repositories, explicit external scopes, unknown chip, stale snapshots and blocked offers. Verify no requests before opt-in.
- [x] Run unit and instrumented tests for the preset and database version.
- [x] Insert the direct preset after `awesome-tfh` in `androidDefaults()`. Migrate SQLite 6 → 7 using existing preset collision handling. The combined configuration adds the separate index at version 8. Preserve migration paths from 1–5 and skip reapplying unrelated defaults for 6 → 7. Preserve saved ranking and append missing IDs when an explicit order exists.
- [x] Share an entry-aware URL decision between `Catalog.downloadBlock` and `CatalogRepository.download`. Allow a validated HTTPS GitHub release path under the declared repo and only the existing GitHub asset CDN redirects for that path. Otherwise require explicit package scopes, including redirects. Retain existing package checks, exact source selection and credential boundaries. Do not inherit the reviewed provider’s empty-scope exception.
- [x] Run `python3 tools/sync-resources.py --check` and `./gradlew :shared:jvmTest :app:testDebugUnitTest :app:lintDebug :app:assembleDebug :app:connectedDebugAndroidTest`. On a fresh library verify the three-source baseline, enable Mutant, compare with an independent distinct-pair count for the same snapshots, then reorder, filter, restart offline and disable Mutant. Use the spec’s counts only for the recorded snapshot. Run live-data comparisons with a temporary local JVM fixture and migration and offline checks with synthetic Android data. Confirm one SLOOP row and separate Fomajam builds.

### Follow-up — Model restrictions and presentation

- [x] Apply the same product and size limits in the Awesome FM-1 index generator and Android. Recompute the exported count. Record aggregate exclusions on the device and keep unrelated records outside the local library.
- [x] Reduce supporting text and remove duplicate labels in source settings. Keep configuration and diagnostics in an inline details section. Offer a filter reset for zero matches while retaining the sort order.
- [x] Present package details as a full screen with a poster, title, source, description when supplied, alternatives and actions. Support the direct catalog’s image URLs under local artwork grants. Retain the list position on return.
- [x] Move informational dialogs to pages and expand selections inline. Reserve confirmation dialogs for sensitive operations. Test navigation, including the system Back action.

### Verification notes

The direct implementation uses a separate Android worktree because the main checkout also has the optional upstream client and an enabled, reduced Awesome FM-1 index. Both configurations group by the same key. The Android instrumentation tests use a test application ID to separate them from an existing emulator installation. The tested suites cover the catalog database, Compose library and settings.

On 13 December 2026, 53 Python tests passed. Catalog and repository checks validated 27 projects. All three site languages built and the exported Mutant index matched the filtered input byte for byte.

The combined Android checkout passed 133 shared JVM tests, 231 app unit tests and 35 instrumentation tests on an API 34 emulator. Resource synchronization passed. Android lint reported 0 errors and 29 warnings. The debug and preview APKs built locally. The preview has its own application ID. No firmware was flashed on hardware and no release was published.
