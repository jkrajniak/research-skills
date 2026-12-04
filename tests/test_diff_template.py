from importlib.resources import files

import pytest

from research_skills_tools.cli import main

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
