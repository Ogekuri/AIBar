"""
@file
@brief Currency symbol resolution and display tests.
@details Verifies UsageMetrics.currency_symbol default, resolve_currency_symbol
ISO-code and symbol-passthrough logic, and that CLI / GNOME cost rendering
uses metrics.currency_symbol instead of a hardcoded `$`.
@satisfies REQ-049
@satisfies REQ-050
@satisfies REQ-051
@satisfies TST-023
"""

from aibar.config import (
    DEFAULT_CURRENCY_SYMBOL,
    VALID_CURRENCY_SYMBOLS,
    resolve_currency_symbol,
)
from aibar.providers.base import UsageMetrics


class TestUsageMetricsDefaults:
    """
    @brief UsageMetrics currency_symbol default value tests.
    @satisfies CTN-002
    @satisfies REQ-050
    """

    def test_default_currency_symbol_is_dollar(self) -> None:
        """
        @brief Verify `UsageMetrics.currency_symbol` defaults to `"$"`.
        @return {None} Function return value.
        @satisfies CTN-002
        """
        m = UsageMetrics()
        assert m.currency_symbol == "$"  # nosec B101

    def test_currency_symbol_can_be_set_on_construction(self) -> None:
        """
        @brief Verify `UsageMetrics.currency_symbol` accepts any valid symbol at construction.
        @return {None} Function return value.
        @satisfies CTN-002
        """
        for symbol in VALID_CURRENCY_SYMBOLS:
            m = UsageMetrics(currency_symbol=symbol)
            assert m.currency_symbol == symbol  # nosec B101


class TestDefaultCurrencySymbolConstant:
    """
    @brief DEFAULT_CURRENCY_SYMBOL constant tests.
    @satisfies REQ-049
    """

    def test_default_currency_symbol_is_dollar(self) -> None:
        """
        @brief Verify `DEFAULT_CURRENCY_SYMBOL` constant equals `"$"`.
        @return {None} Function return value.
        @satisfies REQ-049
        """
        assert DEFAULT_CURRENCY_SYMBOL == "$"  # nosec B101

    def test_valid_currency_symbols_contains_expected_set(self) -> None:
        """
        @brief Verify `VALID_CURRENCY_SYMBOLS` contains `$`, `£`, `€`.
        @return {None} Function return value.
        @satisfies REQ-049
        """
        assert "$" in VALID_CURRENCY_SYMBOLS  # nosec B101
        assert "£" in VALID_CURRENCY_SYMBOLS  # nosec B101
        assert "€" in VALID_CURRENCY_SYMBOLS  # nosec B101


class TestResolveCurrencySymbol:
    """
    @brief resolve_currency_symbol unit tests.
    @satisfies REQ-050
    """

    def test_iso_usd_maps_to_dollar(self) -> None:
        """
        @brief Verify ISO code `"USD"` in API raw resolves to `"$"`.
        @return {None} Function return value.
        @satisfies REQ-050
        """
        result = resolve_currency_symbol({"currency": "USD"}, "codex")
        assert result == "$"  # nosec B101

    def test_iso_gbp_maps_to_pound(self) -> None:
        """
        @brief Verify ISO code `"GBP"` in API raw resolves to `"£"`.
        @return {None} Function return value.
        @satisfies REQ-050
        """
        result = resolve_currency_symbol({"currency": "GBP"}, "codex")
        assert result == "£"  # nosec B101

    def test_iso_eur_maps_to_euro(self) -> None:
        """
        @brief Verify ISO code `"EUR"` in API raw resolves to `"€"`.
        @return {None} Function return value.
        @satisfies REQ-050
        """
        result = resolve_currency_symbol({"currency": "EUR"}, "openrouter")
        assert result == "€"  # nosec B101

    def test_symbol_passthrough_dollar(self) -> None:
        """
        @brief Verify direct symbol `"$"` in API raw is returned as-is.
        @return {None} Function return value.
        @satisfies REQ-050
        """
        result = resolve_currency_symbol({"currency": "$"}, "openai")
        assert result == "$"  # nosec B101

    def test_symbol_passthrough_pound(self) -> None:
        """
        @brief Verify direct symbol `"£"` in API raw is returned as-is.
        @return {None} Function return value.
        @satisfies REQ-050
        """
        result = resolve_currency_symbol({"currency": "£"}, "openai")
        assert result == "£"  # nosec B101

    def test_symbol_passthrough_euro(self) -> None:
        """
        @brief Verify direct symbol `"€"` in API raw is returned as-is.
        @return {None} Function return value.
        @satisfies REQ-050
        """
        result = resolve_currency_symbol({"currency": "€"}, "openai")
        assert result == "€"  # nosec B101

    def test_missing_currency_key_falls_back_to_config(self) -> None:
        """
        @brief Verify missing `currency` key falls back to configured provider symbol.
        @return {None} Function return value.
        @satisfies REQ-050
        """
        from unittest.mock import patch

        from aibar.config import RuntimeConfig, resolve_currency_symbol

        fake_config = RuntimeConfig(currency_symbols={"copilot": "£"})
        with patch("aibar.config.load_runtime_config", return_value=fake_config):
            result = resolve_currency_symbol({}, "copilot")
        assert result == "£"  # nosec B101

    def test_unknown_currency_value_falls_back_to_config_then_default(self) -> None:
        """
        @brief Verify unrecognised currency value in API raw falls back to default `"$"`.
        @return {None} Function return value.
        @satisfies REQ-050
        """
        result = resolve_currency_symbol({"currency": "UNKNOWN"}, "codex")
        assert result == "$"  # nosec B101

    def test_none_raw_falls_back_to_default(self) -> None:
        """
        @brief Verify `None` raw dict falls back to default `"$"`.
        @return {None} Function return value.
        @satisfies REQ-050
        """
        result = resolve_currency_symbol(None, "codex")
        assert result == "$"  # nosec B101


