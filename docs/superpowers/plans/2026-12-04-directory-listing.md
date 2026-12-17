# Directory Listing Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A text-only `plugin/` folder the directory can accept, with its tooling in the `research-skills-tools` package and a working evidence check.

**Architecture:** The repository root holds the Python package, tests and marketplace manifest. `plugin/` holds everything Claude Code loads. Skills call a pinned `uvx` command instead of bundled scripts.

**Tech Stack:** Python >= 3.9, standard library only, `hatchling` build backend, `pytest`, `uv`, GitHub Actions.

**Spec:** `docs/superpowers/specs/2026-12-04-directory-listing-design.md`

## Global Constraints

- Package `research-skills-tools`, module `research_skills_tools`, version `0.1.0`, no runtime dependencies. Plugin version `1.2.0`.
- Skills invoke exactly `uvx research-skills-tools==0.1.0 <command>`.
- `plugin/` contains only `.md`, `.txt`, `.json`, `.yaml`, `.png`, `.jpg`, `.gif`, `.webp`, `.ico` and `LICENSE`; non-image files total at most 500 KiB.
- `allowed-tools` entries are only `Read`, `Grep`, `Glob`, `LS`.
- `marketplace.json` stays at the root, known fields only, `source: "./plugin"`.
- No script bodies embedded in Markdown. One copy of each skill, manifest and script (`plugin/LICENSE` is the one tested copy).
- No behaviour changes in `check`, `numbers`, `diff`.
- Work in `.worktrees/directory-review`. Commit locally; no push, publish or submission. No AI attribution in commits or files.

## Review Focus

1. An evidence row with an uppercase SHA-256: it should compare equal, not fail (Task 1).
2. An evidence file with CRLF line endings or extra cell padding: rows are still checked (Task 1).
3. An artifact path containing `..` after the optional leading `../`: rejected as a failure, never read (Task 1).
4. `template` aimed at an existing file: refuses, leaves it unchanged (Task 3).
5. `verify` run outside a research repo: exit 1 naming the missing file, no traceback (Task 1).

---

### Task 1: Package skeleton and `verify`

**Files:**
- Create: `pyproject.toml`, `src/research_skills_tools/{__init__.py,cli.py,verify.py}`, `tests/test_verify.py`
- Delete: `scripts/check_evidence_integrity.sh`

**Interfaces:**
- Produces: `cli.main(argv: list[str] | None = None) -> int`, console script `research-skills-tools`. `verify.main(argv: list[str]) -> int`. Usage: `verify [WORKSPACE_ROOT] [--evidence PATH]`, defaults `..` and `experiments/EVIDENCE_BASE.md`, both relative to the current directory.

- [ ] **Step 1: Write failing tests** in `tests/test_verify.py`. A `workspace` fixture creates `p-artifacts/a.tar.gz` and `p-research/experiments/`, and changes into `p-research`. `row(path, sha, role="Final")` returns `| {role} | \`{path}\` | \`{sha}\` | ✓ 2026-01-01 | C3, C7 |`.

```python
BAD = "0" * 64

def test_wrong_hash_fails(ws):              # the regression: previously exit 0
    ws.evidence(row("p-artifacts/a.tar.gz", BAD))
    assert main([]) == 1

@pytest.mark.parametrize("path", ["p-artifacts/a.tar.gz", "../p-artifacts/a.tar.gz"])
def test_right_hash_passes(ws, path):
    ws.evidence(row(path, ws.sha)); assert main([]) == 0

def test_uppercase_hash_passes(ws):
    ws.evidence(row("p-artifacts/a.tar.gz", ws.sha.upper())); assert main([]) == 0

@pytest.mark.parametrize("sha", ["abc123", "<sha256>", ""])
def test_unparseable_hash_fails(ws, sha):
    ws.evidence(row("p-artifacts/a.tar.gz", sha)); assert main([]) == 1

def test_missing_file_fails(ws):
    ws.evidence(row("p-artifacts/gone.tar.gz", BAD)); assert main([]) == 1

def test_superseded_missing_ok_but_wrong_hash_fails(ws):
    ws.evidence(row("p-artifacts/gone.tar.gz", BAD, "Old (superseded)")); assert main([]) == 0
    ws.evidence("## Superseded\n" + row("p-artifacts/a.tar.gz", BAD)); assert main([]) == 1

def test_crlf_and_padding_still_checked(ws):
    ws.evidence("|  Final  |   `p-artifacts/a.tar.gz`   |  `%s`  | ok |\r\n" % BAD); assert main([]) == 1

def test_traversal_rejected(ws):
    ws.evidence(row("p-artifacts/../../x", BAD)); assert main([]) == 1

def test_no_rows_passes(ws):
    ws.evidence("# Evidence\n"); assert main([]) == 0

def test_missing_evidence_file(ws, capsys):
    assert main([]) == 1; assert "EVIDENCE_BASE.md" in capsys.readouterr().err
```

