import hashlib

import pytest

from research_skills_tools.cli import main

BAD = "0" * 64


def row(path, sha, role="Final"):
    return f"| {role} | `{path}` | `{sha}` | ✓ 2026-01-01 | C3, C7 |\n"


class Workspace:
    def __init__(self, root):
        archive = root / "p-artifacts" / "a.tar.gz"
        archive.parent.mkdir()
        archive.write_bytes(b"data")
        self.sha = hashlib.sha256(b"data").hexdigest()
        self.research = root / "p-research"
        (self.research / "experiments").mkdir(parents=True)

    def evidence(self, text):
        (self.research / "experiments" / "EVIDENCE_BASE.md").write_bytes(text.encode())


@pytest.fixture
def ws(tmp_path, monkeypatch):
    w = Workspace(tmp_path)
    monkeypatch.chdir(w.research)
    return w


def test_wrong_hash_fails(ws, capsys):
    ws.evidence(row("p-artifacts/a.tar.gz", BAD))
    assert main(["verify"]) == 1
    assert "MISMATCH" in capsys.readouterr().out


@pytest.mark.parametrize("path", ["p-artifacts/a.tar.gz", "../p-artifacts/a.tar.gz"])
def test_right_hash_passes(ws, path, capsys):
    ws.evidence(row(path, ws.sha))
    assert main(["verify"]) == 0
    assert "1 OK, 0 superseded and absent, 0 failed" in capsys.readouterr().out


def test_uppercase_hash_passes(ws):
    ws.evidence(row("p-artifacts/a.tar.gz", ws.sha.upper()))
    assert main(["verify"]) == 0


@pytest.mark.parametrize("sha", ["abc123", "<sha256>", ""])
def test_unparseable_hash_fails(ws, sha):
    ws.evidence(row("p-artifacts/a.tar.gz", sha))
    assert main(["verify"]) == 1


def test_unrecognised_path_with_hash_fails(ws):
    ws.evidence(row("artifacts/a.tar.gz", BAD))
    assert main(["verify"]) == 1


def test_missing_file_fails(ws):
    ws.evidence(row("p-artifacts/gone.tar.gz", BAD))
    assert main(["verify"]) == 1


@pytest.mark.parametrize(
    "text",
    [
        row("p-artifacts/gone.tar.gz", BAD, "Old (superseded)"),
        "## Superseded\n" + row("p-artifacts/gone.tar.gz", BAD),
    ],
)
def test_superseded_missing_file_passes(ws, text):
    ws.evidence(text)
    assert main(["verify"]) == 0


def test_superseded_wrong_hash_still_fails(ws):
    ws.evidence("## Superseded\n" + row("p-artifacts/a.tar.gz", BAD))
    assert main(["verify"]) == 1


def test_section_after_superseded_is_not_superseded(ws):
    ws.evidence("## Superseded\n\n## Pinned\n" + row("p-artifacts/gone.tar.gz", BAD))
    assert main(["verify"]) == 1


def test_crlf_and_padding_still_checked(ws):
    ws.evidence("|  Final  |   `p-artifacts/a.tar.gz`   |  `%s`  | ok |\r\n" % BAD)
    assert main(["verify"]) == 1


def test_traversal_rejected(ws, capsys):
    ws.evidence(row("p-artifacts/../../x", BAD))
    assert main(["verify"]) == 1
    assert "UNPARSEABLE" in capsys.readouterr().out


def test_header_and_template_rows_pass(ws):
    ws.evidence("| Role | Path | SHA256 | Verified |\n|---|---|---|---|\n")
    assert main(["verify"]) == 0


def test_missing_evidence_file(ws, capsys):
    assert main(["verify"]) == 1
    assert "EVIDENCE_BASE.md" in capsys.readouterr().err


def test_unknown_command(capsys):
    assert main(["nonsense"]) == 2
    assert "usage" in capsys.readouterr().err


@pytest.mark.parametrize(
    "text",
    [
        f"Final | `../p-artifacts/a.tar.gz` | `{BAD}` | ok\n",
        "> " + row("p-artifacts/a.tar.gz", BAD),
        "- " + row("p-artifacts/a.tar.gz", BAD),
        "\ufeff" + row("p-artifacts/a.tar.gz", BAD),
    ],
    ids=["no-leading-pipe", "blockquote", "list-item", "bom"],
)
def test_row_variants_are_still_checked(ws, text, capsys):
    ws.evidence(text)
    assert main(["verify"]) == 1
    assert "MISMATCH" in capsys.readouterr().out


@pytest.mark.parametrize(
    "text",
    [
        "## Superseded\n\nCurrent\n=======\n" + row("p-artifacts/gone.tar.gz", BAD),
        "## Superseded\n\nCurrent\n-------\n" + row("p-artifacts/gone.tar.gz", BAD),
        "# Superseded and current evidence\n" + row("p-artifacts/gone.tar.gz", BAD),
        "| Final | `p-artifacts/gone.tar.gz` | `" + BAD + "` | replaces v1 (superseded) |\n",
    ],
    ids=["setext-h1", "setext-h2", "document-title", "note-cell"],
)
def test_live_row_is_not_treated_as_superseded(ws, text, capsys):
    ws.evidence(text)
    assert main(["verify"]) == 1
    assert "MISSING" in capsys.readouterr().out


def test_summary_does_not_count_absent_rows_as_passed(ws, capsys):
    ws.evidence(row("p-artifacts/a.tar.gz", ws.sha) + "## Superseded\n" + row("p-artifacts/gone.tar.gz", BAD))
    assert main(["verify"]) == 0
    out = capsys.readouterr().out
    assert "1 OK, 1 superseded and absent, 0 failed" in out
    assert "passed" not in out


def test_non_utf8_evidence_file_fails_cleanly(tmp_path, capsys):
    evidence = tmp_path / "EVIDENCE_BASE.md"
    evidence.write_bytes(b"| r\xe9le | x |\n")
    assert main(["verify", str(tmp_path), "--evidence", str(evidence)]) == 1
    assert "cannot read" in capsys.readouterr().err


def test_unreadable_evidence_file_fails_cleanly(tmp_path, capsys, monkeypatch):
    from pathlib import Path

    def deny(*args, **kwargs):
        raise PermissionError(13, "Permission denied")

    evidence = tmp_path / "EVIDENCE_BASE.md"
    evidence.write_text("x")
    monkeypatch.setattr(Path, "read_text", deny)
    assert main(["verify", str(tmp_path), "--evidence", str(evidence)]) == 1
    assert "cannot read" in capsys.readouterr().err
