"""Write one of the packaged starter files into the current directory."""
import argparse
import sys
from importlib.resources import files
from pathlib import Path

TEMPLATES = {"action-brief": "action_brief.tex", "revision-patch": "revision_patch.py"}


def main(argv):
    ap = argparse.ArgumentParser(prog="research-skills-tools template", description=__doc__)
    ap.add_argument("name", choices=sorted(TEMPLATES))
    ap.add_argument("-o", "--output", help="target path (default: the template's file name)")
    a = ap.parse_args(argv)

    source = TEMPLATES[a.name]
    target = Path(a.output or source)
    data = files("research_skills_tools").joinpath("data", source).read_bytes()
    try:
        with target.open("xb") as f:
            f.write(data)
    except FileExistsError:
        print(f"{target} already exists; not overwriting", file=sys.stderr)
        return 1
    except OSError as e:
        print(f"cannot write {target}: {e.strerror}", file=sys.stderr)
        return 1
    print(f"wrote {target}")
    return 0
