"""
@file test_show_json_extension_section.py
@brief Tests for the `extension` and `enabled_providers` sections emitted by `show --json`.
@details Verifies that `aibar show --json` includes top-level `idle_time`,
`freshness`, `extension`, and `enabled_providers` objects, with
`extension.gnome_refresh_interval_seconds`, `extension.idle_delay_seconds`,
and provider-keyed `extension.window_labels` sourced from runtime config and
fixed-window provider mapping.
@satisfies REQ-003
@satisfies REQ-126
@satisfies CTN-008
@satisfies TST-056
"""

import json
from datetime import UTC, datetime
from pathlib import Path

from aibar.cli import main
from aibar.config import RuntimeConfig
from click.testing import CliRunner

from aibar import config as config_module


def _patch_config_paths(monkeypatch, tmp_path: Path) -> Path:
    """
    @brief Redirect AIBar config/cache file paths to a temporary directory.
    @param monkeypatch {_pytest.monkeypatch.MonkeyPatch} Pytest monkeypatch fixture.
    @param tmp_path {Path} Temporary path fixture.
    @return {Path} Effective `~/.config/aibar` replacement directory.
    """
    config_dir = tmp_path / ".config" / "aibar"
    cache_dir = tmp_path / ".cache" / "aibar"
    monkeypatch.setattr(config_module, "APP_CONFIG_DIR", config_dir)
    monkeypatch.setattr(config_module, "APP_CACHE_DIR", cache_dir)
    monkeypatch.setattr(config_module, "ENV_FILE_PATH", config_dir / "env")
    monkeypatch.setattr(config_module, "RUNTIME_CONFIG_PATH", config_dir / "config.json")
    monkeypatch.setattr(config_module, "CACHE_FILE_PATH", cache_dir / "cache.json")
    monkeypatch.setattr(config_module, "IDLE_TIME_PATH", cache_dir / "idle-time.json")
    return config_dir


def test_show_json_emits_extension_section_with_default_gnome_refresh_interval(
    monkeypatch,
    tmp_path: Path,
) -> None:
    """
    @brief Verify `show --json` emits default extension refresh, idle-delay, window-label, and enabled-provider values.
    @details Persists an empty cache, ensures no idle-time gate is active, then asserts
    the JSON output contains an `extension` section with the default refresh interval.
    @param monkeypatch {_pytest.monkeypatch.MonkeyPatch} Pytest monkeypatch fixture.
    @param tmp_path {Path} Temporary path fixture.
    @return {None} Function return value.
    @satisfies REQ-003
    @satisfies REQ-126
    @satisfies CTN-008
    """
    _patch_config_paths(monkeypatch, tmp_path)
    empty_cache = {"payload": {}, "status": {}}
    config_module.save_cli_cache(empty_cache)
    config_module.save_runtime_config(RuntimeConfig())

    monkeypatch.setattr("aibar.cli.get_providers", dict)
    monkeypatch.setattr(
        "aibar.cli.retrieve_results_via_cache_pipeline",
        lambda **kwargs: type(
            "R",
            (),
            {
                "idle_active": False,
                "cache_available": True,
                "payload": empty_cache,
                "results": {},
                "idle_time_by_provider": {},
            },
        )(),
    )

    runner = CliRunner()
    result = runner.invoke(main, ["show", "--json"])

    assert result.exit_code == 0, result.output  # nosec B101
    doc = json.loads(result.output)
    assert "extension" in doc  # nosec B101
    assert "idle_time" in doc  # nosec B101
    assert "freshness" in doc  # nosec B101
    assert "enabled_providers" in doc  # nosec B101
    assert doc["idle_time"] == {}  # nosec B101
    assert doc["freshness"] == {}  # nosec B101
    assert "gnome_refresh_interval_seconds" in doc["extension"]  # nosec B101
    assert "idle_delay_seconds" in doc["extension"]  # nosec B101
    assert doc["extension"]["gnome_refresh_interval_seconds"] == 60  # nosec B101
    assert doc["extension"]["idle_delay_seconds"] == 300  # nosec B101
    assert doc["extension"]["window_labels"] == {  # nosec B101
        "agy": "30d",
        "copilot": "30d",
        "openrouter": "30d",
        "openai": "30d",
        "geminiai": "30d",
        "zai": "30d",
        "deepseek": "30d",
    }
    assert doc["enabled_providers"] == {  # nosec B101
        "agy": True,
        "openai": True,
        "openrouter": True,
        "copilot": True,
        "codex": True,
        "geminiai": True,
        "zai": True,
        "deepseek": True,
    }


