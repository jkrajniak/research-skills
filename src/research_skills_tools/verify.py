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


def pinned_rows(text):
    """Yield (path, sha256, superseded) for every table row that pins something."""
    superseded_level = 0  # heading level of the open "Superseded" section
    for line in text.splitlines():
        line = line.strip()
        heading = HEADING.match(line)
        if heading:
            level = len(heading[1])
            if heading[2].lower().startswith("superseded"):
                superseded_level = level
            elif level <= superseded_level:
                superseded_level = 0
            continue
        if not line.startswith("|"):
            continue
        cells = [c.strip().strip("`").strip() for c in line.strip("|").split("|")]
        path = cells[1] if len(cells) > 1 else ""
        sha = cells[2].lower() if len(cells) > 2 else ""
        if not (any(ARTIFACT.search(c) for c in cells) or SHA256.fullmatch(sha)):
            continue
        yield path, sha, bool(superseded_level) or "(superseded)" in line.lower()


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

    root = Path(a.workspace_root)
    checked = failures = 0
    for path, sha, superseded in pinned_rows(evidence.read_text(encoding="utf-8")):
        checked += 1
        target = resolve(path, root)
        if target is None or not SHA256.fullmatch(sha):
            print(f"UNPARSEABLE  {path or '(no path)'}")
        elif not target.is_file():
            if superseded:
                print(f"GONE         {path} (superseded)")
                continue
            print(f"MISSING      {path}")
        else:
            actual = digest(target)
            if actual == sha:
                print(f"OK           {path}")
                continue
            print(f"MISMATCH     {path}\n  expected {sha}\n  actual   {actual}")
        failures += 1

    if not checked:
        print(f"No pinned artifacts in {evidence}.")
    elif failures:
        print(f"\n{failures}/{checked} pinned artifacts failed the integrity check.")
    else:
        print(f"\n{checked}/{checked} pinned rows passed.")
    return 1 if failures else 0
