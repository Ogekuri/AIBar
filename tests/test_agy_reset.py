"""@file
@brief Exercise AGY quota parsing and countdowns across the cache and both views.
@satisfies TST-064
"""

import json
import subprocess  # nosec B404
from datetime import UTC, datetime, timedelta
from pathlib import Path
from unittest.mock import patch

from aibar.providers.agy import AntigravityProvider
from aibar.providers.base import ProviderName, WindowPeriod

from aibar import cli

_NOW = datetime(2026, 12, 14, 12, tzinfo=UTC)
_USAGE = (
    "Gemini Models\tWeekly Limit Remaining\t78%\t2026-12-15T12:00:00Z\n"
    "Gemini Models\tFive Hour Limit Remaining\t\x1b[32m90.5%\x1b[0m\t2026-12-14T13:02:00Z\n"
    "Claude and GPT models\tFive Hour Limit Remaining\t100%\t\n"
    "Claude and GPT models\tWeekly Limit Remaining\t80%\t\n"
    "Gemini 4 Argon\tGemini 4 Argon Weekly Limit\t30%\t2026-12-13T23:59:59Z\n"
)
_SHARED_USAGE = (
    "Gemini Models\tWeekly Limit Remaining\t78%\t2026-12-15T12:00:00Z\n"
    "Gemini Models\tFive Hour Limit Remaining\t90.5%\t2026-12-14T13:02:00Z\n"
    "Claude and GPT models\tFive Hour Limit Remaining\t100%\t2026-12-14T13:02:00Z\n"
    "Claude and GPT models\tWeekly Limit Remaining\t80%\t2026-12-15T12:00:00Z\n"
    "Gemini 4 Argon\tGemini 4 Argon Weekly Limit\t30%\t2026-12-13T23:59:59Z\n"
)


def test_agy_reset_cache_and_cli() -> None:
    """@brief Verify quota association, JSON persistence and live countdowns.
    @details Advance the display clock without fetching another usage document.
    @return {None} No return value.
    @satisfies REQ-158, REQ-164, REQ-168, REQ-278, TST-064
    """
    provider = AntigravityProvider()
    quotas = provider._extract_quotas(provider._strip_ansi(_USAGE))
    result = provider._parse_response(quotas, WindowPeriod.DAY_30)
    payload = cli._serialize_results_payload({"agy": result})
    cached = cli._load_cached_results(
        {"payload": json.loads(json.dumps(payload)), "status": {}},
        ProviderName.AGY,
        WindowPeriod.DAY_30,
        {ProviderName.AGY: provider},
    )["agy"]
    assert cached.raw == result.raw  # nosec B101
    assert [q["percentage"] for q in quotas] == [9.5, 0, 22, 20, 70]  # nosec B101
    assert quotas[0]["reset_at_epoch_ms"] == int(  # nosec B101
        datetime(2026, 12, 14, 13, 2, tzinfo=UTC).timestamp() * 1000
    )
    assert "reset_at_epoch_ms" not in quotas[1]  # nosec B101
    assert "reset_at_epoch_ms" not in quotas[3]  # nosec B101

    with patch.object(cli, "datetime", wraps=datetime) as clock:
        clock.now.return_value = _NOW
        _, lines = cli._build_result_panel(ProviderName.AGY, cached)
        assert lines[2].startswith("Gemini Models Usage:   5h")  # nosec B101
        assert lines[3] == "Resets in: 1h 2m"  # nosec B101
        assert lines[4].startswith("Claude and GPT models: 5h")  # nosec B101
        assert lines[5].startswith("Gemini Models Usage:   7d")  # nosec B101
        assert lines[6] == "Resets in: 1d 0h 0m"  # nosec B101
        assert lines[7].startswith("Claude and GPT models: 7d")  # nosec B101
        assert lines[8].startswith("A 7d ")  # nosec B101
        clock.now.return_value = _NOW + timedelta(hours=2)
        updated = cli._build_agy_quota_lines(cached)
        assert [row for row in updated if row.startswith("Resets in:")] == [  # nosec B101
            "Resets in: 22h 0m"
        ]