def test_show_json_emits_extension_section_with_configured_gnome_refresh_interval(
    monkeypatch,
    tmp_path: Path,
) -> None:
    """
    @brief Verify `show --json` emits configured refresh, idle-delay, enabled-provider, and window-label values.
    @details Persists runtime config with custom refresh, idle-delay, and provider-enable values, then asserts
    the JSON output reflects that configured value in the `extension` section.
    @param monkeypatch {_pytest.monkeypatch.MonkeyPatch} Pytest monkeypatch fixture.
    @param tmp_path {Path} Temporary path fixture.
    @return {None} Function return value.
    @satisfies REQ-003
    @satisfies REQ-126
    @satisfies CTN-008
    """
    _patch_config_paths(monkeypatch, tmp_path)
    empty_cache = {"payload": {}, "status": {}}
    config_module.save_cli_cache(empty_cache)
    config_module.save_runtime_config(
        RuntimeConfig(
            gnome_refresh_interval_seconds=120,
            idle_delay_seconds=420,
            enabled_providers={
                "agy": True,
                "openrouter": False,
                "copilot": True,
                "codex": True,
                "openai": False,
                "geminiai": True,
            },
        )
    )

    monkeypatch.setattr("aibar.cli.get_providers", dict)
    monkeypatch.setattr(
        "aibar.cli.retrieve_results_via_cache_pipeline",
        lambda **kwargs: type(
            "R",
            (),
            {
                "idle_active": False,
                "cache_available": True,
                "payload": empty_cache,
                "results": {},
                "idle_time_by_provider": {},
            },
        )(),
    )

    runner = CliRunner()
    result = runner.invoke(main, ["show", "--json"])

    assert result.exit_code == 0, result.output  # nosec B101
    doc = json.loads(result.output)
    assert "extension" in doc  # nosec B101
    assert "idle_time" in doc  # nosec B101
    assert "freshness" in doc  # nosec B101
    assert "enabled_providers" in doc  # nosec B101
    assert doc["idle_time"] == {}  # nosec B101
    assert doc["freshness"] == {}  # nosec B101
    assert doc["extension"]["gnome_refresh_interval_seconds"] == 120  # nosec B101
    assert doc["extension"]["idle_delay_seconds"] == 420  # nosec B101
    assert doc["extension"]["window_labels"] == {  # nosec B101
        "agy": "30d",
        "copilot": "30d",
        "geminiai": "30d",
        "zai": "30d",
        "deepseek": "30d",
    }
    assert doc["enabled_providers"] == {  # nosec B101
        "agy": True,
        "openrouter": False,
        "copilot": True,
        "codex": True,
        "openai": False,
        "geminiai": True,
        "zai": True,
        "deepseek": True,
    }


