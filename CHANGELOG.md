# Changelog

Each pull request adds its entry as a fragment in `changelog.d/`, and the fragments are folded in here when a version is released.

## [Unreleased]

Entries wait in [changelog.d](changelog.d/) until the next release.

## [0.1.0] - 2026-12-18

The first release: actionshelf's checks on every pull request, from a wheel whose provenance is verified first.

### Added

- The commands `doctor`, which annotates the pull request, `sync-check`, `baseline` for the OpenSSF OSPS Baseline, and `policy-check` for the GitHub Actions event policy.
- Inputs are validated before use: `version` must be `X.Y.Z`, and `level` must be 1, 2 or 3.
- actionshelf runs from the wheel of its GitHub release, only after `gh attestation verify` proves actionshelf's release workflow built it. The default `version` is 0.1.1.
- Releases are exact, immutable tags, with no moving major tag.

[Unreleased]: https://github.com/GregoireF/actionshelf-action/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/GregoireF/actionshelf-action/releases/tag/v0.1.0
