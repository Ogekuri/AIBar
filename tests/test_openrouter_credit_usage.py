"""
@file
@brief OpenRouter API credit progress-bar regression tests.
@details Verifies OpenRouter usage metrics and progress bars derive from the
OpenRouter key credit total `data.limit` so the percentage equals
`cost / (cost + remaining) * 100` (equivalent to `cost / limit * 100`),
over-credit spend renders the shared >100 over-limit segment identically to
Copilot over-quota bars, and absent API credit fields normalize to `None`
so renderers fall back to the zero-percent usage display.
@satisfies REQ-011
@satisfies REQ-148
@satisfies REQ-149
@satisfies REQ-150
@satisfies TST-063
"""

import asyncio
import re
from typing import Self

import pytest
from aibar.cli import _build_result_panel
from aibar.providers.base import (
    ProviderName,
    ProviderResult,
    UsageMetrics,
    WindowPeriod,
)
from aibar.providers.openrouter import OpenRouterUsageProvider

_ANSI_ESCAPE_PATTERN = re.compile(r"\x1b\[[0-9;]*m")


def _strip_ansi(text: str) -> str:
    """
    @brief Remove ANSI SGR escape sequences from one string.
    @details Strips provider-color codes so structural bar equality can be compared
    across providers that differ only by base-fill color.
    @param text {str} Possibly ANSI-decorated string.
    @return {str} String with all `\\x1b[...m` sequences removed.
    """
    return _ANSI_ESCAPE_PATTERN.sub("", text)


def _usage_line(name: ProviderName, result: ProviderResult) -> str:
    """
    @brief Extract the first `Usage:` row from one provider panel.
    @param name {ProviderName} Provider enum key for panel rendering.
    @param result {ProviderResult} Provider result payload.
    @return {str} Rendered `Usage: <window> <progress_bar> <percent>%` row.
    """
    _title, lines = _build_result_panel(name, result)
    return next(line for line in lines if line.startswith("Usage:"))


def test_openrouter_parse_response_projects_spend_against_api_credit() -> None:
    """
    @brief Verify OpenRouter metrics derive percentage from API credit total.
    @details With `data.limit=100` and `usage_monthly=50`, `metrics.limit` equals
    the API credit total, `metrics.remaining` equals `limit - cost` residual
    credit, and `usage_percent = cost / (cost + remaining) * 100` resolves to
    `50.0`. Missing `data.limit` normalizes `limit`/`remaining` to `None` so
    `usage_percent` becomes `None` and renderers fall back to zero-percent.
    @return {None} Function return value.
    @satisfies REQ-011
    @satisfies REQ-148
    @satisfies REQ-149
    @satisfies TST-063
    """
    provider = OpenRouterUsageProvider(api_key="test-openrouter-key")

    in_credit = provider._parse_response(
        {"data": {"usage_monthly": 50.0, "limit": 100.0, "limit_remaining": 50.0}},
        WindowPeriod.DAY_30,
    )
    assert in_credit.metrics.limit == 100.0  # nosec B101
    assert in_credit.metrics.remaining == 50.0  # nosec B101
    assert in_credit.metrics.cost == 50.0  # nosec B101
    in_credit_usage_percent = in_credit.metrics.usage_percent
    assert in_credit_usage_percent is not None  # nosec B101
    assert abs(in_credit_usage_percent - 50.0) < 1e-9  # nosec B101
    assert in_credit.raw["data"]["limit"] == 100.0  # nosec B101
    assert in_credit.raw["data"]["limit_remaining"] == 50.0  # nosec B101

    over_credit = provider._parse_response(
        {"data": {"usage_monthly": 300.0, "limit": 100.0}},
        WindowPeriod.DAY_30,
    )
    assert over_credit.metrics.limit == 100.0  # nosec B101
    assert over_credit.metrics.remaining == -200.0  # nosec B101
    assert over_credit.metrics.usage_percent is not None  # nosec B101
    assert over_credit.metrics.usage_percent > 100.0  # nosec B101
    assert abs(over_credit.metrics.usage_percent - 300.0) < 1e-9  # nosec B101

    missing_limit = provider._parse_response(
        {"data": {"usage_monthly": 50.0}},
        WindowPeriod.DAY_30,
    )
    assert missing_limit.metrics.limit is None  # nosec B101
    assert missing_limit.metrics.remaining is None  # nosec B101
    assert missing_limit.metrics.usage_percent is None  # nosec B101


