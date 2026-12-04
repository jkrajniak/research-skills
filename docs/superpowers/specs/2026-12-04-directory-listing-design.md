# Design: text-only plugin plus a tools package

## Intent

Get `research-skills` accepted into the plugin directory without losing its
tooling. The directory refused the current version because it ships scripts
and `.tex`/`.py`/`.sh` files, and pre-approves tools beyond Read, Grep, Glob, LS.

## Goals

- A `plugin/` folder holding only accepted file types (Markdown, text, JSON,
  YAML, PNG/JPEG/GIF/WebP/ICO), under 500 KiB excluding images.
- The tooling published to PyPI as `research-skills-tools`.
- The evidence integrity check fails on a wrong hash.

## Non-goals

- Behaviour changes to the paper-checking, numbers and diff scripts.
- Becoming a Verified organization.

## Anti-goals

- Scripts embedded in Markdown to get past the file-type rule.
- Two hand-maintained copies of any skill, manifest or script.

## Constraints

- `allowed-tools` lists contain only Read, Grep, Glob, LS.
- `marketplace.json` has known fields only; it stays at the repo root with
  `source: "./plugin"`.
- The package uses the standard library only. `diff` still needs `latexdiff`
  and a TeX engine installed.
- Nothing is pushed, published or submitted without the owner's go-ahead.

## Approaches

- **A, tools package plus text-only plugin (chosen).** Keeps tested tooling;
  adds a package to release.
- **B, GitHub marketplace only.** No work, no directory listing.
- **C, reduced plugin without tooling.** Quicker, weaker skills.

## Layout

```
.claude-plugin/marketplace.json
plugin/
  .claude-plugin/{plugin.json, icon.png}
  skills/  templates/  evals/  README.md  LICENSE
pyproject.toml
src/research_skills_tools/
tests/
README.md  LICENSE
.github/workflows/release.yml
```

`plugin/templates/` keeps the Markdown and JSON templates. The `.tex` and
patch-script templates move into the package. `plugin/LICENSE` is a copy of
the root license; a test asserts they are identical.

## Command line

| Command | Replaces |
|---|---|
| `check` | `scripts/check_paper_consistency.py` |
| `numbers` | `scripts/build_numbers_tex.py` |
| `diff` | `scripts/make_change_excerpts.py` |
| `verify` | `scripts/check_evidence_integrity.sh`, ported to Python |
| `template <name>` | writes `action-brief` or `revision-patch` |

Skills call a pinned version: `uvx research-skills-tools==0.1.0 <command>`.
Project init stops copying scripts into new workspaces.

## `verify` behaviour

- Reads path and SHA-256 from the documented row:
  `| role | `path` | `sha256` | verified | claims |`.
- Accepts paths relative to the workspace root, with or without a leading `../`.
- Fails on any row naming an artifact path whose hash cannot be parsed.
- Skips rows in the "Superseded" section and rows marked `(superseded)`
  only for the missing-file case; a present file with a wrong hash still fails.
- An evidence file with no artifact rows passes with a message.
- A wrong-hash regression test is written first.

## Release

GitHub Actions with PyPI trusted publishing, triggered by a version tag. The
owner configures the publisher on PyPI.

## Also included

- The permission and manifest fixes already on `directory-review`.
- The eval suite from `add-evals`, with the `experiment-log` rubric accepting a
  marked commit placeholder and the `action-brief` rubric accepting an honest
  "unlikely to end the project".
- An icon draft for separate approval (the listing icon may be set only once).

## Risks

- The review may also object to skills that run a downloaded package.
- Existing workspaces keep their broken copied script until switched to `verify`.
- Users need `uv`.
- The `web-search-*` name-clash refusal is unexplained and not addressed here.

## Left to the builder

Module split inside the package, test fixtures, and CI details.
