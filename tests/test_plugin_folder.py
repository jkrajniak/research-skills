import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLUGIN = ROOT / "plugin"
IMAGES = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico"}
TEXT = {".md", ".txt", ".json", ".yaml", ".yml"}
SKILLS = sorted(PLUGIN.glob("skills/*/SKILL.md"))


def plugin_files():
    results = PLUGIN / "evals" / "results"
    return [p for p in PLUGIN.rglob("*") if p.is_file() and results not in p.parents]


def test_only_accepted_types():
    assert plugin_files()
    bad = [p for p in plugin_files() if p.suffix not in IMAGES | TEXT and p.name != "LICENSE"]
    assert not bad


def test_text_size_under_500k():
    assert sum(p.stat().st_size for p in plugin_files() if p.suffix not in IMAGES) <= 500 * 1024


def test_allowed_tools_read_only():
    listed = json.loads((PLUGIN / ".claude-plugin" / "plugin.json").read_text())["skills"]
    assert sorted(Path(s).name for s in listed) == sorted(p.parent.name for p in SKILLS)
    for skill in SKILLS:
        m = re.search(r"(?m)^allowed-tools: \[(.*)\]$", skill.read_text())
        if m:
            tools = {t.strip() for t in m[1].split(",")}
            assert tools <= {"Read", "Grep", "Glob", "LS"}, skill


def test_license_identical():
    assert (PLUGIN / "LICENSE").read_bytes() == (ROOT / "LICENSE").read_bytes()


def test_template_links_resolve():
    links = [(s, t) for s in SKILLS for t in re.findall(r"`((?:\.\./)+templates/[\w.-]+)`", s.read_text())]
    assert links
    broken = [(s.parent.name, t) for s, t in links if not (s.parent / t).is_file()]
    assert not broken


def test_marketplace_source():
    market = json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text())
    assert [p["source"] for p in market["plugins"]] == ["./plugin"]
    manifest = json.loads((PLUGIN / ".claude-plugin" / "plugin.json").read_text())
    assert manifest["version"] == market["metadata"]["version"] == "1.3.0"
    assert all((PLUGIN / s / "SKILL.md").is_file() for s in manifest["skills"])


def plugin_markdown():
    return [p for p in plugin_files() if p.suffix == ".md"]


def test_no_script_references():
    gone = re.compile(
        r"check_evidence_integrity\.sh\s+\.\.|\.\./scripts/|check_paper_consistency|build_numbers_tex"
        r"|make_change_excerpts|templates/(?:action_brief\.tex|revision_patch\.py)`? (?:from|to)\b"
        r"|\.\./templates/(?:action_brief|revision_patch)"
    )
    hits = [(p.relative_to(PLUGIN).as_posix(), m[0]) for p in plugin_markdown() for m in gone.finditer(p.read_text())]
    assert not hits


def test_pinned_version_matches():
    version = re.search(r'(?m)^version = "(.+)"$', (ROOT / "pyproject.toml").read_text())[1]
    docs = plugin_markdown() + [ROOT / "README.md"]
    pins = [v for p in docs for v in re.findall(r"research-skills-tools==([\w.]+)", p.read_text())]
    assert len(pins) >= 8 and set(pins) == {version}


def test_every_uvx_call_is_pinned():
    docs = plugin_markdown() + [ROOT / "README.md"]
    assert not [p for p in docs if re.search(r"uvx research-skills-tools(?!==)", p.read_text())]


def test_plugin_name_matches_marketplace():
    manifest = json.loads((PLUGIN / ".claude-plugin" / "plugin.json").read_text())
    market = json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text())
    assert manifest["name"] == market["plugins"][0]["name"] == "research-workflow"
