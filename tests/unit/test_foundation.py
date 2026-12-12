from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]


def test_skills_are_discoverable():
    expected = {
        "project-architecture",
        "langgraph-development",
        "analytics-engine",
        "data-ingestion",
        "visualization",
        "testing",
        "security",
    }
    for name in expected:
        path = ROOT / ".agents" / "skills" / name / "SKILL.md"
        _, header, body = path.read_text().split("---", 2)
        metadata = yaml.safe_load(header)
        assert metadata["name"] == name
        assert metadata["description"].strip() and body.strip()


def test_local_defaults_have_no_provider_credentials():
    lines = (ROOT / ".env.example").read_text().splitlines()
    settings = dict(line.split("=", 1) for line in lines if "=" in line)
    assert settings["OPSDIQ_AI_ENABLED"] == settings["LANGSMITH_TRACING"] == "false"
    assert not settings["OPSDIQ_LLM_API_KEY"]
    assert settings["OPSDIQ_HOST"] == "127.0.0.1"
