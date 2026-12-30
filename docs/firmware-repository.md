# Awesome FM-1 firmware repository

Awesome FM-1 keeps reviewed firmware metadata in Git. GitHub Actions checks pull requests, prepares publisher updates and publishes the website and catalog feeds through GitHub Pages. Signed publication can also publish catalog snapshots through GitHub Releases. Firmware files stay at the listed publisher URLs. Each project keeps its own release history so reviews can distinguish a new release, a replacement download and a withdrawal.

## Licensing and external sources

The [license notice](../LICENSE.md) separates original code under MIT from original reviewed metadata under CC BY 4.0. Keep upstream attribution with each source. A signed export authenticates the publisher and leaves the rights to each component unchanged.

- **Firmware authors and publishers.** The main catalog and versioned repository use reviewed records in `projects/` based on upstream release pages, repositories and installers. Each entry credits the publisher and links back to the original source. [Firmware directory](../README.md#firmware-directory) · [Publisher import configuration](../config/publishers.json)
- **The Firmware Hub (TFH), maintained by Sven (zvenson) and contributors.** The refresh workflow copies the catalog unchanged to `tfh/catalog.json`. Resolve relative URLs against the Hub's origin. The Hub is also a format reference and supplies observations used to identify overlap in the discovery feed. Its firmware list is licensed under CC BY 4.0, and individual makers retain the rights to their descriptions and artwork. [Upstream catalog](https://thefirmwarehub.com/catalog.json) · [Catalog terms](https://thefirmwarehub.com/kb/#catalog) · [Local snapshot](../tfh/catalog.json)
- **Mutant Cloud, by David Konsumer (konsumer) and contributors.** The upstream catalog is available directly to clients, which handle local caching, source priority and duplicate packages. Keep the full response out of Git, Pages artifacts and signed exports. The refresh workflow publishes a separate `mutant/catalog.json` index with package metadata and upstream links for FM-1, SMK-37 Pro and SMK-37 Elite. Its `count` describes the filtered array. Check the separate `stock` object independently. [Upstream catalog](https://mutant.cloud/catalog.json) · [Source repository](https://github.com/konsumer/mutantcloud) · [Package index](../mutant/catalog.json)
- **M-VAVE.** The official OPEN workbenches supply the FM-1 OPEN and SMK-37 Pro and Elite OPEN and factory entries in `official/mvave-open.json`. The standalone SMK-37 factory V16 feed links to packages in M-VAVE's official repository. [M-VAVE OPEN](https://open.m-vave.com/) · [SMK-37 firmware repository](https://github.com/m-vave/smk37_open) · [OPEN feed](../official/mvave-open.json) · [Factory V16 feed](../official/smk37-stock.json)
- **2bbb and aroum.** Their FM-1 firmware collections supply candidates for the discovery feed. The discovery inventory also records TFH entries and observations from the local comparison CSV. [2bbb's collection](https://github.com/2bbb/fm1-firmware-collection) · [aroum's directory](https://github.com/aroum/fm1-custom-fw) · [Discovery feed](../third-party/catalog.json) · [Comparison CSV](../porownanie-firmware-hub.csv)

The [refresh workflow](../.github/workflows/third-party.yml) runs every eight hours. Each run fetches Mutant Cloud with `--fresh` and uses a 24-hour cache for The Firmware Hub, M-VAVE OPEN and discovery sources. The [legacy preset example](../config/app-source-presets.json) is independent of the Android app’s built-in sources.

The Mutant Cloud index and its automatic imports in the main catalog expose thumbnail links as `card`. These URLs point to `https://mutant.cloud/shots/` and clients load the images directly from Mutant Cloud.

### Acknowledgments

Thank you to the catalog maintainers and every firmware author who publishes releases and keeps project information up to date. Thank you to Julius Vitkauskas (jvitkauskas) and contributors for M-Flasher, the desktop flashing and backup tool, and m-bootloader, the community bootloader with recovery support. We are grateful to the FM-1 and SMK-37 community for testing firmware, reporting compatibility, documenting fixes and helping other musicians. [M-Flasher](https://github.com/jvitkauskas/m-flasher) · [m-bootloader](https://github.com/jvitkauskas/m-bootloader)

## Automatic package imports

For a single FM-1 Flasher source, use [catalog.json](https://raw.githubusercontent.com/ekim-pl/awesome-fm1/main/catalog.json). The list shown on the website, individual feeds and the signed repository continue to use reviewed projects. The main feed also includes M-VAVE OPEN packages and the automatic offers in `imports/verified.json`. These carry an `origin` field identifying the metadata source. Projects that only offer a browser installer stay on the website, in their individual feeds and in the versioned repository. FM-1 Flasher requires a SHA-256 and product identifier on every entry in the main feed. Package inspection cannot establish authorship, hardware compatibility or safe behavior on the device.

Run `.venv/bin/python scripts/import_sources.py` after refreshing the source snapshots. This downloads new packages into memory. Keep the generated metadata file between runs. The importer processes Mutant Cloud, The Firmware Hub and third-party offers in that order. It resolves relative Hub paths and includes FWSC assets of the latest listed GitHub release from each discovery record. Projects without downloadable packages, unsupported origins, inactive entries and stock objects stay outside this import.

The importer checks allowed HTTPS origins and redirects, enforces the size limit, inspects the FWSC header, product and file CRCs, computes SHA-256 and compares declared values. It reuses inspection results for unchanged package identities. The Mutant index and the combined import each keep one row per SHA-256. A GitHub release URL matching the declared repository wins over a mirror, with input order breaking ties. The importer repeats this check after inspection because discovery assets can lack a declared digest. It keeps a previously inspected release URL for the same source ID, repository, product, size and digest when the provider lists a mirror. The `origin` field identifies the metadata feed. Use `pkg` or the release coordinates to identify the download host. Historical reviewed artifacts and withdrawn hashes are excluded. The same product code may be shared by unrelated projects.

A newer package can replace a reviewed recommendation in the main feed under its existing ID only for a unique repository and product match with a direct release URL in that GitHub repository. Ambiguous offers remain separate. Automatic updates compare numeric versions or publication dates and keep stable releases from switching to beta. A failed download keeps the last inspected offer for that source ID. Offers missing from the source snapshots drop out on refresh. Empty inputs or a loss of more than 10% of imported entries stop publication. Inspect the Actions summary for counts.

### FM-1 flash chip information

The main and standalone Flasher feeds supplement unknown FM-1 ratings with data from the local [Mutant Cloud index](../mutant/catalog.json) and [The Firmware Hub snapshot](../tfh/catalog.json). The importer matches the exact SHA-256, product and byte size independently of download URL or project name. It stores the contributing reports in `chipSources`. The two feeds may use different IDs for the same file. [The Firmware Hub](https://thefirmwarehub.com/) provides firmware metadata under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). These exports combine the reports and translate them into Flasher ratings.

| Reports | Exported `chip` | FM-1 Flasher interpretation |
|---|---|---|
| One or more `new`, no other rating | `new` | Both Puya P25Q80 and UC25HQ80 |
| One or more `old`, no other rating | `old` | Puya P25Q80 only |
| Only `any`, conflicting ratings or no match | `unknown` | No automatic approval from chip metadata |

The [Mutant Cloud scanner](https://github.com/konsumer/mutantcloud/blob/e0ca67cb72782f9b74f9e0c9197255f6f1a5c2e3/src/pkg.js) reports `any` when it detects neither chip ID check. Conflicting reports within a single feed appear as `conflict`. The importer recomputes these fields even when it reuses a cached inspection. A rating disappears if the matching report disappears. A reviewed `old` or `new` rating takes precedence. The external reports do not modify project history, the signed repository or SMK-37 packages.

Run `.venv/bin/python scripts/import_sources.py --chips-only` to update the verified imports and Flasher exports from both local snapshots without fetching packages. A regular import does this automatically. Run `.venv/bin/python scripts/repository.py --check` and `.venv/bin/python scripts/catalog.py --check` afterwards.

## Contribute a project or release

Open the **Suggest a firmware project** issue form with the publisher URL, or open a PR against `projects/<project-id>.json`. Use the [repository schema](../schema/repository.schema.json) and a [reviewed example](../projects/sloop.json). Keep project IDs stable. An FM-1 package product code identifies a package family and can occur in more than one project.

Add each release with a stable ID, a display version, a channel and one or more artifacts. Record the exact package URL, size, SHA-256, identity, upstream provenance and evidence. Choose the recommended release and artifact explicitly. A project can have an empty release list and a null recommendation. Preserve known publication times and leave unknown dates absent.

Use `legacyChip: "unknown"` until there is hardware evidence for the exact hash. The labels `old` and `new` retain their current FM-1 Flasher meanings. An importer reports package inspection and starts each new hash at unknown compatibility. Hardware reports should record the hash, device and chip, procedure and observed result.

For a withdrawal, add the hash, reason and UTC `withdrawnAt` in the project's `withdrawals` list. Clear or replace its recommendation and set the project's `updated` timestamp. Use `available: false` when a known release can no longer be downloaded, including an older version on a reused mutable URL. This allows clients to distinguish availability from a withdrawal.

Regenerate the checked-in legacy outputs and run CI locally.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.txt
.venv/bin/python scripts/repository.py
.venv/bin/python scripts/repository.py --check
.venv/bin/python -m unittest discover -s tests -v
```

`catalogs/*.json` and `catalog.json` are generated. The combined feed contains active recommendations for FM-1, SMK-37 Pro and SMK-37 Elite. Each standalone catalog contains up to one active recommendation for its project. The [unsigned Pages index](https://ekim-pl.github.io/awesome-fm1/repo/v1/index.json) includes full project histories and withdrawal records. Older clients use these unsigned exports. Withdrawal enforcement for previously saved versions requires a signed-repository client. The Firmware Hub remains a separate app source and `third-party/` remains a separate discovery feed.

## Prepare publisher updates

Start with current legacy exports, then run:

```sh
.venv/bin/python scripts/import_publishers.py --report /tmp/fm1-publisher-report.json
```

Append one or more configured project IDs to limit the run. The importer validates candidate project records and regenerates the combined and standalone exports for successful updates. Review the report and diff before publishing.

- **SHRUB** reads the build metadata and installer, inspects the package and verifies that the build metadata stayed stable across the download. When a new release replaces the bytes at the same URL, the previous artifact stays in history with availability disabled.
- **SLOOP, ChoralRoot and Snoop37 Pro/Elite** share a GitHub Releases importer, configured in [publishers.json](../config/publishers.json). It checks the reviewed tag on the most recent release page, selects the exact configured asset name and considers releases published after the reviewed tag. ChoralRoot's tag filter excludes SMK-37 releases. Snoop37 has separate importer configurations for the Pro and Elite asset names and embedded product identities. New binaries are inspected locally even if GitHub supplies a digest. A stable recommendation stays on the stable channel. For a historical backfill or a recommendation outside the visible page, add the reviewed records manually.
- **EXS/MT4** follows the official GOLD installer and checks the package against its published SHA-256 and the reviewed product ID. Each new GOLD build gets its own release record, even when the displayed version stays the same. To refresh just this source, run `.venv/bin/python scripts/import_publishers.py exs-mt4`.
- A new GitHub release or EXS/MT4 build with a different product ID requires a verified `productTransitions` entry for its release ID in [publishers.json](../config/publishers.json). The entry pins both the new product ID and the package SHA-256.
- If an upstream release changes bytes under a known release ID or a configured publisher fails its checks, that project is reported as rejected and keeps its reviewed recommendation. Other projects can still be updated. The command exits with a nonzero status if any publisher was rejected.

The **Prepare publisher catalog updates** workflow runs daily and accepts a project ID on manual runs. It authenticates GitHub metadata requests with the Actions token and saves both `publisher-updates.patch` and `publisher-report.json` as artifacts. The workflow reports publisher failures after preserving these outputs. The PR job skips an empty patch or an existing open publisher-update PR. Set the repository Actions variable `FM1_UPDATE_PRS=true` and allow Actions to create pull requests if you want the workflow to open a review PR. GitHub requires someone with write access to approve CI runs on PRs opened with the default workflow token. [GitHub token behavior](https://docs.github.com/en/actions/concepts/security/github_token#when-github_token-triggers-workflow-runs)

## Refresh DanZai installers

The publisher workflow follows official installer links for FM-AI, SAMPLA, STEPPA, INTREPID and SUPER16. It selects the highest numbered installer, or the permanent `install/` link, and inspects the embedded FWSC. Reviewed records store the version, product, byte count and SHA-256 in `extensions.embeddedFirmware`. The catalog exports the installer link with `pkg: null`. Use the publisher installer for the full installation, including any sound banks.

If a landing page has no recognized installer link, the importer checks the recorded official installer and requires its embedded firmware to match the reviewed record.

To refresh the metadata and optionally extract a reviewed FWSC to a local file:

```sh
.venv/bin/python scripts/import_publishers.py danzai-fm-ai danzai-sampla danzai-steppa danzai-intrepid danzai-super16
.venv/bin/python scripts/extract_danzai.py danzai-super16 /tmp/SUPER16.fwsc
```

## Refresh discovery and GitHub Pages

The [discovery workflow](../.github/workflows/third-party.yml) records observations from The Firmware Hub, 2bbb, aroum and the local comparison CSV in [inventory.jsonl](../third-party/inventory.jsonl). It then builds the experimental discovery feed from 2bbb and aroum. The [migration report](migration-rollout.md#inwentarz-i-pokrycie) explains how observations are matched to reviewed packages and how prior observations are retained. The discovery feed is intended for research and source review. It uses a different schema from FM-1 Flasher subscriptions.

The [Pages workflow](../.github/workflows/pages.yml) builds English, Polish and Simplified Chinese HTML, copies the legacy and discovery feeds, and generates the unsigned repository index. Its directory uses the same standalone exports as the feeds, so recommended versions follow changes to the reviewed catalog. Production runs build from `main` after pushes, successful discovery workflow runs, manual dispatches and on the weekly schedule.

## Publish a signed repository

Set the `github-pages` environment to allow deployments from `main`. For the website, configure Pages to deploy with GitHub Actions. Create an Ed25519 key outside the checkout and record its SHA-256 fingerprint over the DER SubjectPublicKeyInfo.

```sh
umask 077
openssl genpkey -algorithm Ed25519 -out /secure/path/fm1-repository.pem
openssl pkey -in /secure/path/fm1-repository.pem -pubout -outform DER \
  | openssl dgst -sha256 -r
```

Add the PEM as the `FM1_REPO_PRIVATE_KEY` secret in the `github-pages` environment. Add the lowercase 64-character fingerprint as repository variable `FM1_REPO_FINGERPRINT` and set `FM1_REPO_SIGNING_ENABLED=true`. Keep a secure backup of the private key and protect changes to the main branch and publication workflow. Forks can configure their own [repository ID and homepage](../config/repository.json), Pages deployment and signing key. Update the fork's CODEOWNERS if using required owner reviews.

Run the **GitHub Pages** workflow from `main`. With signing enabled, the build produces one signed `entry.json`. One job publishes it to GitHub Releases with the generated legacy `catalog.json`, under a stable `catalog-<sequence>` tag pointing to the source commit. The release becomes Latest after its assets upload. A separate job publishes the same signed entry at `repo/v1/entry.json` on Pages, alongside the standalone index at `repo/v1/index.json`. The release job can succeed independently of Pages deployment.

Subscribers can use the [Latest release entry](https://github.com/ekim-pl/awesome-fm1/releases/latest/download/entry.json) or a URL for a specific catalog tag. Reserve GitHub's repository-wide Latest slot for catalog releases. Older clients can use the [legacy release asset](https://github.com/ekim-pl/awesome-fm1/releases/latest/download/catalog.json) or the existing catalog URLs. Signed clients keep their last verified snapshot if refresh fails.

The workflow signs reviewed data from `main` on production builds, including its weekly renewal schedule. To retry after a failure, rerun all jobs or start a new run from `main` so publication uses a fresh snapshot. Share the key fingerprint independently or bundle it in a trusted app release.

For a local smoke test, use a disposable Ed25519 key and run these commands. Set `FM1_REPO_FINGERPRINT` to its fingerprint.

```sh
.venv/bin/python scripts/build_site.py
.venv/bin/python scripts/repository.py --check --index _site/repo/v1/index.json
.venv/bin/python scripts/sign_repository.py sign _site/repo/v1/entry.json \
  --private-key /secure/path/test-repository.pem
.venv/bin/python scripts/sign_repository.py verify _site/repo/v1/entry.json
```

If a signing key changes, clients need a separately trusted new fingerprint. Built-in sources get it with an app release. Custom sources require explicit re-enrollment. A fresh deployment or a fork cannot authorize its own change of key.

## Signed entry wire format

The endpoint serves UTF-8 JSON with four fields. Duplicate JSON keys and unsupported formats are invalid.

| Field | Encoding |
| --- | --- |
| `format` | The string `fm1-repository-v1` |
| `publicKey` | Standard padded Base64 of the DER Ed25519 SubjectPublicKeyInfo |
| `payload` | Standard padded Base64 of the exact UTF-8 payload bytes |
| `signature` | Standard padded Base64 of the 64-byte Ed25519 signature over the decoded payload bytes |

The decoded payload contains `format` with the same value, `sequence`, `issuedAt`, `expiresAt` and `index`. The `index` object conforms to the repository schema and is signed directly. A single response carries the signature and index, so a cached response cannot combine files from different deployments. Verify the bytes as supplied. Pretty printing or canonicalizing before verification changes the signed input.

The signed entry is capped at 3 MiB. The decoded payload is capped at 2 MiB plus 1 KiB, and the standalone index build is capped at 2 MiB. Timestamps use `YYYY-MM-DDTHH:MM:SSZ`. Reject issue times more than five minutes ahead and expiry at or before the current time. Expiry must be after issue and no more than 14 days later.

`sequence` is a positive integer no greater than 2^53 − 1. Production signs serially from the head of `main` using the signing time in UTC epoch milliseconds. A client should persist the highest accepted sequence and the SHA-256 of the accepted payload bytes with the pinned key. Accept the same sequence again only for the same payload. Use a newer sequence to publish a reviewed revert. A verified signature authenticates repository metadata. A firmware file still has to match the artifact hash, identity and package checks, and compatibility remains an independent decision.
