import json
import re
from pathlib import Path

PLUGIN = Path(__file__).parent.parent / "plugin"


def test_manifest():
    manifest = json.loads((PLUGIN / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
    assert re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", manifest["name"])
    assert re.fullmatch(r"\d+\.\d+\.\d+", manifest["version"])


def test_every_skill_has_frontmatter_with_triggers():
    skills = sorted((PLUGIN / "skills").glob("*/SKILL.md"))
    assert len(skills) == 2
    for skill in skills:
        text = skill.read_text(encoding="utf-8")
        front = re.match(r"---\n(.*?)\n---\n", text, re.S)
        assert front, skill
        assert f"name: {skill.parent.name}" in front.group(1)
        assert "Use when" in front.group(1)
        assert len(text.split()) < 3000


def test_skills_tell_claude_to_run_the_engine():
    for skill in (PLUGIN / "skills").glob("*/SKILL.md"):
        assert "teif_checker.cli" in skill.read_text(encoding="utf-8")


def test_codes_named_in_the_plugin_exist():
    from teif_checker.engine import catalogue
    known = set(catalogue())
    for doc in PLUGIN.rglob("*.md"):
        for code in re.findall(r"\b[EWI]_[A-Z]+_\d{3}\b", doc.read_text(encoding="utf-8")):
            assert code in known, f"{doc.name}: {code}"
