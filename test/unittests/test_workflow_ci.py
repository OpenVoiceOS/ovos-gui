import re
from pathlib import Path

import pytest

ROOT = Path(__file__).parents[2]


@pytest.mark.xfail(strict=True, reason="ovos-gui#149")
def test_dev_push_ci_workflows_are_complete():
    for name in ("build_tests.yml", "unit_tests.yml"):
        text = (ROOT / ".github" / "workflows" / name).read_text()
        push = re.search(r"(?ms)^  push:\s*\n(.*?)(?=^  [a-zA-Z_]+:|\Z)", text)
        assert push, name
        assert re.search(r"\bdev\b", push.group(1)), name

    coverage = (ROOT / ".github" / "workflows" / "coverage.yml").read_text()
    assert "uv venv" in coverage
    assert coverage.index("uv venv") < coverage.index("uv pip install")
