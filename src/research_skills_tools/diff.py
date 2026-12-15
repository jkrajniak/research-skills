#!/usr/bin/env python3
"""Build reviewer-friendly change views of a LaTeX manuscript.

Given the previous (submitted) source and the current source, produce:

  <out>/changes_blue.tex      full paper, additions in blue, deleted text removed
  <out>/changes_excerpts.tex  only the changed paragraphs, each with --context
                              paragraphs before and after, the rest replaced by
                              "[... unchanged text omitted ...]"

and, if a TeX engine is found (latexmk, pdflatex, or tectonic), the PDFs.

Needs `latexdiff` on PATH. Standard library only.

Usage:
    research-skills-tools diff OLD.tex NEW.tex [--aux NEW.aux] [--context 1]
                            [--out changes] [--no-compile]

NEW.aux (from a compile of NEW.tex) is optional but recommended: it supplies
the cross-reference numbers (via xr) and the citation order, so section,
figure, and citation numbers in the excerpts match the real manuscript.
Run the script from the directory that holds NEW.tex, its .bib, and figures.
"""
import argparse
import re
import shutil
import subprocess
import sys
from pathlib import Path


def run_latexdiff(old, new):
    if not shutil.which("latexdiff"):
        sys.exit("latexdiff not found on PATH (brew install latexdiff, or tlmgr install latexdiff)")
    # CFONT keeps additions and deletions in separate macros we can redefine.
    r = subprocess.run(["latexdiff", "--type=CFONT", old, new], capture_output=True, text=True)
    if not r.stdout.strip():
        sys.exit("latexdiff produced no output:\n" + r.stderr)
    return r.stdout


def blue_only(tex):
    """Show additions in blue, drop deletions."""
    # With hyperref, latexdiff puts the markup in \DIFaddtex and \DIFdeltex and
    # makes \DIFadd and \DIFdel wrappers around them. Without it, the markup is
    # in \DIFadd and \DIFdel themselves.
    suffix = "tex" if "\\providecommand{\\DIFaddtex}" in tex else ""
    for name, body in (("DIFadd", "{{\\protect\\color{blue} #1}}"), ("DIFdel", "{}")):
        macro = "\\providecommand{\\%s%s}" % (name, suffix)
        new = macro + "[1]" + body
        tex, n = re.subn("^" + re.escape(macro) + ".*$", lambda _: new, tex, count=1, flags=re.M)
        if not n:
            sys.exit("could not patch %s%s; latexdiff preamble changed?" % (name, suffix))
    return tex


def strip_comments(block):
    return "\n".join(l for l in block.split("\n") if not l.lstrip().startswith("%"))


def env_balance(block):
    t = strip_comments(block)
    return len(re.findall(r"\\begin\{", t)) - len(re.findall(r"\\end\{", t))


def split_blocks(body):
    """Paragraph blocks; paragraphs inside an open environment are merged so
    a figure, table, or list is never cut in half."""
    blocks, cur, depth = [], [], 0
    for para in re.split(r"\n\s*\n", body):
        cur.append(para)
        depth += env_balance(para)
        if depth <= 0:
            blocks.append("\n\n".join(cur))
            cur, depth = [], 0
    if cur:
        blocks.append("\n\n".join(cur))
    return blocks


def citation_order(aux):
    keys = []
    for m in re.finditer(r"\\citation\{([^}]*)\}", Path(aux).read_text()):
        for k in m.group(1).split(","):
            if k not in keys:
                keys.append(k)
    return keys


def excerpts(diff_tex, context, aux, aux_stem):
    pre, rest = diff_tex.split("\\begin{document}", 1)
    body, _ = rest.rsplit("\\end{document}", 1)
    m = re.search(r"\\bibliographystyle.*", body, re.S)
    bib = ""
    if m:
        bib, body = body[m.start():], body[:m.start()]
    blocks = split_blocks(body)
    changed = [bool(re.search(r"\\DIF(add|del)", strip_comments(b))) for b in blocks]
    keep = [False] * len(blocks)
    for i, c in enumerate(changed):
        if c:
            for j in range(max(0, i - context), min(len(blocks), i + context + 1)):
                keep[j] = True
    out, gap = [], False
    for b, k in zip(blocks, keep):
        if k:
            out.append(b)
            gap = False
        elif not gap:
            out.append("\\begin{center}\\textit{[\\dots\\ unchanged text omitted \\dots]}\\end{center}")
            gap = True
    head = ""
    if aux:
        # real section/figure numbers from the full manuscript, and the same
        # citation numbering (nocite in order of first citation)
        pre += "\\usepackage{xr}\\externaldocument{%s}\n" % aux_stem
        head = "\\nocite{%s}\n" % ",".join(citation_order(aux))
    doc = pre + "\\begin{document}\n" + head + "\n\n".join(out) + "\n\n" + bib + "\n\\end{document}\n"
    return doc, sum(changed), sum(keep), len(blocks)


def compile_tex(path):
    stem = Path(path).stem
    d = str(Path(path).parent)
    if shutil.which("latexmk"):
        cmd = ["latexmk", "-pdf", "-interaction=nonstopmode", "-halt-on-error", Path(path).name]
    elif shutil.which("tectonic"):
        cmd = ["tectonic", "-X", "compile", Path(path).name]
    elif shutil.which("pdflatex"):
        cmd = ["sh", "-c", "pdflatex -interaction=nonstopmode %s.tex && bibtex %s; "
               "pdflatex -interaction=nonstopmode %s.tex && pdflatex -interaction=nonstopmode %s.tex"
               % ((stem,) * 4)]
    else:
        print("no TeX engine found; compile %s yourself" % path)
        return
    r = subprocess.run(cmd, cwd=d, capture_output=True, text=True)
    pdf = Path(d) / (stem + ".pdf")
    print(("built " if pdf.exists() else "FAILED ") + str(pdf))
    if not pdf.exists():
        print(r.stdout[-1500:], r.stderr[-1500:])


def main(argv=None):
    ap = argparse.ArgumentParser(prog="research-skills-tools diff", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("old")
    ap.add_argument("new")
    ap.add_argument("--aux", help="NEW.aux from a compile of NEW.tex")
    ap.add_argument("--context", type=int, default=1, help="paragraphs kept around each change (default 1)")
    ap.add_argument("--out", default="changes", help="output file prefix (default: changes)")
    ap.add_argument("--no-compile", action="store_true")
    a = ap.parse_args(argv)

    new_dir = Path(a.new).resolve().parent
    full = blue_only(run_latexdiff(a.old, a.new))
    # outputs live next to NEW.tex so \includegraphics, \bibliography, \input resolve
    p_full = new_dir / (a.out + "_blue.tex")
    p_full.write_text(full)
    aux_stem = Path(a.aux).stem if a.aux else None
    if a.aux and Path(a.aux).resolve().parent != new_dir:
        sys.exit("--aux must sit in the same directory as NEW.tex")
    doc, n_ch, n_keep, n_all = excerpts(full, a.context, a.aux, aux_stem)
    p_ex = new_dir / (a.out + "_excerpts.tex")
    p_ex.write_text(doc)
    print("%d paragraph blocks, %d changed, %d shown in excerpts" % (n_all, n_ch, n_keep))
    print("wrote", p_full, "and", p_ex)
    if not a.no_compile:
        compile_tex(p_full)
        compile_tex(p_ex)


if __name__ == "__main__":
    sys.exit(main())