def test_show_json_extension_section_does_not_appear_in_cache_payload(
    monkeypatch,
    tmp_path: Path,
) -> None:
    """
    @brief Verify `extension` section is injected at emit time, not stored in cache.
    @details Persists a cache document without an `extension` key, invokes `show --json`,
    and asserts the output's `extension` section appears only in the response, not in
    the cached file on disk.
    @param monkeypatch {_pytest.monkeypatch.MonkeyPatch} Pytest monkeypatch fixture.
    @param tmp_path {Path} Temporary path fixture.
    @return {None} Function return value.
    @satisfies REQ-003
    """
    config_dir = _patch_config_paths(monkeypatch, tmp_path)
    cache_dir = config_dir.parent.parent / ".cache" / "aibar"
    empty_cache = {"payload": {}, "status": {}}
    config_module.save_cli_cache(empty_cache)
    config_module.save_runtime_config(RuntimeConfig())

    monkeypatch.setattr("aibar.cli.get_providers", dict)
    monkeypatch.setattr(
        "aibar.cli.retrieve_results_via_cache_pipeline",
        lambda **kwargs: type(
            "R",
            (),
            {
                "idle_active": False,
                "cache_available": True,
                "payload": empty_cache,
                "results": {},
                "idle_time_by_provider": {},
            },
        )(),
    )

    runner = CliRunner()
    result = runner.invoke(main, ["show", "--json"])
    assert result.exit_code == 0, result.output  # nosec B101
    doc = json.loads(result.output)
    assert "extension" in doc  # nosec B101
    assert "idle_time" in doc  # nosec B101
    assert "freshness" in doc  # nosec B101
    assert doc["extension"]["idle_delay_seconds"] == 300  # nosec B101
    assert doc["extension"]["window_labels"] == {  # nosec B101
        "agy": "30d",
        "copilot": "30d",
        "openrouter": "30d",
        "openai": "30d",
        "geminiai": "30d",
        "zai": "30d",
        "deepseek": "30d",
    }

    cache_file = cache_dir / "cache.json"
    if cache_file.exists():
        cached = json.loads(cache_file.read_text(encoding="utf-8"))
        assert "extension" not in cached  # nosec B101
        assert "freshness" not in cached  # nosec B101


def test_show_json_emits_provider_freshness_from_idle_time_timestamps(
    monkeypatch,
    tmp_path: Path,
) -> None:
    """
    @brief Verify `show --json` emits provider `freshness` from idle-time timestamps.
    @details Injects one provider idle-time state and asserts the `freshness` section
    exports matching epoch values and local-time `%Y-%m-%d %H:%M` strings.
    @param monkeypatch {_pytest.monkeypatch.MonkeyPatch} Pytest monkeypatch fixture.
    @param tmp_path {Path} Temporary path fixture.
    @return {None} Function return value.
    @satisfies REQ-003
    @satisfies REQ-084
    @satisfies TST-038
    """
    _patch_config_paths(monkeypatch, tmp_path)
    empty_cache = {"payload": {}, "status": {}}
    config_module.save_cli_cache(empty_cache)
    config_module.save_runtime_config(RuntimeConfig())
    last_success = datetime(2026, 3, 18, 8, 58, tzinfo=UTC)
    idle_until = datetime(2026, 3, 18, 8, 59, tzinfo=UTC)
    idle_state = config_module.build_idle_time_state(
        last_success_at=last_success,
        idle_until=idle_until,
    )

    monkeypatch.setattr("aibar.cli.get_providers", dict)
    monkeypatch.setattr(
        "aibar.cli.retrieve_results_via_cache_pipeline",
        lambda **kwargs: type(
            "R",
            (),
            {
                "idle_active": False,
                "cache_available": True,
                "payload": empty_cache,
                "results": {},
                "idle_time_by_provider": {"openai": idle_state},
            },
        )(),
    )

    runner = CliRunner()
    result = runner.invoke(main, ["show", "--json"])

    assert result.exit_code == 0, result.output  # nosec B101
    doc = json.loads(result.output)
    assert doc["freshness"]["openai"]["last_success_timestamp"] == idle_state.last_success_timestamp  # nosec B101
    assert doc["freshness"]["openai"]["idle_until_timestamp"] == idle_state.idle_until_timestamp  # nosec B101
    assert doc["freshness"]["openai"]["last_success_local"] == last_success.astimezone().strftime("%Y-%m-%d %H:%M")  # nosec B101
    assert doc["freshness"]["openai"]["idle_until_local"] == idle_until.astimezone().strftime("%Y-%m-%d %H:%M")  # nosec B101