- [ ] **Step 2:** Run `uv run --with pytest pytest tests/test_verify.py`. Expected: FAIL (module missing).
- [ ] **Step 3: Implement.** A row is any `|` line with a cell that is a backticked path containing `-artifacts/` or `-code/`. Path is the second cell, hash the third. Print `OK`, `MISSING`, `MISMATCH` or `UNPARSEABLE` per row. `cli.main` dispatches the first argument to a subcommand and returns 2 with usage on an unknown one.
- [ ] **Step 4:** Run the tests again. Expected: all PASS.
- [ ] **Step 5:** `git rm` the shell script and commit: `Add research-skills-tools with a working evidence check`.

### Task 2: Move `check` and `numbers`

**Files:**
- Move: `scripts/check_paper_consistency.py` → `src/research_skills_tools/check.py`; `scripts/build_numbers_tex.py` → `src/research_skills_tools/numbers.py`
- Modify: `cli.py`; Test: `tests/test_check_numbers.py`

**Interfaces:**
- Produces: `check.main(argv: list[str]) -> int`, `numbers.main(argv: list[str]) -> int`, where `argv` excludes the program name.

- [ ] **Step 1:** Before moving, run both old scripts on a fixture (a `.tex` containing `for the. melamine`, and a one-entry registry with value `1913`, fmt `{:.0f}`, unit `K`) and keep the outputs as expected values.
- [ ] **Step 2:** Write tests through `cli.main`: `test_check_reports_debris` asserts exit 1 and `debris` in output; `test_numbers_writes_tex` asserts exit 0 and `1913\,K` in the file; `test_numbers_usage` asserts exit 2 with no arguments. Run; expected FAIL.
- [ ] **Step 3:** `git mv`, change only the entry-point signatures and usage text.
- [ ] **Step 4:** Run all tests (PASS) and diff outputs against Step 1 (identical).
- [ ] **Step 5:** Commit: `Move paper check and numbers build into the package`.

### Task 3: `diff` and `template`

**Files:**
- Move: `scripts/make_change_excerpts.py` → `src/research_skills_tools/diff.py`; `templates/action_brief.tex` and `templates/revision_patch.py` → `src/research_skills_tools/data/`
- Create: `src/research_skills_tools/template.py`, `tests/test_diff_template.py`

**Interfaces:**
- Produces: `diff.main(argv: list[str]) -> int`; `template.main(argv: list[str]) -> int` with usage `template {action-brief|revision-patch} [-o PATH]`, default output `action_brief.tex` or `revision_patch.py`.

- [ ] **Step 1:** Write tests: `test_template_writes_each` (exit 0, bytes equal the packaged data); `test_template_refuses_overwrite` (exit 1, content unchanged); `test_template_unknown` (exit 2); `test_diff_without_latexdiff` (`PATH` emptied, `SystemExit` message contains `latexdiff not found`). Run; expected FAIL.
- [ ] **Step 2:** Implement, reading data through `importlib.resources.files`.
- [ ] **Step 3:** Run tests (PASS). Run `uv build`, then `uvx --from dist/*.whl research-skills-tools template action-brief -o <scratch>/b.tex`. Expected: file written, proving data ships in the wheel.
- [ ] **Step 4:** Commit: `Move revision diff and templates into the package`.