def test_agy_matching_resets_render_under_each_quota_row() -> None:
    """@brief Keep equal reset countdowns under their source quota rows.
    @details Paired quotas with identical future timestamps render each usage
    row followed by its own countdown in both windows.
    @return {None} No return value.
    @satisfies REQ-168, REQ-278, TST-064
    """
    provider = AntigravityProvider()
    quotas = provider._extract_quotas(provider._strip_ansi(_SHARED_USAGE))
    result = provider._parse_response(quotas, WindowPeriod.DAY_30)

    with patch.object(cli, "datetime", wraps=datetime) as clock:
        clock.now.return_value = _NOW
        lines = cli._build_agy_quota_lines(result)

    assert lines[0].startswith("Gemini Models Usage:   5h")  # nosec B101
    assert lines[1] == "Resets in: 1h 2m"  # nosec B101
    assert lines[2].startswith("Claude and GPT models: 5h")  # nosec B101
    assert lines[3] == "Resets in: 1h 2m"  # nosec B101
    assert lines[4].startswith("Gemini Models Usage:   7d")  # nosec B101
    assert lines[5] == "Resets in: 1d 0h 0m"  # nosec B101
    assert lines[6].startswith("Claude and GPT models: 7d")  # nosec B101
    assert lines[7] == "Resets in: 1d 0h 0m"  # nosec B101
    assert lines[8].startswith("A 7d ")  # nosec B101


def test_agy_distinct_resets_render_under_each_quota_row() -> None:
    """@brief Keep distinct model reset countdowns under their own rows.
    @details Distinct valid timestamps produce a separate countdown after
    each model quota in both window pairs.
    @return {None} No return value.
    @satisfies REQ-168, REQ-278, TST-064
    """
    provider = AntigravityProvider()
    quotas = provider._extract_quotas(provider._strip_ansi(_USAGE))
    for quota in quotas:
        if quota["quota_key"] == "claude_gpt_five_hour":
            quota["reset_at_epoch_ms"] = int(
                datetime(2026, 12, 14, 14, tzinfo=UTC).timestamp() * 1000
            )
        elif quota["quota_key"] == "claude_gpt_weekly":
            quota["reset_at_epoch_ms"] = int(
                datetime(2026, 12, 16, 12, tzinfo=UTC).timestamp() * 1000
            )
    result = provider._parse_response(quotas, WindowPeriod.DAY_30)

    with patch.object(cli, "datetime", wraps=datetime) as clock:
        clock.now.return_value = _NOW
        lines = cli._build_agy_quota_lines(result)

    assert lines[0].startswith("Gemini Models Usage:   5h")  # nosec B101
    assert lines[1] == "Resets in: 1h 2m"  # nosec B101
    assert lines[2].startswith("Claude and GPT models: 5h")  # nosec B101
    assert lines[3] == "Resets in: 2h 0m"  # nosec B101
    assert lines[4].startswith("Gemini Models Usage:   7d")  # nosec B101
    assert lines[5] == "Resets in: 1d 0h 0m"  # nosec B101
    assert lines[6].startswith("Claude and GPT models: 7d")  # nosec B101
    assert lines[7] == "Resets in: 2d 0h 0m"  # nosec B101


def test_agy_three_columns_and_missing_rows() -> None:
    """@brief Keep a legacy quota without a reset and recognize login failures.
    @return {None} No return value.
    @satisfies REQ-158, REQ-162, REQ-166, TST-064
    """
    provider = AntigravityProvider()
    quotas = provider._extract_quotas("Gemini Models\tWeekly Limit Remaining\t45%")
    assert len(quotas) == 1  # nosec B101
    assert "reset_at_epoch_ms" not in quotas[0]  # nosec B101
    assert provider._is_auth_error("Authentication failed")  # nosec B101


def test_agy_gnome_reset_labels() -> None:
    """@brief Execute GNOME card updates with the provider's JSON records.
    @return {None} No return value.
    @satisfies REQ-168, REQ-278, TST-064
    """
    provider = AntigravityProvider()
    quotas = provider._extract_quotas(provider._strip_ansi(_USAGE))
    fixture = Path(__file__).parent / "fixtures" / "agy-reset.cjs"
    subprocess.run(  # nosec B603 B607
        ["node", str(fixture)],
        input=json.dumps(quotas),
        text=True,
        timeout=30,
        check=True,
    )
