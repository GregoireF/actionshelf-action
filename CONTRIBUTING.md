# Contributing

The action runs in other repositories' CI, so it stays small: one composite step that runs `uvx actionshelf`. Features belong in [actionshelf](https://github.com/GregoireF/actionshelf), and this repository only exposes them.

## Before you open a pull request

```sh
uv run --no-project --with ruamel.yaml==0.19.1 --with pytest==9.2.0 pytest tests   # in a Linux shell
uvx check-jsonschema@0.35.0 --schemafile https://json.schemastore.org/github-action.json action.yml
```

Inputs reach the script through `env:` and are validated before use. A new input comes with a test that passes it a hostile value.

A new command maps to one `actionshelf` call and gets a test in `tests/test_action.py`.

## Commits, pull requests and releases

Every commit carries a sign-off (`git commit -s`), which certifies the [Developer Certificate of Origin](https://developercertificate.org/).

The title is a gitmoji, then a Conventional Commits type, an optional scope and a short subject, for example `🐛 fix(action): reject an empty version`.

A change that users see adds a fragment in `changelog.d/`, as its README explains.

The documentation and the comments are written in English, in full sentences, without bold lead-ins or em dashes.

Releases are exact tags (`vX.Y.Z`) on immutable releases, with no moving major tag.

A security problem goes through [SECURITY.md](SECURITY.md), never through a public issue.
