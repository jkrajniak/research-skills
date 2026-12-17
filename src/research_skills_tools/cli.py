"""Entry point: dispatch to one subcommand."""
import sys

from . import check, diff, numbers, template, verify

COMMANDS = {
    "check": check.main,
    "diff": diff.main,
    "numbers": numbers.main,
    "template": template.main,
    "verify": verify.main,
}


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv and argv[0] in COMMANDS:
        return COMMANDS[argv[0]](argv[1:]) or 0
    print(f"usage: research-skills-tools {{{','.join(COMMANDS)}}} ...", file=sys.stderr)
    return 0 if argv[:1] in (["-h"], ["--help"]) else 2
