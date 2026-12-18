# research-workflow

Eleven [Claude Code](https://claude.com/claude-code) skills for running a computational research project reproducibly: the workspace layout, logging, and evidence-tracking habits that make a six-month-old result explainable again, and the paper-writing habits that keep the manuscript consistent with that evidence (one home per fact, one source per number).

## Starting a new project

Write the brief before you write anything else:

1. **[`research-action-brief`](plugin/skills/research-action-brief)**: a one-page circulable brief: the question, the experiment, a staged plan, exactly what you need from collaborators. Get a "go" before investing further.
2. **[`research-project-init`](plugin/skills/research-project-init)**: once the brief has buy-in, bootstrap the code / paper / private-notebook / artifacts workspace split.
3. Then, as the project runs: `research-experiment-log`, `research-decision-record`, and `research-artifact-archive` keep every run, choice, and result traceable; `rigorous-debugging-discipline` covers the hard-to-localize-bug case.

## Writing the paper

Repetition and numbers that disagree between text and tables come from retyping facts by hand and patching one section at a time. Three skills prevent and repair that, and a fourth shows co-authors what a revision changed:

1. **[`research-paper-outline`](plugin/skills/research-paper-outline)**: before drafting, build a claim ledger (each claim, its evidence, its one home section), a numbers registry, and a glossary. Abstract and Conclusions are written last, from the ledger.
2. **[`research-paper-audit`](plugin/skills/research-paper-audit)**: after every draft or revision round, run the lint script and a semantic pass for drifting numbers, duplicated content, terminology drift, overclaiming, and edit debris.
3. **[`research-manuscript-revision`](plugin/skills/research-manuscript-revision)**: when a draft already has inline author notes and audit findings, apply them safely: triage each note, edit through an all-or-nothing patch script on a working copy, compile and re-audit, and deliver a change log that separates what was fixed from what only the author can answer.
4. **[`research-revision-diff`](plugin/skills/research-revision-diff)**: when the revision is ready for co-author review, build a readable change view from the submitted and the current source: the full paper with additions in blue and deletions removed, and an excerpt PDF with only the changed paragraphs and one paragraph of context around each.

## Reviewing someone else's paper

**[`research-peer-review`](plugin/skills/research-peer-review)**: referee a manuscript from what it and its released material show: recompute the tables, test the claims, inspect the data and the novelty statements, then write the report for the authors and a plain-text note for the editor. It does not rerun the study.

## What's in here

| Skill | Use when |
|---|---|
| [`research-action-brief`](plugin/skills/research-action-brief) | Starting a new project, or an existing longer proposal needs a one-page version a collaborator will actually read |
| [`research-project-init`](plugin/skills/research-project-init) | The brief has buy-in. Bootstraps the code / paper / private-notebook / artifacts split |
| [`research-experiment-log`](plugin/skills/research-experiment-log) | Before or after a non-trivial run. Records the exact command, commit, and outputs |
| [`research-decision-record`](plugin/skills/research-decision-record) | A parameter, baseline, or methodology choice a reviewer might later question |
| [`research-artifact-archive`](plugin/skills/research-artifact-archive) | After a run whose outputs will back a paper claim. Hash-and-timestamp before the next run overwrites it |
| [`rigorous-debugging-discipline`](plugin/skills/rigorous-debugging-discipline) | Chasing an intermittent or hard-to-localize bug in numerical/scientific code |
| [`research-paper-outline`](plugin/skills/research-paper-outline) | Before drafting or restructuring a paper. Claim ledger, numbers registry, glossary, one home per fact |
| [`research-paper-audit`](plugin/skills/research-paper-audit) | After each draft or revision round, and before submission. Finds repetition, number drift, overclaims, debris |
| [`research-manuscript-revision`](plugin/skills/research-manuscript-revision) | A draft full of `% XX:` notes or audit findings needs a careful cleanup pass with a change log |
| [`research-revision-diff`](plugin/skills/research-revision-diff) | A revision is ready for co-authors or a resubmission and they should see every change without wading through a strike-through diff |
| [`research-peer-review`](plugin/skills/research-peer-review) | You are asked to referee a manuscript and need comments to the authors and a note to the editor |

None of these are specific to one field. They came out of computational-physics and ML/OR work, but the underlying problem (a claim that can't be traced back to the run that produced it, or a project that never got off the ground because nobody would read the proposal) shows up anywhere code produces numbers that end up in a paper.

## Install

As a Claude Code plugin:

```
/plugin install research-workflow --marketplace jkrajniak/research-skills
```

Or copy a single skill into a project's `.claude/skills/` (or `~/.claude/skills/`):

```bash
git clone https://github.com/jkrajniak/research-skills
cp -r research-skills/plugin/skills/research-experiment-log ~/.claude/skills/
```

Skills that use templates expect `plugin/templates/` two levels up, so install the plugin for those.

## Command-line tools

The skills call the `research-skills-tools` package, built from `src/` in this repository.
It is standard library only, and usable on its own with [`uv`](https://docs.astral.sh/uv/):

| Command | Does |
|---|---|
| `check` | Lints a LaTeX manuscript for drifting numbers, repetition and edit debris |
| `numbers` | Turns the numbers registry into `\num{key}` LaTeX macros |
| `diff` | Builds blue-addition and changed-paragraph views of a revision (needs `latexdiff` and a TeX engine) |
| `verify` | Checks every artifact pinned in `EVIDENCE_BASE.md` against its SHA-256 |
| `template` | Writes the action-brief LaTeX skeleton or the revision patch script |

```bash
uvx research-skills-tools==0.1.0 numbers paper/numbers.json paper/numbers.tex
uvx research-skills-tools==0.1.0 check paper/main.tex \
    --numbers paper/numbers.json --glossary paper/glossary.json --claims paper/claims.md
```

## Repository layout

`plugin/` is the Claude Code plugin (Markdown and JSON only). `src/` and `tests/` are the tools package.

```bash
uv run --with pytest pytest
```

## License

MIT. See [LICENSE](LICENSE).