### Task 4: Create `plugin/`

**Files:**
- Move: `.claude-plugin/plugin.json`, `skills/`, remaining `templates/` → under `plugin/`
- Create: `plugin/LICENSE`, `plugin/README.md`, `tests/test_plugin_folder.py`
- Modify: `.claude-plugin/marketplace.json`, `.gitignore`

- [ ] **Step 1:** Write tests: `test_only_accepted_types`, `test_text_size_under_500k`, `test_allowed_tools_read_only` (every `SKILL.md`), `test_license_identical`, `test_template_links_resolve` (every relative `../../templates/X` in a skill exists from that skill's folder), `test_marketplace_source` equals `./plugin`. Run; expected FAIL.
- [ ] **Step 2:** Move files, set `source` and plugin version `1.2.0`, ignore `plugin/evals/results/`, `dist/`. `plugin/README.md` includes `/plugin install research-skills --marketplace jkrajniak/research-skills`.
- [ ] **Step 3:** Fix template links from `../templates/` to `../../templates/` (the old form points at a nonexistent `skills/templates/`).
- [ ] **Step 4:** Tests PASS; `claude plugin validate plugin --profile directory` shows only the icon warning.
- [ ] **Step 5:** Commit: `Move the plugin into its own text-only folder`.

### Task 5: Point skills and docs at the package

**Files:**
- Modify: `plugin/skills/research-{action-brief,artifact-archive,project-init,paper-outline,paper-audit,manuscript-revision,revision-diff}/SKILL.md`, `README.md`, `plugin/README.md`

- [ ] **Step 1:** Add to `tests/test_plugin_folder.py`: `test_no_script_references` (no `scripts/*.py|sh` of this plugin and no `../../templates/*.tex|py` in `plugin/`; user-project examples such as `scripts/run_bench.py` are fine) and `test_pinned_version_matches` (every `research-skills-tools==V` equals the `pyproject.toml` version). Run; expected FAIL.
- [ ] **Step 2:** Replace each call with the pinned command. Project init stops copying scripts and `action_brief.tex`; it tells existing workspaces to replace `scripts/check_evidence_integrity.sh` with `verify` and re-run it. READMEs state that `uv` is required.
- [ ] **Step 3:** Tests PASS. Commit: `Call the pinned tools package from the skills`.

### Task 6: Eval suite

**Files:**
- Copy: `../add-evals/evals/*/` (not `results/`) → `plugin/evals/`

- [ ] **Step 1:** Copy. In `research-experiment-log/graders/criterion-1.md` accept a clearly marked placeholder when no commit is available. In `research-action-brief/graders/criterion-2.md` accept a stated "unlikely to end the project".
- [ ] **Step 2:** Run `claude plugin eval plugin --runs 3 -j 4 --max-cost-usd 10 --threshold 0.8 --trust-plugin --no-publish`. Record scores as they come; do not edit graders again to raise them.
- [ ] **Step 3:** Re-run `uv run --with pytest pytest`. Commit: `Add plugin eval suite`.

### Task 7: Release workflow and icon draft

**Files:**
- Create: `.github/workflows/release.yml`; icon draft in the session scratchpad

- [ ] **Step 1:** Workflow on tags `tools-v*`: job `test` runs pytest, job `publish` (needs `test`, environment `pypi`, `id-token: write`) runs `uv build` and `pypa/gh-action-pypi-publish`. It fails if the tag differs from the package version.
- [ ] **Step 2:** Draw a 1024 px square PNG draft and show it. Add it as `plugin/.claude-plugin/icon.png` only after the owner approves.
- [ ] **Step 3:** Commit: `Add trusted-publishing release workflow`.

## Owner steps afterwards, in order

1. On PyPI, add a pending trusted publisher: project `research-skills-tools`, repo `jkrajniak/research-skills`, workflow `release.yml`, environment `pypi`.
2. Merge, tag `tools-v0.1.0`, confirm the package installs.
3. Submit the `plugin/` folder to the directory. Publishing must come first, or the skills call a package that does not exist.
