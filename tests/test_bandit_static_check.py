"""
@file
@brief Bandit static-security gate regression tests for the preflight pipeline.
@details Mirrors the static source-code check executed by the pre-release
pipeline preflight (`scripts/pre-release-check.sh` via
`validate_static_code_check`): bandit MUST scan `src/` and `tests/` and exit
with status 0 under the repository `[tool.bandit]` configuration declared in
`pyproject.toml`. The test invokes bandit exactly like the pipeline checker
(no explicit `--skip`/`--config` arguments, repository root as working
directory) so the pyproject configuration stays the single remediation point
and any regression reintroducing a finding fails this gate. Tests are
deterministic and read-only; bandit never mutates the repository.
@satisfies PRJ-058
@satisfies PRJ-059
"""

import shutil
import subprocess  # nosec B404
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[1]
BANDIT_TARGETS = ("src", "tests")
BANDIT_MSG_TEMPLATE = (
    "{abspath}:{line}:{col}: {severity} [{test_id}] "
    "(confidence={confidence}) {msg}"
)


def test_bandit_reports_no_findings_over_src_and_tests() -> None:
    """
    @brief Verify bandit exits 0 over src/ and tests/ under the repository config.
    @details Arrange: resolve the bandit executable, skipping when the local
    environment does not provide it (the pipeline provisions its own checker
    in that case). Act: run `bandit -q -r -f custom` over `src` and `tests`
    from the repository root so the `[tool.bandit]` table in `pyproject.toml`
    is auto-discovered, mirroring the preflight static source-code check.
    Assert: return code 0 (no findings reported).
    @return {None} Function return value.
    @satisfies PRJ-058
    @satisfies PRJ-059
    """
    bandit = shutil.which("bandit")
    if bandit is None:
        pytest.skip("bandit executable not installed")
    result = subprocess.run(  # nosec B603
        [
            bandit,
            "-q",
            "-r",
            "-f",
            "custom",
            "--msg-template",
            BANDIT_MSG_TEMPLATE,
            *BANDIT_TARGETS,
        ],
        cwd=PROJECT_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stdout + result.stderr  # nosec B101
