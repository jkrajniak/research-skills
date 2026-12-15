"""Verify that every artifact pinned in experiments/EVIDENCE_BASE.md still
hashes to its recorded SHA-256.

Pinned rows look like:

    | role | `<proj>-artifacts/file.tar.gz` | `<sha256>` | verified | claims |

Paths are relative to the workspace root; a leading ``../`` is accepted.
A row that names an artifact but cannot be checked is a failure, never a skip.
"""
import argparse
import hashlib
import re
import sys
from pathlib import Path, PurePosixPath

ARTIFACT = re.compile(r"[\w.-]+-(?:artifacts|code)/")
SHA256 = re.compile(r"[0-9a-f]{64}")
HEADING = re.compile(r"(#+)\s*(.*)")
SETEXT = re.compile(r"=+|-+")
LINE_MARKERS = re.compile(r"^(?:>\s*|[-*+]\s+|\d+\.\s+)+")  # blockquote and list prefixes


def headings_and_lines(text):
    """Yield (level, text) for every line; level is 0 for lines that are not headings."""
    lines = [line.strip() for line in text.splitlines()]
    i = 0
    while i < len(lines):
        line = lines[i]
        atx = HEADING.match(line)
        under = lines[i + 1] if i + 1 < len(lines) else ""
        if atx:
            yield len(atx[1]), atx[2]
        elif line and "|" not in line and SETEXT.fullmatch(under):
            yield (1 if under[0] == "=" else 2), line
            i += 1
        else:
            yield 0, line
        i += 1


def pinned_rows(text):
    """Yield (path, sha256, superseded) for every table row that pins something."""
    superseded_level = 0  # heading level of the open "Superseded" section
    for level, line in headings_and_lines(text):
        if level:
            # A level-1 heading is the document title, never the Superseded section.
            if level > 1 and line.lower().startswith("superseded"):
                superseded_level = level
            elif level <= superseded_level:
                superseded_level = 0
            continue
        line = LINE_MARKERS.sub("", line)
        if "|" not in line:
            continue
        cells = [c.strip().strip("`").strip() for c in line.strip("|").split("|")]
        path = cells[1] if len(cells) > 1 else ""
        sha = cells[2].lower() if len(cells) > 2 else ""
        if not (any(ARTIFACT.search(c) for c in cells) or any(SHA256.fullmatch(c.lower()) for c in cells)):
            continue
        yield path, sha, bool(superseded_level) or "(superseded)" in cells[0].lower()


def resolve(path, root):
    """Return the file for a recorded path, or None if the path is not acceptable."""
    if path.startswith("../"):
        path = path[3:]
    if not ARTIFACT.match(path) or ".." in PurePosixPath(path).parts:
        return None
    return root / path


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main(argv):
    ap = argparse.ArgumentParser(prog="research-skills-tools verify", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("workspace_root", nargs="?", default="..")
    ap.add_argument("--evidence", default="experiments/EVIDENCE_BASE.md")
    a = ap.parse_args(argv)

    evidence = Path(a.evidence)
    if not evidence.is_file():
        print(f"{evidence} not found (run from the <proj>-research repo)", file=sys.stderr)
        return 1

    try:
        text = evidence.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeDecodeError) as e:
        print(f"cannot read {evidence}: {e}", file=sys.stderr)
        return 1

    root = Path(a.workspace_root)
    ok = gone = failures = 0
    for path, sha, superseded in pinned_rows(text):
        target = resolve(path, root)
        if target is None or not SHA256.fullmatch(sha):
            print(f"UNPARSEABLE  {path or '(no path)'}")
        elif not target.is_file():
            if superseded:
                print(f"GONE         {path} (superseded)")
                gone += 1
                continue
            print(f"MISSING      {path}")
        else:
            actual = digest(target)
            if actual == sha:
                print(f"OK           {path}")
                ok += 1
                continue
            print(f"MISMATCH     {path}\n  expected {sha}\n  actual   {actual}")
        failures += 1

    if not ok + gone + failures:
        print(f"No pinned artifacts in {evidence}.")
    else:
        print(f"\n{ok} OK, {gone} superseded and absent, {failures} failed.")
    return 1 if failures else 0