class TestCliPrintResultUsesCurrencySymbol:
    """
    @brief CLI _print_result currency symbol display tests.
    @satisfies REQ-051
    """

    def test_print_result_uses_metrics_currency_symbol(self, capsys) -> None:
        """
        @brief Verify `_print_result` renders cost with `metrics.currency_symbol`, not hardcoded `$`.
        @param capsys {pytest.CaptureFixture} Pytest stdout/stderr capture fixture.
        @return {None} Function return value.
        @satisfies REQ-051
        """
        from aibar.cli import _print_result
        from aibar.providers.base import (
            ProviderName,
            ProviderResult,
            UsageMetrics,
            WindowPeriod,
        )

        metrics = UsageMetrics(cost=1.2345, currency_symbol="£")
        result = ProviderResult(
            provider=ProviderName.CODEX,
            window=WindowPeriod.DAY_7,
            metrics=metrics,
        )
        _print_result(ProviderName.CODEX, result)

        captured = capsys.readouterr()
        assert "£1.2345" in captured.out  # nosec B101
        assert "$1.2345" not in captured.out  # nosec B101

    def test_print_result_dollar_symbol_still_works(self, capsys) -> None:
        """
        @brief Verify `_print_result` renders cost with `$` when currency_symbol is `"$"`.
        @param capsys {pytest.CaptureFixture} Pytest stdout/stderr capture fixture.
        @return {None} Function return value.
        @satisfies REQ-051
        """
        from aibar.cli import _print_result
        from aibar.providers.base import (
            ProviderName,
            ProviderResult,
            UsageMetrics,
            WindowPeriod,
        )

        metrics = UsageMetrics(cost=0.5000, currency_symbol="$")
        result = ProviderResult(
            provider=ProviderName.OPENAI,
            window=WindowPeriod.DAY_7,
            metrics=metrics,
        )
        _print_result(ProviderName.OPENAI, result)

        captured = capsys.readouterr()
        assert "$0.5000" in captured.out  # nosec B101

    def test_print_result_uses_provider_colored_panel_and_progress_bar(self, capsys) -> None:
        """
        @brief Verify `_print_result` renders provider-colored panel and progress bar in text mode.
        @param capsys {pytest.CaptureFixture} Pytest stdout/stderr capture fixture.
        @return {None} Function return value.
        @satisfies REQ-067
        """
        from aibar.cli import _print_result
        from aibar.providers.base import (
            ProviderName,
            ProviderResult,
            UsageMetrics,
            WindowPeriod,
        )

        metrics = UsageMetrics(limit=100.0, remaining=75.0, currency_symbol="$")
        result = ProviderResult(
            provider=ProviderName.AGY,
            window=WindowPeriod.DAY_7,
            metrics=metrics,
            raw={
                "agy_quotas": [
                    {
                        "quota_key": "gemini_weekly",
                        "label": "Gemini Models Usage:   7d",
                        "remaining_percent": 42.5,
                        "percentage": 57.5,
                    }
                ]
            },
        )
        _print_result(ProviderName.AGY, result)
        captured = capsys.readouterr()

        assert "╭" in captured.out  # nosec B101
        assert "╰" in captured.out  # nosec B101
        assert "Usage:" in captured.out  # nosec B101
        assert "█" in captured.out  # nosec B101
        assert "Updated:" in captured.out  # nosec B101
        assert "Next:" in captured.out  # nosec B101
