import shutil
from importlib.resources import files

import pytest

from research_skills_tools.cli import main
from research_skills_tools.diff import blue_only

TEMPLATES = [("action-brief", "action_brief.tex"), ("revision-patch", "revision_patch.py")]


@pytest.mark.parametrize("name,filename", TEMPLATES)
def test_template_writes_each(tmp_path, monkeypatch, name, filename):
    monkeypatch.chdir(tmp_path)
    assert main(["template", name]) == 0
    packaged = files("research_skills_tools").joinpath("data", filename).read_bytes()
    assert (tmp_path / filename).read_bytes() == packaged


def test_template_refuses_overwrite(tmp_path):
    target = tmp_path / "mine.tex"
    target.write_text("mine")
    assert main(["template", "action-brief", "-o", str(target)]) == 1
    assert target.read_text() == "mine"


def test_template_unknown():
    with pytest.raises(SystemExit) as e:
        main(["template", "nope"])
    assert e.value.code == 2


def test_diff_without_latexdiff(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("PATH", "")
    for name in ("old.tex", "new.tex"):
        (tmp_path / name).write_text("\\begin{document}x\\end{document}\n")
    with pytest.raises(SystemExit) as e:
        main(["diff", "old.tex", "new.tex", "--no-compile"])
    assert "latexdiff not found" in str(e.value.code)


def preamble(add, delete):
    return (
        "\\providecommand{\\%s}[1]{{\\protect\\color{blue} \\sf #1}} %%DIF PREAMBLE\n" % add
        + "\\providecommand{\\%s}[1]{{\\protect\\color{red} \\scriptsize #1}} %%DIF PREAMBLE\n" % delete
    )


@pytest.mark.parametrize("add,delete", [("DIFadd", "DIFdel"), ("DIFaddtex", "DIFdeltex")])
def test_blue_only_patches_both_macro_namings(add, delete):
    out = blue_only(preamble(add, delete))
    assert "\\providecommand{\\%s}[1]{{\\protect\\color{blue} #1}}" % add in out
    assert "\\providecommand{\\%s}[1]{}" % delete in out
    assert "color{red}" not in out


def test_blue_only_leaves_hyperref_wrappers_alone():
    wrappers = (
        "\\providecommand{\\DIFadd}[1]{\\texorpdfstring{\\DIFaddtex{#1}}{#1}}\n"
        "\\providecommand{\\DIFdel}[1]{\\texorpdfstring{\\DIFdeltex{#1}}{}}\n"
    )
    assert blue_only(preamble("DIFaddtex", "DIFdeltex") + wrappers).endswith(wrappers)


@pytest.mark.parametrize("missing", [0, 1])
def test_blue_only_fails_if_either_macro_is_missing(missing):
    lines = preamble("DIFadd", "DIFdel").splitlines(True)
    del lines[missing]
    with pytest.raises(SystemExit) as e:
        blue_only("".join(lines))
    assert "could not patch" in str(e.value.code)


@pytest.mark.skipif(not shutil.which("latexdiff"), reason="needs latexdiff")
@pytest.mark.parametrize("packages", ["", "\\usepackage{hyperref}\n"], ids=["plain", "hyperref"])
def test_diff_with_real_latexdiff(tmp_path, packages):
    for name, word in (("old.tex", "bad"), ("new.tex", "good")):
        (tmp_path / name).write_text(
            "\\documentclass{article}\n%s\\begin{document}\nThe result is %s.\n\\end{document}\n" % (packages, word)
        )
    main(["diff", str(tmp_path / "old.tex"), str(tmp_path / "new.tex"), "--no-compile"])
    for name in ("changes_blue.tex", "changes_excerpts.tex"):
        out = (tmp_path / name).read_text()
        assert "color{blue} #1" in out
        assert "color{red}" not in out


def test_template_into_missing_folder(tmp_path, capsys):
    target = tmp_path / "nope" / "brief.tex"
    assert main(["template", "action-brief", "-o", str(target)]) == 1
    assert "cannot write" in capsys.readouterr().err
