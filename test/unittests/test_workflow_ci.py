import re
from pathlib import Path

ROOT = Path(__file__).parents[2]


def test_dev_push_ci_workflows_are_complete():
    for name in ("build_tests.yml", "unit_tests.yml"):
        text = (ROOT / ".github" / "workflows" / name).read_text()
        push = re.search(r"(?ms)^  push:\s*\n(.*?)(?=^  [a-zA-Z_]+:|\Z)", text)
        assert push, name
        assert re.search(r"\bdev\b", push.group(1)), name

    coverage = (ROOT / ".github" / "workflows" / "coverage.yml").read_text()
    assert "uv venv" in coverage
    assert coverage.index("uv venv") < coverage.index("uv pip install")


def test_coverage_uses_the_installed_environment():
    text = (ROOT / ".github" / "workflows" / "coverage.yml").read_text()
    run = re.search(r"(?m)^\s*uv run ([^\n]*pytest[^\n]*)$", text)
    assert run
    assert "--no-sync" in run.group(1)
