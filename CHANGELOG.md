# Changelog

Each pull request adds its entry as a fragment in `changelog.d/`, and the fragments are folded in here when a version is released.

## Unreleased

### Added

- The commands `doctor`, which annotates the pull request, `sync-check`, `baseline` for the OpenSSF OSPS Baseline, and `policy-check` for the GitHub Actions event policy.
- Inputs are validated before use: `version` must be `X.Y.Z`, and `level` must be 1, 2 or 3.
- actionshelf runs from the wheel of its GitHub release, only after `gh attestation verify` proves actionshelf's release workflow built it.
- Releases are exact, immutable tags, with no moving major tag.