def test_openrouter_over_credit_bar_matches_copilot_over_quota_bar() -> None:
    """
    @brief Verify over-credit OpenRouter bar reuses the Copilot over-quota bar mechanism.
    @details At the same >100 percentage, the OpenRouter over-credit bar and a
    Copilot over-quota bar share identical structure (100% boundary marker `|`
    and over-limit segment `▓`) after stripping provider-color ANSI codes,
    proving REQ-150 parity with the Copilot over-quota rendering.
    @return {None} Function return value.
    @satisfies REQ-149
    @satisfies REQ-150
    @satisfies TST-063
    """
    provider = OpenRouterUsageProvider(api_key="test-openrouter-key")
    openrouter_result = provider._parse_response(
        {"data": {"usage_monthly": 150.0, "limit": 100.0}},
        WindowPeriod.DAY_30,
    )
    copilot_result = ProviderResult(
        provider=ProviderName.COPILOT,
        window=WindowPeriod.DAY_30,
        metrics=UsageMetrics(remaining=-50.0, limit=100.0),
    )

    over_credit_usage_percent = openrouter_result.metrics.usage_percent
    assert over_credit_usage_percent is not None  # nosec B101
    assert abs(over_credit_usage_percent - 150.0) < 1e-9  # nosec B101

    openrouter_line = _usage_line(ProviderName.OPENROUTER, openrouter_result)
    copilot_line = _usage_line(ProviderName.COPILOT, copilot_result)

    assert openrouter_line.endswith(" 150.0%")  # nosec B101
    assert copilot_line.endswith(" 150.0%")  # nosec B101
    assert _strip_ansi(openrouter_line) == _strip_ansi(copilot_line)  # nosec B101
    assert "▓" in _strip_ansi(openrouter_line)  # nosec B101
    assert "|" in _strip_ansi(openrouter_line)  # nosec B101


class _FakeResponse:
    """
    @brief Minimal httpx.Response substitute for OpenRouter fetch tests.
    @param status_code {int} HTTP status code to expose.
    @param payload {dict} JSON payload returned by `json()`.
    """

    def __init__(self, status_code: int = 200, payload: dict | None = None) -> None:
        """
        @brief Initialize one fake HTTP response.
        @param status_code {int} HTTP status code to expose.
        @param payload {dict | None} JSON payload returned by `json()`.
        @return {None} Function return value.
        """
        self.status_code = status_code
        self._payload = payload if payload is not None else {}
        self.text = "{}"

    def json(self) -> dict:
        """
        @brief Return the decoded JSON payload.
        @return {dict} Response payload.
        """
        return self._payload


class _FakeAsyncClient:
    """
    @brief Minimal httpx.AsyncClient substitute routing responses per URL.
    @details Records every requested URL so tests can assert the exact call
    sequence of the key-usage GET followed by the credits GET.
    """

    def __init__(self, responses: dict) -> None:
        """
        @brief Initialize the fake async client.
        @param responses {dict} Mapping from request URL to `_FakeResponse`.
        @return {None} Function return value.
        """
        self._responses = responses
        self.calls: list[str] = []

    async def __aenter__(self) -> Self:
        """
        @brief Enter the asynchronous context manager.
        @return {Self} The same client instance.
        """
        return self

    async def __aexit__(self, *exc_info: object) -> bool:
        """
        @brief Exit the asynchronous context manager.
        @param exc_info {tuple[object, ...]} Exception triple (unused).
        @return {bool} False so exceptions propagate.
        """
        del exc_info
        return False

    async def get(self, url: str, headers: dict | None = None) -> _FakeResponse:
        """
        @brief Record one GET request and return the URL-matched response.
        @param url {str} Request URL.
        @param headers {dict | None} Request headers (recorded unused).
        @return {_FakeResponse} Configured fake response.
        """
        del headers
        self.calls.append(url)
        return self._responses[url]


def _install_openrouter_transport(
    monkeypatch: pytest.MonkeyPatch, responses: dict
) -> _FakeAsyncClient:
    """
    @brief Install a deterministic httpx transport substitute for OpenRouter.
    @param monkeypatch {pytest.MonkeyPatch} Pytest monkeypatch fixture.
    @param responses {dict} Mapping from request URL to `_FakeResponse`.
    @return {_FakeAsyncClient} Installed fake client for call-sequence asserts.
    """
    client = _FakeAsyncClient(responses)
    monkeypatch.setattr(
        "aibar.providers.openrouter.httpx.AsyncClient",
        lambda *args, **kwargs: client,
    )
    monkeypatch.setattr(
        "aibar.config.get_api_call_timeout_seconds", lambda: 1.0
    )
    return client


