# Mutant Cloud and source priority implementation plan

> **For agentic workers:** Use `superpowers:executing-plans` or `superpowers:subagent-driven-development` to implement the tasks. Track steps with the checkboxes.

**Goal** — Add Mutant Cloud for FM-1 and both SMK-37 models and show each package once under the user's preferred matching source.

**Architecture** — Awesome FM-1 links to Mutant Cloud. FM-1 Flasher requests the upstream feed directly and validates it locally. FM-1 Flasher stores user order independently of source records and builds grouped rows at browse time. Downloads and favorites retain their original source keys.

**Tech stack** — Python 3.12 in CI, jsonschema, GitHub Actions and Pages, Kotlin Multiplatform, Compose, Android SQLite and Gradle.

**Spec** — [Analysis, measured overlap and acceptance examples](../specs/2026-12-13-mutant-cloud-and-source-priority.md)

## Global constraints

- Keep the reviewed catalog, signed repository, independent discovery feeds and publisher-hosted binaries unchanged.
- Accept only `FM-1`, `SMK-37 Pro` and `SMK-37 Elite` with 1–16 decimal digits after the underscore. Apply the 960–4,194,304 byte package limits and 64 lowercase hex digit SHA-256 rule.
- Preserve `CatalogEntry.key`, source-specific permissions, freshness, withdrawals, conflict checks, favorites, downloads and jobs. All matching and ordering must work offline.
- Use the existing English, Polish and Simplified Chinese resource paths. Keep Android's three enabled defaults.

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

- [ ] Add `matchingOfferWinsOnce` with the four SLOOP offers and an unrelated synth from the spec. Give unrelated existing fixtures distinct valid hashes where they currently copy the same bytes. Change old result-constructor assertions to check entries and total separately.

```kotlin
// browse() invokes results() on this fixture, with the supplied filters.
assertEquals(2, browse().totalInTab)
assertEquals(2, browse().rows.size)
assertEquals(hub.key, browse(groove).rows.single().primary.key)
assertEquals(4, browse(groove).rows.single().offers.size)
assertEquals(0, browse(groove.copy(sourceId = reviewed.sourceId)).rows.size)
assertEquals(2, browse(groove.copy(sourceId = reviewed.sourceId)).totalInTab)
```

- [ ] Add `distinctBuildsSurvive` for standard, BT, Pro and Elite (four rows), missing hashes (two unrelated keys remain two), and conflicting products for one hash (two rows, conflict preserved). Add `oneOfferMustMatchEveryTerm` with a term unique to each of two aliases (zero). Test all four sort modes and shuffled input.
- [ ] Run `./gradlew :shared:jvmTest :app:testDebugUnitTest`. Expect missing row APIs or duplicate results.
- [ ] Preserve the existing tab candidate builder. Group by `pkg/<product>/<sha256>` when valid and `key/<entry.key>` otherwise. Rank by index in `catalog.sources`, then source ID and entry ID. Compute the denominator before filters. Keep all tab candidates in each row’s ordered offers. Select the first passing the complete existing predicate and omit groups without a match. Sort by primary with group key as the final tie-breaker. For downloaded sorting, use the most recent saved time among matching offers. Index source rank, favorites and saved keys once per query.
- [ ] Rerun both suites. Expect green results including offline Downloads, disabled Favorites and update detection. Commit as `Group matching firmware offers and count distinct packages`.

### Task 2 — Show alternatives and dispatch actions to the correct offer

**Files** — `C/FlasherApp.kt`, `IT/ComposeCatalogUpdatesTest.kt`, `app/src/main/res/{values,values-pl,values-b+zh+Hans}/source_strings.xml`. Regenerate `A/ResourceKeys.kt` and `C/CoreStrings.kt`.

**Interface** — Consume Task 1 rows. Keep a selected offer key and hash for details, separate from the stable list group key. Use existing `AppAction` IDs.

- [ ] Add `testAlternateActionsKeepTheirKey`. Render A and B sharing a package, with only B saved and starred. Assert one row, A as primary, B identified as saved, and B alone under either status filter. Assert `USE`, `REMOVE` and `FAVORITE` on B send B's key after reordering. With A blocked, require explicit selection of B before downloading. Check a stale selection after a hash change closes or asks for reselection.
- [ ] Run `./gradlew :app:connectedDebugAndroidTest -Pandroid.testInstrumentationRunnerArguments.class=pl.ekim.fm1_flasher.ComposeCatalogUpdatesTest` on a test device. Expect missing alternative controls.
- [ ] Key Compose items by `groupKey`. Render `rows.size` and `totalInTab`, primary metadata, distinct other-source count and alternate saved/starred indicators. Order details by priority, flag the matching primary and distinguish same-source aliases by entry ID. Resolve actions from the explicitly selected offer, including local versus current versions. Keep blocked actions disabled and show their existing reason. Preserve per-source counts and update operations.
- [ ] Run `python3 tools/sync-resources.py`, then `python3 tools/sync-resources.py --check` and repeat the device test. Expect the existing Polish count test and the new action test to pass. Commit as `Expose package alternatives without changing offer ownership`.

### Task 3 — Persist and edit source order

**Files** — `A/CatalogDatabase.kt`, `A/ComposeActivity.kt`, `A/FlasherService.kt`, `C/AppBackend.kt`, `C/PortableAppBackend.kt`, `C/SourceSettings.kt`, Task 2 resource files, `IT/CatalogDatabaseTest.kt`, `IT/ComposeCatalogUpdatesTest.kt`.

