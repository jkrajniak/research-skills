---
name: research-peer-review
description: Use when asked to referee or peer review someone else's manuscript, write a reviewer report, comments to the authors or a confidential note to the editor, or pick a review recommendation. Not for auditing your own draft (research-paper-audit).
allowed-tools: [Read, Write, Edit, Bash, Grep, WebSearch]
---

# Research Peer Review

Referee a manuscript from what it and its released material show. Every point
in the report names its evidence, and the report says only what was checked.

## Scope

A review checks the authors' work. It does not redo it.

| In scope | Only if the user asks |
|---|---|
| Recompute averages, percentages, ranges from the printed tables | Rerun experiments or simulations |
| Test each textual claim against its table or figure | Reimplement the method or write a competing one |
| Inspect released data and code against their description (sizes, parameters, labels) | Long jobs of any kind |
| Look up prior work and cited results | |

If a concern can only be settled by rerunning, ask the authors to do it.

## Before reading

- Read the review request and the journal's guidelines. Note the review type
  (anonymous or open), the recommendation options, and the required parts.
- The manuscript is confidential. Tell the user to check the journal's rule on
  AI tools for reviewers. Keep the title, abstract and sentences from the
  manuscript out of searches and other outside services; search by topic.
- In anonymous review, do not look for who wrote it (file metadata, searches
  for the authors). If the manuscript identifies them anyway, tell the editor.
- Work outside the journal file. Note what text extraction lost (equations,
  figures, tables) and list those parts as not checked.

## Checks

1. **Numbers.** Recompute every summary row, overall average and percentage.
2. **Text against tables.** Check each "in all cases", "always", "first",
   "best" and each threshold against every cell it covers. Abstract and
   conclusions first.
3. **Released material.** Open it. Does it hold what the paper says: counts,
   parameter values, instance or sample properties, seeds, code, versions? A
   mismatch is a finding; verify it a second way before reporting it.
4. **Evidence strength.** Are the differences larger than the noise, error
   bars, convergence tolerance or optimality gap? Is a single run or random
   draw carrying a claim?
5. **Reproducibility.** Software versions, settings, hardware, data, code.
6. **Novelty.** Test each "first" and "no earlier work" against standard
   benchmarks, neighbouring problems and the cited authors' related papers.
   Check that cited methods are described correctly.
7. **Misconduct and overlap.** Say what was and was not checked. A shared
   headline result elsewhere is a question for the editor, not a verdict.

For computational optimisation papers, also check: realised against nominal
instance parameters, solver version and non-default settings, incumbents that
are not proven optimal, weak bounds, symmetry, and per-instance comparisons.

## Deliverables

| File | Contents |
|---|---|
| `review_for_authors` (PDF) | Summary, major comments, minor comments, what would make it publishable. No recommendation. No reviewer identity |
| `note_to_editor.txt` | Plain text to paste into the journal form, one line per paragraph: recommendation, main reasons, anonymity, overlap, misconduct, competing interests |
| `note_to_editor` (PDF) | Only if the journal takes a file |

- Give the recommendation in the journal's own wording. An OJS form offers
  Accept Submission, Revisions Required, Resubmit for Review, Resubmit
  Elsewhere, Decline Submission. New experiments mean a new review round.
- Major comments are ordered by how much they change the conclusions. Each
  says what is wrong, where, and what would fix it.
- Never declare competing interests for the user without asking them to
  confirm the sentence.

## Before handing over

Tell the user, briefly:

- which claims rest only on search summaries or abstracts, not full text;
- which parts were not checked (lost in extraction, paywalled, blocked);
- that the recommendation is theirs to decide, and the closest alternative;
- what to confirm: competing interests, journal rule on AI tools.

## Common mistakes

| Mistake | Instead |
|---|---|
| Rerunning the study to test it | Name the doubt and ask the authors for the evidence |
| Recommendation worded unlike the form | Copy the form's option |
| "Novel claim is false" from a search snippet | Read the source, or say it is unverified |
| Praise or blame without a location | Quote the table, section or number |
