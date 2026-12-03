"""
@file
@brief OpenRouter key usage and credit provider.
@details Fetches key usage snapshots and credit limits, then transforms provider payloads into normalized cost and credit quota metrics. Exposes the all-time API usage total (`data.usage`) as `UsageMetrics.total_cost`; the key API exposes no per-key request/token counters so those metrics stay `None`.
"""

import math

import httpx

from aibar.providers.base import (
    AuthenticationError,
    BaseProvider,
    ProviderError,
    ProviderName,
    ProviderResult,
    UsageMetrics,
    WindowPeriod,
)


class OpenRouterUsageProvider(BaseProvider):
    """
    @brief Define open router usage provider component.
    @details Encapsulates open router usage provider state and operations for AIBar runtime flows with deterministic behavior and explicit interfaces. The provider issues one key-usage GET to `USAGE_URL` plus one non-fatal account-credits GET to `CREDITS_URL` whose `total_credits`/`total_usage`/`total_available` fields are normalized into `raw.openrouter_credits`.
    """

    name = ProviderName.OPENROUTER
    USAGE_URL = "https://openrouter.ai/api/v1/key"
    CREDITS_URL = "https://openrouter.ai/api/v1/credits"
    TOKEN_ENV_VAR = "OPENROUTER_API_KEY"  # nosec B105

    def __init__(self, api_key: str | None = None) -> None:
        """
        @brief Execute init.
        @details Applies init logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
        @param api_key {str | None} Input parameter `api_key`.
        @return {None} Function return value.
        """
        if api_key:
            self._api_key = api_key
        else:
            from aibar.config import config
            self._api_key = config.get_token(ProviderName.OPENROUTER)

    def is_configured(self) -> bool:
        """
        @brief Execute is configured.
        @details Applies is configured logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
        @return {bool} Function return value.
        """
        return bool(self._api_key)

    def get_config_help(self) -> str:
        """
        @brief Execute get config help.
        @details Applies get config help logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
        @return {str} Function return value.
        """
        return f"""OpenRouter Usage Provider Configuration:

1. Create an API key in OpenRouter
2. Set environment variable:
   export {self.TOKEN_ENV_VAR}=sk-or-...
"""

    async def fetch(self, window: WindowPeriod = WindowPeriod.DAY_7) -> ProviderResult:
        """
        @brief Execute fetch.
        @details Fetches the key-usage payload from `USAGE_URL`, then performs the non-fatal account-credits GET from `CREDITS_URL` (REQ-271) and stores the normalized `total_credits`/`total_usage`/`total_available` floats in `raw.openrouter_credits` (REQ-272); credits failures leave the key-usage result unchanged.
        @param window {WindowPeriod} Input parameter `window`.
        @return {ProviderResult} Function return value.
        @throws {Exception} Propagates explicit raised error states from internal validation or provider operations.
        @satisfies REQ-271
        @satisfies REQ-272
        """
        if not self.is_configured():
            return self._make_error_result(
                window=window,
                error=f"Not configured. Set {self.TOKEN_ENV_VAR} environment variable.",
            )

        try:
            from aibar.config import get_api_call_timeout_seconds

            async with httpx.AsyncClient(timeout=get_api_call_timeout_seconds()) as client:
                request_headers = {
                    "Authorization": f"Bearer {self._api_key}",
                    "Accept": "application/json",
                    "User-Agent": "aibar",
                }
                response = await client.get(
                    self.USAGE_URL,
                    headers=request_headers,
                )

                if response.status_code == 401:
                    raise AuthenticationError("Invalid API key")

                if response.status_code == 402:
                    return self._make_error_result(
                        window=window,
                        error="Payment required (negative balance). Add credits.",
                        raw={"status_code": 402, "body": response.text},
                    )

                if response.status_code == 429:
                    retry_after_raw = response.headers.get("retry-after")
                    try:
                        retry_after_seconds = (
                            max(0.0, float(retry_after_raw))
                            if retry_after_raw is not None
                            else 0.0
                        )
                    except (TypeError, ValueError):
                        retry_after_seconds = 0.0
                    return self._make_error_result(
                        window=window,
                        error="Rate limited. Try again later.",
                        raw={
                            "status_code": 429,
                            "retry_after_seconds": retry_after_seconds,
                            "retry_after_unavailable": retry_after_raw is None,
                        },
                    )

                if response.status_code != 200:
                    return self._make_error_result(
                        window=window,
                        error=f"API error: HTTP {response.status_code}",
                        raw={"status_code": response.status_code, "body": response.text},
                    )

                data = response.json()
                result = self._parse_response(data, window)
                credits = await self._fetch_credits(client, request_headers)
                if credits:
                    result.raw["openrouter_credits"] = credits
                return result

        except AuthenticationError:
            raise
        except httpx.TimeoutException:
            return self._make_error_result(window=window, error="Request timed out")
        except httpx.RequestError as e:
            return self._make_error_result(window=window, error=f"Network error: {e}")
        except Exception as e:
            raise ProviderError(f"Unexpected error: {e}") from e

    async def _fetch_credits(
        self, client: httpx.AsyncClient, headers: dict
    ) -> dict:
        """
        @brief Fetch and normalize the OpenRouter account-credits payload non-fatally.
        @details Issues one GET to `CREDITS_URL` (REQ-271), decodes the `data` object, and normalizes `total_credits`, `total_usage`, and `total_available` through `_to_optional_float` into one float record (REQ-272); when the API omits `total_available`, it is derived as `total_credits - total_usage` when both components are finite so the Pay-as-you-go balance surface stays populated. HTTP failures, non-JSON payloads, missing `data`, and transport errors return an empty record so the key-usage result stays unchanged.
        @param client {httpx.AsyncClient} Shared asynchronous client with the key timeout.
        @param headers {dict} Key-authentication request headers.
        @return {dict} Normalized credits record; empty when unavailable.
        @satisfies REQ-271
        @satisfies REQ-272
        """
        try:
            credits_response = await client.get(self.CREDITS_URL, headers=headers)
            if credits_response.status_code != 200:
                return {}
            credits_payload = credits_response.json()
            if not isinstance(credits_payload, dict):
                return {}
            credits_data = credits_payload.get("data", {})
            if not isinstance(credits_data, dict):
                return {}
            credits: dict = {}
            for field in ("total_credits", "total_usage", "total_available"):
                value = self._to_optional_float(credits_data.get(field))
                if value is not None:
                    credits[field] = value
            if "total_available" not in credits:
                total_credits = credits.get("total_credits")
                total_usage = credits.get("total_usage")
                if total_credits is not None and total_usage is not None:
                    credits["total_available"] = total_credits - total_usage
            return credits
        except (httpx.HTTPError, ValueError):
            return {}

    def _parse_response(self, data: dict, window: WindowPeriod) -> ProviderResult:
        """
        @brief Normalize OpenRouter key-usage payload to ProviderResult with API credit quota.
        @details Derives current spend from `usage_monthly` via `_get_usage`, then
        projects that spend against the API key credit total `data.limit` so the
        normalized `metrics.limit` equals the total credit and `metrics.remaining`
        equals `limit - cost` residual credit (negative when spend exceeds
        purchased credits). `UsageMetrics.usage_percent` then resolves to
        `cost / (cost + remaining) * 100` (equivalent to `cost / limit * 100`),
        exceeding `100` when over-credit so the shared >100 over-limit
        progress-bar segment renders identically to Copilot over-quota bars.
        When `data.limit` is absent or zero (e.g. free-tier keys), `limit` and
        `remaining` normalize to `None` so `usage_percent` becomes `None` and
        renderers fall back to the zero-percent usage display.
        `metrics.total_cost` normalizes the all-time API usage total `data.usage`
        (raw `data` is preserved unmodified for `show --json` consumers);
        `requests`/`input_tokens`/`output_tokens` remain `None` because the key
        API exposes no per-key request/token counters (REQ-155).
        @param data {dict} Raw OpenRouter API JSON payload.
        @param window {WindowPeriod} Effective window (`30d` for OpenRouter).
        @return {ProviderResult} Normalized provider result payload.
        @satisfies REQ-011
        @satisfies REQ-050
        @satisfies REQ-148
        @satisfies REQ-149
        @satisfies REQ-150
        @satisfies REQ-155
        @satisfies REQ-156
        """
        from aibar.config import resolve_currency_symbol

        payload = data.get("data", {})

        usage = self._get_usage(payload, window)
        cost = usage
        limit = self._to_float(payload.get("limit"))
        if limit > 0:
            remaining = limit - cost
        else:
            limit = None
            remaining = None

        currency_symbol = resolve_currency_symbol(data, self.name.value)

        metrics = UsageMetrics(
            cost=cost,
            requests=None,
            input_tokens=None,
            output_tokens=None,
            total_cost=self._to_optional_float(payload.get("usage")),
            remaining=remaining,
            limit=limit,
            reset_at=None,
            currency_symbol=currency_symbol,
        )

        return ProviderResult(
            provider=self.name,
            window=window,
            metrics=metrics,
            raw=data,
        )

    def _get_usage(self, payload: dict, window: WindowPeriod) -> float:
        """
        @brief Execute get usage.
        @details Applies get usage logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
        @param payload {dict} Input parameter `payload`.
        @param window {WindowPeriod} Input parameter `window`.
        @return {float} Function return value.
        """
        if window == WindowPeriod.DAY_30:
            return self._to_float(payload.get("usage_monthly"))
        if window == WindowPeriod.HOUR_5:
            return self._to_float(payload.get("usage_daily"))
        return self._to_float(payload.get("usage_weekly"))

    def _get_byok_usage(self, payload: dict, window: WindowPeriod) -> float:
        """
        @brief Execute get byok usage.
        @details Applies get byok usage logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
        @param payload {dict} Input parameter `payload`.
        @param window {WindowPeriod} Input parameter `window`.
        @return {float} Function return value.
        """
        if window == WindowPeriod.DAY_30:
            return self._to_float(payload.get("byok_usage_monthly"))
        if window == WindowPeriod.HOUR_5:
            return self._to_float(payload.get("byok_usage_daily"))
        return self._to_float(payload.get("byok_usage_weekly"))

    def _to_float(self, value: float | None) -> float:
        """
        @brief Execute to float.
        @details Applies to float logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
        @param value {float | int | None} Input parameter `value`.
        @return {float} Function return value.
        """
        if value is None:
            return 0.0
        try:
            return float(value)
        except (TypeError, ValueError):
            return 0.0

    def _to_optional_float(self, value: object) -> float | None:
        """
        @brief Convert one API numeric field to float preserving missing values as None.
        @details Extracts `data.usage` (all-time API usage total) into a normalized
        `UsageMetrics.total_cost` value. Returns `None` for absent, non-numeric, and
        non-finite payload values so renderers can distinguish unavailable totals
        from exact zero usage.
        @param value {object} Raw candidate value from the OpenRouter key payload.
        @return {float | None} Parsed finite float total or None when unavailable.
        @satisfies REQ-156
        """
        if not isinstance(value, (int, float, str)):
            return None
        try:
            parsed = float(value)
        except (TypeError, ValueError):
            return None
        if not math.isfinite(parsed):
            return None
        return parsed
