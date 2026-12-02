---
name: research-revision-diff
description: Builds a readable change view of a revised LaTeX manuscript for co-authors and reviewers, with additions in blue, deleted text removed, and optionally only the changed paragraphs with one paragraph of context before and after. Use when a resubmission needs a marked-up copy, when co-authors ask "what changed since submission", or when a classic strike-through latexdiff is too noisy to read.
allowed-tools: [Read, Bash, Grep]
---

# Research Revision Diff

A strike-through latexdiff of a full paper is hard to read: deleted and added
text interleave, and most of the pages did not change. This skill produces
two views from the submitted and the current source:

| View | What it shows | For whom |
|---|---|---|
| `*_blue.pdf` | The whole paper as it now reads, additions in blue, deleted text gone | A co-author reading the new version and wanting to see what is new |
| `*_excerpts.pdf` | Only the changed paragraphs, each with one paragraph before and after, the rest as "[... unchanged text omitted ...]" | A quick review of every change in a few pages |

Neither replaces the classic strike-through diff, which some journals ask for
as the "marked-up manuscript". Keep that one too (`latexdiff old.tex new.tex`).

## When to use

- A revision is ready for co-author review and they should see every change
- You are preparing the resubmission and want to check nothing changed by accident
- You were asked for "just the changes, in context"

## Steps

### 1. Get the tools

```bash
which latexdiff && (which latexmk || which pdflatex || which tectonic)
```

If a piece is missing, install the smallest option and say so: on macOS
`brew install tectonic latexdiff` (about 20 MB, fetches TeX packages on first
use). `tectonic` is enough for both the manuscript and the views.

### 2. Recover the submitted source

```bash
git show <submitted-tag>:main.tex > old.tex      # the tag or commit of the submission
```

Tag every submission when it is made (`submitted-YYYY-MM-DD`) so this step is
one command. If the paper is split with `\input`, export the whole tree at the
tag and flatten it first (`latexpand`), since latexdiff reads a single file.

### 3. Compile the current paper once

The excerpts take their section, figure, and citation numbers from the
`.aux` of the real manuscript, so build it first.

```bash
tectonic -X compile main.tex --keep-intermediates     # or: pdflatex, bibtex, pdflatex x2
```

### 4. Build the views

Run from the directory that holds `main.tex`, the `.bib`, and the figures
(work on a scratch copy of the paper, not the repository):

```bash
python3 ../scripts/make_change_excerpts.py old.tex main.tex --aux main.aux --out changes
```

Writes `changes_blue.tex/.pdf` and `changes_excerpts.tex/.pdf`. `--context N`
changes the paragraphs kept around a change (default 1), `--no-compile` writes
the `.tex` only. The script patches the latexdiff markup by name, so it does
not depend on line numbers of the generated preamble.

### 5. Check before sending

- The blue view must have the same page count as the clean manuscript. If it
  does not, deleted text is leaking in or a float moved.
- Search the excerpt text for `??`: any hit is an unresolved reference (did
  step 3 run, and is `--aux` the right file?).
- Open at least the pages around a table, a figure, and an equation that
  changed. latexdiff can mangle markup inside math, captions, and tables.
- Spot-check that an old number you replaced is gone from the blue view.

## Pitfalls seen in practice

- **`latexdiff --flatten` after compiling** pulls the generated `main.bbl` in
  and breaks on `\csname` inside it. Do not flatten a directory that holds a
  compiled `.bbl`; the script does not use `--flatten`.
- **Excerpt blocks are paragraphs.** A table, figure, or list that contains a
  change comes in whole, because the script never cuts an environment in
  half. A few excerpts are therefore longer than one paragraph.
- **A fully deleted paragraph shows nothing** in the blue views. List removed
  passages from the strike-through diff or the change log instead.
- **Do not publish the paper or the diff** unless asked. They are working
  copies for the authors; put the PDFs in the artifacts folder, outside git.
