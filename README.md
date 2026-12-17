# actionshelf-action

[![ci](https://github.com/GregoireF/actionshelf-action/actions/workflows/ci.yml/badge.svg)](https://github.com/GregoireF/actionshelf-action/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/GregoireF/actionshelf-action?sort=semver)](https://github.com/GregoireF/actionshelf-action/releases)
[![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-blue)](LICENSE)

This action runs [actionshelf](https://github.com/GregoireF/actionshelf) in CI, on every pull request. It never writes a file.

## Why

A workflow that drifts from its manifest, or loses a permission or a pin, is easier to fix before it merges. The action checks your workflows against security rules that each cite a source, checks the repository against the OpenSSF OSPS Baseline, and fails when generated workflows no longer match your manifest or when a workflow needs an event your Actions policy blocks.

## Quick start

Add this workflow as `.github/workflows/actionshelf.yml`:

```yaml
name: actionshelf
on: pull_request
permissions: {}
cache-mode: none
concurrency:
  group: actionshelf-${{ github.event.pull_request.number }}
  cancel-in-progress: true
jobs:
  check:
    runs-on: ubuntu-slim
    timeout-minutes: 5
    permissions:
      contents: read
    steps:
      - uses: actions/checkout@v7.0.1
        with:
          persist-credentials: false
      - uses: GregoireF/actionshelf-action@v0.1.0
        with:
          command: doctor
```

Pin the exact tag and let `gh actions-lock` record its SHA. There is no moving `v1` tag. Each release is an exact tag that cannot be moved, so the code you reviewed is the code you run.

## Inputs

| Input | Default | Meaning |
|---|---|---|
| `command` | `doctor` | `doctor` adds one annotation per finding to the pull request. `sync-check` fails when a generated file no longer matches `.github/actionshelf.yml`. `baseline` fails on an OSPS Baseline control. `policy-check` fails when a workflow needs an event the saved policy blocks. |
| `version` | The pinned release. | The actionshelf version, as an exact `X.Y.Z`. Its wheel comes from the GitHub release and runs only once its build provenance is verified. |
| `working-directory` | `.` | The repository root. |
| `level` | `1` | With `baseline`, the highest OSPS Baseline level to check, from 1 to 3. |
| `policy-file` | `.github/actions-policy.json` | With `policy-check`, the policy JSON printed by `actionshelf policy`. |

## What doctor checks

| Rule | Check |
|---|---|
| R1 | A workflow lockfile exists. |
| R2 | Reusable workflows are called by full commit SHA. |
| R3 | Same-repository references use `$/` rather than `./`. |
| R4 | Every workflow sets `permissions:` at the top. |
| R5 | Checkouts set `persist-credentials: false`. |
| R6 | No workflow uses `pull_request_target`. |
| R7 | Workflows that sign or publish use no cache. |
| R8 | Every job has a timeout. |
| R9 | Every workflow has a concurrency group. |
| R10 | Dependabot is configured with a cooldown. |
| R11 | AI agents started by untrusted events hold no write token. |
| R12 | Runner labels are explicit and still supported. |
| R13 | Jobs that hold a write or OIDC token start with harden-runner. |

The [rules reference](https://gregoiref.github.io/actionshelf/reference/rules/) gives the source of each rule. To silence one finding, put `# actionshelf: ignore[R3] <reason>` on its line.

## What runs

The action downloads the wheel of the actionshelf release, checks with `gh attestation verify` that actionshelf's release workflow built it (SLSA Build Level 2), and only then runs it with `uvx`. A wheel without a valid provenance stops the job before anything runs. The download and the check use the job's `github.token`; no extra permission is needed.

The action's own releases are immutable tags that GitHub signs: `gh release verify v0.1.0 -R GregoireF/actionshelf-action` checks one.

## Why a composite action

A composite action was measured faster than a Docker action both cold and warm, and it runs on Linux, Windows and macOS runners, where a Docker action runs only on Linux ([ADR 0008](https://gregoiref.github.io/actionshelf/adr/0008-composite-action-not-docker/)). The full documentation is at <https://gregoiref.github.io/actionshelf/>.

## Security

Report a vulnerability privately, as [SECURITY.md](SECURITY.md#reporting-a-vulnerability) describes. [Using a release safely](SECURITY.md#using-a-release-safely) covers pinning the action by exact tag and SHA.

## Contributing

[CONTRIBUTING.md](CONTRIBUTING.md) lists what a pull request needs, and how commits and releases are made.

## License

The code is under Apache-2.0 and the documentation under CC-BY-4.0; `REUSE.toml` gives the license of every file.