def test_fetch_credits_maps_raw_and_survives_cache_roundtrip(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """
    @brief Verify OpenRouter fetch maps the credits payload into raw and round-trips.
    @details Mocks the key-usage GET and the credits GET, asserts the exact
    call sequence, asserts `raw.openrouter_credits` carries the normalized
    finite floats, and asserts the record survives the Pydantic JSON
    serialization round-trip used by the cache pipeline.
    @param monkeypatch {pytest.MonkeyPatch} Pytest monkeypatch fixture.
    @return {None} Function return value.
    @satisfies REQ-271
    @satisfies REQ-272
    @satisfies TST-121
    """
    provider = OpenRouterUsageProvider(api_key="test-openrouter-key")
    key_payload = {"data": {"usage_monthly": 1.5, "limit": 50.0, "usage": 10.0}}
    credits_payload = {
        "data": {
            "total_credits": 20.0,
            "total_usage": 1.85,
            "total_available": 18.15,
        }
    }
    client = _install_openrouter_transport(
        monkeypatch,
        {
            provider.USAGE_URL: _FakeResponse(200, key_payload),
            provider.CREDITS_URL: _FakeResponse(200, credits_payload),
        },
    )

    result = asyncio.run(provider.fetch(WindowPeriod.DAY_30))

    assert client.calls == [provider.USAGE_URL, provider.CREDITS_URL]  # nosec B101
    assert not result.is_error  # nosec B101
    credits_raw = result.raw.get("openrouter_credits")
    assert credits_raw == {  # nosec B101
        "total_credits": 20.0,
        "total_usage": 1.85,
        "total_available": 18.15,
    }
    roundtrip = ProviderResult.model_validate(result.model_dump(mode="json"))
    assert roundtrip.raw["openrouter_credits"] == credits_raw  # nosec B101


def test_fetch_credits_failure_is_non_fatal(monkeypatch: pytest.MonkeyPatch) -> None:
    """
    @brief Verify a failing credits GET leaves the key-usage result untouched.
    @details Mocks a 403 credits response and asserts the fetch still returns a
    non-error result with the key-usage payload and no `openrouter_credits`
    raw record.
    @param monkeypatch {pytest.MonkeyPatch} Pytest monkeypatch fixture.
    @return {None} Function return value.
    @satisfies REQ-271
    @satisfies TST-121
    """
    provider = OpenRouterUsageProvider(api_key="test-openrouter-key")
    key_payload = {"data": {"usage_monthly": 1.5, "limit": 50.0}}
    client = _install_openrouter_transport(
        monkeypatch,
        {
            provider.USAGE_URL: _FakeResponse(200, key_payload),
            provider.CREDITS_URL: _FakeResponse(403, {"error": "forbidden"}),
        },
    )

    result = asyncio.run(provider.fetch(WindowPeriod.DAY_30))

    assert client.calls == [provider.USAGE_URL, provider.CREDITS_URL]  # nosec B101
    assert not result.is_error  # nosec B101
    assert "openrouter_credits" not in result.raw  # nosec B101


def test_fetch_credits_omits_non_finite_fields(monkeypatch: pytest.MonkeyPatch) -> None:
    """
    @brief Verify non-finite credits fields are omitted from the raw record.
    @details Mocks a credits payload with a non-numeric `total_credits` and
    asserts only the finite `total_available` field is normalized into
    `raw.openrouter_credits`.
    @param monkeypatch {pytest.MonkeyPatch} Pytest monkeypatch fixture.
    @return {None} Function return value.
    @satisfies REQ-272
    @satisfies TST-121
    """
    provider = OpenRouterUsageProvider(api_key="test-openrouter-key")
    key_payload = {"data": {"usage_monthly": 1.5}}
    credits_payload = {"data": {"total_credits": "n/a", "total_available": 18.15}}
    _install_openrouter_transport(
        monkeypatch,
        {
            provider.USAGE_URL: _FakeResponse(200, key_payload),
            provider.CREDITS_URL: _FakeResponse(200, credits_payload),
        },
    )

    result = asyncio.run(provider.fetch(WindowPeriod.DAY_30))

    assert not result.is_error  # nosec B101
    assert result.raw["openrouter_credits"] == {"total_available": 18.15}  # nosec B101


def test_fetch_credits_derives_total_available_from_real_payload(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """
    @brief Verify total_available is derived when the credits API omits it.
    @details Uses the observed real credits payload shape (`total_credits` and
    `total_usage` only) and asserts `raw.openrouter_credits.total_available`
    equals `total_credits - total_usage` so the Pay-as-you-go balance row can
    render; explicitly provided `total_available` values are never overwritten.
    @param monkeypatch {pytest.MonkeyPatch} Pytest monkeypatch fixture.
    @return {None} Function return value.
    @satisfies REQ-272
    @satisfies REQ-273
    @satisfies TST-121
    """
    provider = OpenRouterUsageProvider(api_key="test-openrouter-key")
    key_payload = {"data": {"usage_monthly": 0.0, "limit": 50.0}}
    credits_payload = {"data": {"total_credits": 150, "total_usage": 131.849553551}}
    client = _install_openrouter_transport(
        monkeypatch,
        {
            provider.USAGE_URL: _FakeResponse(200, key_payload),
            provider.CREDITS_URL: _FakeResponse(200, credits_payload),
        },
    )

    result = asyncio.run(provider.fetch(WindowPeriod.DAY_30))

    assert client.calls == [provider.USAGE_URL, provider.CREDITS_URL]  # nosec B101
    assert not result.is_error  # nosec B101
    assert result.raw["openrouter_credits"]["total_available"] == pytest.approx(  # nosec B101
        150 - 131.849553551
    )