# research-skills-tools

Command-line tools for reproducible research with LaTeX manuscripts. They are
the companion to the [research-workflow](https://github.com/jkrajniak/research-skills)
plugin for Claude Code, and also work on their own.

Python 3.9+, no Python dependencies.

```bash
uvx research-skills-tools --help
```

| Command | What it does |
|---|---|
| `check` | Lints a manuscript for consistency problems and leftover draft text |
| `numbers` | Builds a `.tex` file of macros from a JSON registry of reported numbers |
| `diff` | Writes a revision view with additions in blue and deletions removed (needs `latexdiff`) |
| `verify` | Checks that the artifacts pinned in `EVIDENCE_BASE.md` still match their recorded SHA-256 |
| `template` | Writes a starter file: a LaTeX action brief or a revision patch script |

Run `research-skills-tools <command> --help` for options.

Source, issues and documentation:
<https://github.com/jkrajniak/research-skills>

MIT licensed.
