# Switch Blade verification evidence

On 2026-12-09, the [publisher's v2.0 release](https://github.com/OllieNicklinUK/switchblade/releases/tag/v2.0) provided the December 9 build. The release notes say it replaced the December 1 build under the same filename and product ID. The [project record](../projects/switchblade.json) identifies the reviewed build by GitHub asset ID `855554450` and SHA-256.

- The downloaded FWSC was 610260 bytes. Its SHA-256, `ac019cb5b67ba4ef3f5bf9e25854be1c18c8b82fc765256901e01805460edd91`, matched the [publisher's SHA256SUMS](https://github.com/OllieNicklinUK/switchblade/releases/download/v2.0/SHA256SUMS) and the GitHub asset metadata.
- The [FWSC inspector](../scripts/shrub.py) validated the package structure and CRCs and returned product ID `FM-1_9420`.
- Hardware installation remains untested. Compatibility with old and new chip variants is unknown for this package.