**Interface** — Add `CatalogDatabase.moveSource(id: String, delta: Int): Unit` and `AppActionKind.SOURCE_MOVE` with source ID and value `-1` or `1`. Existing `sources()` returns the ordered records.

- [ ] Add `testSourceOrderSurvivesReopen` covering movement across built-ins and custom sources, disabled slots, removal, new subscriptions, corrupt or duplicated IDs, boundary moves and Restore defaults. Assert a reorder changes neither source revision nor network calls. Add `testReorderChangesWinnerOffline` asserting B moves above A, the winner changes and total stays one.
- [ ] Run `./gradlew :app:connectedDebugAndroidTest`. Expect missing move API or unchanged winner.
- [ ] Store a JSON array under `app_settings.source_order` in a transaction. Reconcile against nondeleted IDs, ignore stale and repeated IDs, append missing IDs deterministically, and retain deleted records for historical lookups. With no preference use current default order, then custom IDs. Append new custom IDs on creation, prune on removal, and clear the preference on reset. Never rewrite a source snapshot during a move.
- [ ] Add accessible Move up and Move down controls with disabled boundaries. Dispatch through ComposeActivity and FlasherService, then publish the cached library. Hide controls where source management is unavailable and handle the new action in the portable backend. Refresh translations with Task 2’s generator.
- [ ] Repeat device tests and `./gradlew :shared:jvmTest :app:testDebugUnitTest`. Verify order survives restart and the source filter follows the same order. Commit as `Persist firmware source priority and expose offline ordering`.

### Task 4 — Validate the direct feed on Android

**Files** — `A/Catalog.kt`, `A/CatalogSync.kt`, `S/CatalogSource.kt`, `AT/CatalogSyncTest.kt`.

- [ ] Use synthetic JSON to exercise aliases, Pro, Elite, MKE-P37, invalid suffix, oversize, string and list categories, missing or ambiguous chip and the separate stock object. Assert only the supported rows appear and both aliases survive in storage.
- [ ] Test malformed JSON, count mismatch, empty snapshots, duplicate IDs, stock ID collision, invalid hashes and non-HTTPS packages. Confirm a failure leaves cached data intact.
- [ ] Run `./gradlew :app:testDebugUnitTest` before and after the provider-specific parser changes. Preserve existing source behavior and conditional validation. Validate the original array count before filtering. Keep unsupported offers as non-downloadable records. Never publish or bundle the source response.

### Task 5 — Document licensing and link directly to the external catalog

**Files** — `LICENSE.md`, `README.md`, `docs/firmware-repository.md`, `scripts/build_site.py`, `website/locales.json`, `tests/test_site.py`.

- [x] Cover original code under MIT and original reviewed metadata under CC BY 4.0. Preserve upstream attribution and document exclusions for third-party material.
- [x] Test that all three locales link to the external catalog and licensing information. Keep existing feed bytes unchanged and exclude Mutant data from publication.
- [x] Run the Python suite, catalog and repository checks and Pages build. Document direct subscription and keep the legacy preset fixture separate.

### Task 6 — Add the Android preset and verify the full flow

**Files** — `S/CatalogSource.kt`, `S/CatalogModels.kt`, `A/CatalogRepository.kt`, `A/CatalogDatabase.kt`, `AT/CatalogSyncTest.kt`, `AT/CatalogSourcesTest.kt`, `IT/CatalogDatabaseTest.kt`, app `README.md`. Use the parser from Task 4.

**Interface** — `CatalogSource.MUTANT = "mutant-cloud"`, name `Mutant Cloud`, provider `JSON_URL`, disabled, 24-hour default, URL `https://mutant.cloud/catalog.json`.

- [ ] Add `testV6UpgradePreservesCustomMutant` for a pre-existing URL, preferences, credentials reference, favorites and cached packages. Update the exact default list and version assertions. Add `mutantUsesOnlyApprovedPackageRoutes` for matching GitHub release paths, CDN redirects, mismatched repositories, explicit external scopes, unknown chip, stale snapshots and blocked offers. Verify no requests before opt-in.
- [ ] Run `./gradlew :app:testDebugUnitTest :app:connectedDebugAndroidTest`. Expect missing preset or version mismatch.
- [ ] Insert the preset after `awesome-tfh` in `androidDefaults()`. Migrate SQLite 6 → 7 using existing preset collision handling. Preserve migration paths from 1–5 and skip reapplying unrelated defaults for 6 → 7. Preserve saved ranking and append missing IDs when an explicit order exists.
- [ ] Share an entry-aware URL decision between `Catalog.downloadBlock` and `CatalogRepository.download`. Allow a validated HTTPS GitHub release path under the declared repo and only the existing GitHub asset CDN redirects for that path. Otherwise require explicit package scopes, including redirects. Retain existing package checks, exact source selection and credential boundaries. Do not inherit the reviewed provider’s empty-scope exception.
- [ ] Run `python3 tools/sync-resources.py --check` and `./gradlew :shared:jvmTest :app:testDebugUnitTest :app:lintDebug :app:assembleDebug :app:connectedDebugAndroidTest`. On a fresh library verify the three-source baseline, enable Mutant, compare with an independent distinct-pair count for the same snapshots, then reorder, filter, restart offline and disable Mutant. Use the spec’s counts only for the recorded snapshot. Confirm one SLOOP row and separate Fomajam builds. Commit as `Add opt-in Mutant Cloud source for Android`.
