from research_skills_tools.cli import main

TEX = ("\\documentclass{article}\n\\begin{document}\n\\section{Results}\n"
       "We did this for the. melamine case \\cite{missing}.\n\\end{document}\n")
REGISTRY = '{"a.peak": {"value": 1913, "fmt": "{:.0f}", "unit": "K", "source": "x.md"}}'


def test_check_reports_debris(tmp_path, capsys):
    tex = tmp_path / "main.tex"
    tex.write_text(TEX)
    assert main(["check", str(tex)]) == 1
    out = capsys.readouterr().out
    assert "[debris]" in out and "1 ERROR, 0 WARN, 0 INFO" in out


def test_numbers_writes_tex(tmp_path):
    src, dst = tmp_path / "numbers.json", tmp_path / "numbers.tex"
    src.write_text(REGISTRY)
    assert main(["numbers", str(src), str(dst)]) == 0
    assert "csname num@a.peak\\endcsname{1913\\,K}" in dst.read_text()


def test_numbers_usage(capsys):
    assert main(["numbers"]) == 2
    assert "research-skills-tools numbers" in capsys.readouterr().out
