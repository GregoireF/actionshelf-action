# Security policy

actionshelf-action runs in other repositories' CI, so a flaw in it reaches every repository that uses it.

## Reporting a vulnerability

Report it privately through GitHub's [private vulnerability reporting](https://github.com/GregoireF/actionshelf-action/security/advisories/new), not in a public issue.

- You get a first answer within 7 days.
- A confirmed vulnerability is fixed in the next release, announced in a GitHub security advisory once the fix ships, and credited to you unless you prefer otherwise.

The security contact is the maintainer, [@GregoireF](https://github.com/GregoireF), through the private report above.

## Supported versions

Only the latest release receives security fixes. actionshelf-action is before 1.0, so a fix ships as a new patch or minor release, never as a backport.

## Using a release safely

Releases are exact tags such as `v1.2.3`, with no moving `v1`, and they are immutable, so a published tag cannot be moved or deleted. Pin the exact tag and commit the SHA that `gh actions-lock` records in `.github/workflows/actions.lock`.

## How the project protects itself

The workflows pin actions by exact tag with their SHAs in `.github/workflows/actions.lock`, use no cache in the release workflow, run with the least permissions, and start with harden-runner in every job that holds a write or OIDC token. The [threat model](https://gregoiref.github.io/actionshelf/explanation/threat-model/) and the [decision records](https://gregoiref.github.io/actionshelf/adr/) give the details and their sources.
