"""
@file
@brief GNOME extension quota-label regressions.
@details Ensures quota-only provider cards use the required credit/reset wording format.
"""

import re
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
EXTENSION_PATH = (
    PROJECT_ROOT
    / "src"
    / "aibar"
    / "aibar"
    / "gnome-extension"
    / "aibar@aibar.panel"
    / "extension.js"
)
METADATA_PATH = (
    PROJECT_ROOT
    / "src"
    / "aibar"
    / "aibar"
    / "gnome-extension"
    / "aibar@aibar.panel"
    / "metadata.json"
)
STYLESHEET_PATH = (
    PROJECT_ROOT
    / "src"
    / "aibar"
    / "aibar"
    / "gnome-extension"
    / "aibar@aibar.panel"
    / "stylesheet.css"
)


def test_quota_only_label_uses_remaining_credits_prefix_and_bold_remaining() -> None:
    """
    @brief Verify quota-only card labels use required prefix and bold remaining value.
    """
    source = EXTENSION_PATH.read_text(encoding="utf-8")
    assert (  # nosec B101
        "Remaining credits: <b>${metrics.remaining.toFixed(1)}</b>/${metrics.limit.toFixed(1)}"
        in source
    )
    assert "remaining credits" not in source  # nosec B101


def test_reset_labels_use_reset_in_prefix_with_colon() -> None:
    """
    @brief Verify extension reset labels use the 'Reset in:' prefix.
    """
    source = EXTENSION_PATH.read_text(encoding="utf-8")
    assert "Reset in:" in source  # nosec B101
    assert "Resets in " not in source  # nosec B101


def test_rate_limit_failures_render_error_banner_with_http_retry_metadata() -> None:
    """
    @brief Verify extension failed-state rendering uses status/reason block format.
    @satisfies REQ-017
    @satisfies TST-004
    """
    source = EXTENSION_PATH.read_text(encoding="utf-8")
    assert (  # nosec B101
        "const isError = effectiveError !== null && effectiveError !== undefined;"
        in source
    )
    assert "`Status: FAIL\\n\\nReason: ${effectiveError}`" in source  # nosec B101
    assert "`Window: ${windowLabel}`" not in source  # nosec B101
    assert "`Error: ${effectiveError}`" not in source  # nosec B101
    assert "card.errorLabel.text = errorLines.join('\\n');" not in source  # nosec B101


def test_limit_reached_suffix_is_appended_to_reset_labels_at_displayed_full_usage() -> (
    None
):
    """
    @brief Verify reset labels append `⚠️ Limit reached!` for displayed full usage.
    @satisfies REQ-017
    """
    source = EXTENSION_PATH.read_text(encoding="utf-8")
    assert "function _isDisplayedFullPercent(pct)" in source  # nosec B101
    assert (  # nosec B101
        "const shouldShowLimitReached = allowLimitReached && _isDisplayedFullPercent(pct);"
        in source
    )
    assert "bar.resetLabel.text = `${baseText} ⚠️ Limit reached!`;" in source  # nosec B101


def test_quota_providers_scope_30d_bars_and_text_only_usage_rendering() -> None:
    """
    @brief Verify only Copilot and OpenRouter keep 30d bars while OpenAI and GeminiAI use text-only usage rows.
    @details Asserts source limits `WINDOW_BAR_30D_PROVIDERS` to bar-enabled single-window
    providers, defines text-only usage providers for `openai/geminiai`, and reuses
    configured `30d` labels for both bar and text-only rendering.
    @satisfies REQ-130
    @satisfies TST-004
    @satisfies TST-052
    """
    source = EXTENSION_PATH.read_text(encoding="utf-8")
    assert (  # nosec B101
        "const PROGRESS_BAR_PROVIDERS = new Set(['agy', 'openrouter', 'copilot', 'codex', 'zai']);"
        in source
    )
    assert "const TEXT_USAGE_PROVIDERS = new Set(['openai', 'geminiai', 'deepseek']);" in source  # nosec B101
    assert (  # nosec B101
        "const WINDOW_BAR_30D_PROVIDERS = new Set(['copilot', 'openrouter']);"
        in source
    )
    assert "const DEFAULT_WINDOW_LABELS = Object.freeze({" in source  # nosec B101
    assert "openrouter: '30d'" in source  # nosec B101
    assert "openai: '30d'" in source  # nosec B101
    assert "geminiai: '30d'" in source  # nosec B101
    assert "this._windowLabels = {...DEFAULT_WINDOW_LABELS};" in source  # nosec B101
    assert "const isTextUsageProvider = TEXT_USAGE_PROVIDERS.has(providerName);" in source  # nosec B101
    assert "WINDOW_BAR_30D_PROVIDERS.has(providerName)" in source  # nosec B101
    assert "PROGRESS_BAR_PROVIDERS.has(providerName)" in source  # nosec B101
    assert "const configuredWindowLabel = (" in source  # nosec B101
    assert "this._windowLabels[providerName]" in source  # nosec B101
    assert "card.fiveHourBar.label.text = configuredWindowLabel;" in source  # nosec B101
    assert (  # nosec B101
        "const singleWindowReset = metrics.reset_at || fiveHourReset || sevenDayReset || null;"
        in source
    )
    assert "const effectiveUsagePercent = hasUsagePercent ? usagePercent : 0;" in source  # nosec B101
    assert "card.progressLabel.text = `Usage: ${configuredWindowLabel} ${usagePercent.toFixed(1)}%`;" in source  # nosec B101
    assert "card.progressBg.hide();" in source  # nosec B101
    assert "card.progressContainer.hide();" in source  # nosec B101


def test_dual_window_providers_keep_visible_5h_and_7d_labels() -> None:
    """
    @brief Verify Codex bars keep fixed dual-window side labels.
    @details Guards the regression where dual-window providers blanked the left
    label text after card creation, causing `5h` and `7d` to disappear from the
    popup beside the progress bars. The bar-width geometry helper must not erase
    the dual-window labels because those labels are independent from fixed-window
    provider label overrides.
    @return {None} No return value.
    @satisfies REQ-017
    """
    source = EXTENSION_PATH.read_text(encoding="utf-8")
    assert "fiveHourBar = createWindowBar('5h');" in source  # nosec B101
    assert "sevenDayBar = createWindowBar('7d');" in source  # nosec B101
    assert "card.fiveHourBar.label.text = '5h';" in source  # nosec B101
    assert "card.sevenDayBar.label.text = '7d';" in source  # nosec B101
    assert "card.fiveHourBar.label.text = '';" not in source  # nosec B101
    assert "card.sevenDayBar.label.text = '';" not in source  # nosec B101


def test_provider_card_cost_rows_use_costs_prefix_style_parity_and_no_empty_row() -> (
    None
):
    """
    @brief Verify extension card cost rows use `Costs:` style parity and hide empty spacer rows.
    @details Asserts provider-card costs render `Costs:` with bold bright-white numeric values
    (including currency symbol) using `_boldWhiteMarkup(...)`, and asserts empty `BYOK` rows
    are hidden so OpenRouter/OpenAI/GeminiAI cards do not leave a blank row after `Costs:`.
    @satisfies REQ-017
    @satisfies TST-004
    """
    source = EXTENSION_PATH.read_text(encoding="utf-8")
    assert "let costLabel = new St.Label({style_class: 'aibar-stat'});" in source  # nosec B101
    assert "`Costs: ${_boldWhiteMarkup(costText)}`" in source  # nosec B101
    assert "_boldWhiteMarkup(costText)" in source  # nosec B101
    assert "card.byokLabel.hide();" in source  # nosec B101


def test_popup_labels_use_aibar_brand_casing() -> None:
    """
    @brief Verify popup label strings use AIBar casing.
    """
    source = EXTENSION_PATH.read_text(encoding="utf-8")
    assert "text: 'AIBar'," in source  # nosec B101
    assert "PopupMenu.PopupMenuItem('Open AIBar Report')" not in source  # nosec B101
    assert "PopupMenu.PopupMenuItem('Open AIBar UI')" not in source  # nosec B101
    assert "PopupMenu.PopupMenuItem('Open aibar UI')" not in source  # nosec B101


def test_panel_indicator_uses_aibar_monitor_name() -> None:
    """
    @brief Verify panel indicator title uses `AIBar Monitor`.
    @satisfies PRJ-004
    """
    source = EXTENSION_PATH.read_text(encoding="utf-8")
    assert "super._init(0.0, 'AIBar Monitor', false);" in source  # nosec B101


def test_metadata_declares_aibar_monitor_name() -> None:
    """
    @brief Verify extension metadata name is `AIBar Monitor`.
    @satisfies PRJ-004
    """
    source = METADATA_PATH.read_text(encoding="utf-8")
    assert '"name": "AIBar Monitor"' in source  # nosec B101


def test_refresh_now_popup_action_executes_forced_cli_refresh() -> None:
    """
    @brief Verify popup Refresh Now action triggers forced CLI refresh.
    @details Asserts popup wiring calls `_refreshData(true)` and refresh command
    assembly appends `--force` when `forceRefresh` is enabled.
    @return {None} Function return value.
    @satisfies DES-006
    @satisfies REQ-016
    @satisfies TST-004
    """
    source = EXTENSION_PATH.read_text(encoding="utf-8")
    assert "PopupMenu.PopupMenuItem('Refresh Now')" in source  # nosec B101
    assert "this._refreshData(true);" in source  # nosec B101
    assert "if (forceRefresh)" in source  # nosec B101
    assert "commandArgs.push('--force');" in source  # nosec B101


def test_provider_card_renders_update_at_label_bottom_right_from_freshness() -> None:
    """
    @brief Verify provider card contains bottom-right Updated/Next label sourced from `freshness` timestamps.
    @details Asserts extension source creates an `updateAtLabel` in the card and populates
    it from `json.freshness.<provider>.last_success_timestamp` and
    `json.freshness.<provider>.idle_until_timestamp` using runtime local-time `%Y-%m-%d %H:%M`
    output as `Updated: <YYYY-MM-DD HH:MM>, Next: <YYYY-MM-DD HH:MM>`, with right-aligned row layout.
    @satisfies REQ-017
    @satisfies TST-004
    """
    source = EXTENSION_PATH.read_text(encoding="utf-8")
    assert "updateAtLabel" in source  # nosec B101
    assert "aibar-update-at-label" in source  # nosec B101
    assert "aibar-update-at-row" in source  # nosec B101
    assert "updateAtSpacer" not in source  # nosec B101
    assert "json.freshness" in source  # nosec B101
    assert "this._freshnessData" in source  # nosec B101
    assert "last_success_timestamp" in source  # nosec B101
    assert "idle_until_timestamp" in source  # nosec B101
    assert "* 1000" in source  # nosec B101
    assert "_formatLocalDateTime" in source  # nosec B101
    assert "Updated:" in source  # nosec B101
    assert "Next:" in source  # nosec B101
    assert "getFullYear()" in source  # nosec B101
    assert "getHours()" in source  # nosec B101
    assert "if (freshnessState" in source  # nosec B101
    assert source.index("if (freshnessState") < source.index("if (isError)")  # nosec B101
    assert "style_class: 'aibar-reset-label aibar-update-at-label'" in source  # nosec B101
    assert "x_align: Clutter.ActorAlign.END" in source  # nosec B101
    assert "x_expand: true" in source  # nosec B101
    assert "updateAtRow.add_child(updateAtLabel);" in source  # nosec B101


def test_extension_builds_freshness_fallback_from_status_updated_at_when_freshness_missing() -> (
    None
):
    """
    @brief Verify extension derives `Updated/Next` fallback timestamps from status metadata.
    @details Asserts source defines a fallback helper that reads `statusEntry.updated_at`,
    converts it to epoch seconds, computes `idle_until_timestamp` using idle-delay seconds,
    and reuses fallback in provider-card refresh paths when `freshness` section is absent.
    @return {None} Function return value.
    @satisfies REQ-017
    @satisfies TST-004
    """
    source = EXTENSION_PATH.read_text(encoding="utf-8")
    assert (  # nosec B101
        "function _buildFallbackFreshnessState(statusEntry, idleDelaySeconds)" in source
    )
    assert "Date.parse(statusEntry.updated_at)" in source  # nosec B101
    assert "const updatedTimestamp = Math.floor(parsedMilliseconds / 1000);" in source  # nosec B101
    assert (  # nosec B101
        "const idleUntilTimestamp = updatedTimestamp + safeIntervalSeconds;" in source
    )
    assert "const IDLE_DELAY_SECONDS = 300;" in source  # nosec B101
    assert "last_success_timestamp: updatedTimestamp," in source  # nosec B101
    assert "idle_until_timestamp: idleUntilTimestamp," in source  # nosec B101
    assert "_resolveProviderFreshnessState(" in source  # nosec B101
    assert "_buildFallbackFreshnessState(statusEntry, idleDelaySeconds);" in source  # nosec B101


def test_popup_scroll_view_uses_gnome_compatible_child_attachment() -> None:
    """
    @brief Verify popup scroll-view child wiring avoids runtime TypeError on GNOME Shell.
    @details Level 0: verifies GNOME 50 set_child attachment; O(N) source scan;
    no GNOME session mutation.
    @satisfies REQ-187, TST-075
    @return {None} Function return value.
    @satisfies REQ-017
    @satisfies TST-004
    """
    source = EXTENSION_PATH.read_text(encoding="utf-8")
    assert "this._providersScrollView = new St.ScrollView({" in source  # nosec B101
    assert "style_class: 'aibar-providers-scroll'" in source  # nosec B101
    assert (  # nosec B101
        "this._providersScrollView.set_policy(St.PolicyType.NEVER, St.PolicyType.AUTOMATIC);"
        in source
    )
    assert "this._providersScrollView.set_child(this._providersContainer);" in source  # nosec B101
    assert ".add_actor(" not in source  # nosec B101
    assert "providersItem.add_child(this._providersScrollView);" in source  # nosec B101


def test_provider_cards_render_zero_api_counters_for_null_metrics() -> None:
    """
    @brief Verify extension cards normalize null API counter metrics to zero for supported providers.
    @details Asserts source defines provider gating for `openai/codex/geminiai`
    (OpenRouter is excluded per REQ-155: its key API exposes no per-key
    request/token counters) and renders `requests`/`tokens` labels with explicit
    null-to-zero fallback logic.
    @return {None} Function return value.
    @satisfies REQ-017
    @satisfies TST-004
    """
    source = EXTENSION_PATH.read_text(encoding="utf-8")
    assert (  # nosec B101
        "const API_COUNTER_PROVIDERS = new Set(['openai', 'codex', 'geminiai']);"
        in source
    )
    assert "function _providerSupportsApiCounters(providerName)" in source  # nosec B101
    assert (  # nosec B101
        "const shouldRenderApiCounters = _providerSupportsApiCounters(providerName);"
        in source
    )
    assert "const requestCount = (" in source  # nosec B101
    assert "? metrics.requests" in source  # nosec B101
    assert ": 0;" in source  # nosec B101
    assert "const inputTokens = (" in source  # nosec B101
    assert "const outputTokens = (" in source  # nosec B101
    assert "const totalTokens = inputTokens + outputTokens;" in source  # nosec B101
    assert (  # nosec B101
        "card.requestsLabel.text = `${requestCount.toLocaleString()} requests`;"
        in source
    )
    assert "card.tokensLabel.text = (" in source  # nosec B101
    assert (  # nosec B101
        "(${inputTokens.toLocaleString()} in / ${outputTokens.toLocaleString()} out)"
        in source
    )


def test_panel_percentage_labels_use_fixed_order_provider_styles_and_primary_bold() -> (
    None
):
    """
    @brief Verify panel percentage label order, provider styles, and primary bold classes.
    """
    source = EXTENSION_PATH.read_text(encoding="utf-8")
    assert "this._panelBox.add_child(this._icon);" in source  # nosec B101
    assert "this._panelBox.add_child(this._panelPercentages);" in source  # nosec B101
    assert "this._panelBox.add_child(this._panelLabel);" in source  # nosec B101

    agy_idx = source.index(
        "this._panelPercentages.add_child(this._panelAgyPctLabel);"
    )
    agy_7d_idx = source.index(
        "this._panelPercentages.add_child(this._panelAgy7dPctLabel);"
    )
    openrouter_cost_idx = source.index(
        "this._panelPercentages.add_child(this._panelOpenRouterCostLabel);"
    )
    copilot_idx = source.index(
        "this._panelPercentages.add_child(this._panelCopilotPctLabel);"
    )
    codex_5h_idx = source.index(
        "this._panelPercentages.add_child(this._panelCodexPctLabel);"
    )
    codex_7d_idx = source.index(
        "this._panelPercentages.add_child(this._panelCodex7dPctLabel);"
    )
    codex_cost_idx = source.index(
        "this._panelPercentages.add_child(this._panelCodexCostLabel);"
    )
    openai_cost_idx = source.index(
        "this._panelPercentages.add_child(this._panelOpenAICostLabel);"
    )
    geminiai_cost_idx = source.index(
        "this._panelPercentages.add_child(this._panelGeminiaiCostLabel);"
    )
    zai_idx = source.index(
        "this._panelPercentages.add_child(this._panelZaiPctLabel);"
    )
    zai_weekly_idx = source.index(
        "this._panelPercentages.add_child(this._panelZaiWeeklyPctLabel);"
    )
    assert (  # nosec B101
        agy_idx
        < agy_7d_idx
        < openrouter_cost_idx
        < copilot_idx
        < codex_5h_idx
        < codex_7d_idx
        < codex_cost_idx
        < openai_cost_idx
        < geminiai_cost_idx
        < zai_idx
        < zai_weekly_idx
    )

    assert (  # nosec B101
        "style_class: 'aibar-panel-pct aibar-panel-pct-primary aibar-tab-label-agy'"
        in source
    )
    assert (  # nosec B101
        "style_class: 'aibar-panel-pct aibar-panel-pct-secondary aibar-tab-label-agy'"
        in source
    )
    assert (  # nosec B101
        "style_class: 'aibar-panel-pct aibar-panel-cost aibar-tab-label-openrouter'"
        in source
    )
    assert (  # nosec B101
        "style_class: 'aibar-panel-pct aibar-panel-pct-primary aibar-tab-label-copilot'"
        in source
    )
    assert (  # nosec B101
        "style_class: 'aibar-panel-pct aibar-panel-pct-primary aibar-tab-label-codex'"
        in source
    )
    assert (  # nosec B101
        "style_class: 'aibar-panel-pct aibar-panel-pct-secondary aibar-tab-label-codex'"
        in source
    )
    assert (  # nosec B101
        "style_class: 'aibar-panel-pct aibar-panel-cost aibar-tab-label-codex'"
        in source
    )
    assert (  # nosec B101
        "style_class: 'aibar-panel-pct aibar-panel-cost aibar-tab-label-openai'"
        in source
    )
    assert (  # nosec B101
        "style_class: 'aibar-panel-pct aibar-panel-cost aibar-tab-label-geminiai'"
        in source
    )
    assert (  # nosec B101
        "style_class: 'aibar-panel-pct aibar-panel-pct-secondary aibar-tab-label-zai'"
        in source
    )
    assert (  # nosec B101
        "style_class: 'aibar-panel-pct aibar-panel-pct-primary aibar-tab-label-zai'"
        in source
    )


def test_popup_open_triggers_bar_width_reapply() -> None:
    """
    @brief Verify popup open-state-changed handler invokes _applyBarWidths.
    @details Ensures progress bar fill widths are recalculated on popup open
    to fix zero-width bars when data arrived while popup was closed.
    @satisfies REQ-017
    """
    source = EXTENSION_PATH.read_text(encoding="utf-8")
    assert "open-state-changed" in source  # nosec B101
    assert "_applyBarWidths" in source  # nosec B101
    open_idx = source.index("open-state-changed")
    apply_def_idx = source.index("_applyBarWidths()")
    assert open_idx < apply_def_idx, (  # nosec B101
        "_applyBarWidths must be defined after open-state-changed connection"
    )
    assert "card._barData.fiveHour" in source  # nosec B101
    assert "card._barData.sevenDay" in source  # nosec B101
    assert "card._barData.progress" in source  # nosec B101


def test_panel_percentage_labels_hide_when_metrics_are_unavailable() -> None:
    """
    @brief Verify panel percentage labels are omitted when usage metrics are unavailable.
    """
    source = EXTENSION_PATH.read_text(encoding="utf-8")
    assert "label.set_text('');" in source  # nosec B101
    assert "label.hide();" in source  # nosec B101
    assert "this._panelAgyPctLabel.hide();" in source  # nosec B101
    assert "this._panelAgy7dPctLabel.hide();" in source  # nosec B101
    assert "this._panelOpenRouterCostLabel.hide();" in source  # nosec B101
    assert "this._panelOpenRouterCostLabel.hide();" in source  # nosec B101
    assert "this._panelCopilotPctLabel.hide();" in source  # nosec B101
    assert "this._panelCodexPctLabel.hide();" in source  # nosec B101
    assert "this._panelCodex7dPctLabel.hide();" in source  # nosec B101
    assert "this._panelCodexCostLabel.hide();" in source  # nosec B101
    assert "this._panelOpenAICostLabel.hide();" in source  # nosec B101
    assert "this._panelGeminiaiCostLabel.hide();" in source  # nosec B101


def test_panel_labels_render_provider_scoped_bold_colored_err_for_oauth_or_rate_limit() -> (
    None
):
    """
    @brief Verify panel renders provider-scoped bold `Err` labels for OAuth/rate-limit.
    @details Asserts extension source derives provider failure categories from
    status metadata, keeps normal labels for non-failing providers, and renders
    provider-scoped `Err` tokens with provider color class and bold style class.
    @satisfies REQ-021
    """
    source = EXTENSION_PATH.read_text(encoding="utf-8")
    assert "const AUTH_ERROR_MARKER = 'authentication failed';" in source  # nosec B101
    assert "function _classifyPanelFailureCategory(statusEntry)" in source  # nosec B101
    assert "normalizedErrorText.includes(AUTH_ERROR_MARKER)" in source  # nosec B101
    assert "if (errorText.includes(RATE_LIMIT_ERROR_MESSAGE) || statusCode === 429)" in source  # nosec B101
    assert "function _panelProviderFailureState(statusData, providerName, windows)" in source  # nosec B101
    assert "const providerFailureStates = {" in source  # nosec B101
    assert "const providerErrClassNames = {" in source  # nosec B101
    assert "const providerErrPriority = ['agy', 'openrouter', 'copilot', 'codex', 'openai', 'geminiai', 'zai', 'deepseek'];" in source  # nosec B101
    assert "const errProviders = [];" in source  # nosec B101
    assert "if (state.category === 'oauth' || state.category === 'rate_limit')" in source  # nosec B101
    assert "if (errProviders.length > 0) {" in source  # nosec B101
    assert "label.remove_style_class_name('aibar-panel-err-single');" in source  # nosec B101
    assert "const errLabel = usageLabels[`${providerName}Cost`] || usageLabels[providerName];" in source  # nosec B101
    assert "errLabel.set_text('Err');" in source  # nosec B101
    assert "errLabel.add_style_class_name('aibar-panel-err-single');" in source  # nosec B101
    assert "errLabel.add_style_class_name(providerColorClass);" in source  # nosec B101
    assert ".aibar-panel-err-single {" in STYLESHEET_PATH.read_text(encoding="utf-8")  # nosec B101
    assert "font-weight: bold;" in STYLESHEET_PATH.read_text(encoding="utf-8")  # nosec B101


def test_panel_error_mapping_still_tracks_failed_provider_windows_and_costs() -> None:
    """
    @brief Verify panel status failure map still tracks provider/window FAIL states.
    @details Asserts extension preserves status-window mapping for percentage and cost
    labels so non-collapsed states retain deterministic failure metadata coverage.
    @satisfies TST-007
    """
    source = EXTENSION_PATH.read_text(encoding="utf-8")
    assert "function _panelProviderFailureState(statusData, providerName, windows)" in source  # nosec B101
    assert "entry.result !== 'FAIL'" in source  # nosec B101
    assert "const providerFailureStates = {" in source  # nosec B101
    assert "agy: _panelProviderFailureState(this._statusData, 'agy', ['30d'])" in source  # nosec B101
    assert "openrouter: _panelProviderFailureState(this._statusData, 'openrouter', ['30d'])" in source  # nosec B101
    assert "copilot: _panelProviderFailureState(this._statusData, 'copilot', ['30d'])" in source  # nosec B101
    assert "codex: _panelProviderFailureState(this._statusData, 'codex', ['5h', '7d'])" in source  # nosec B101
    assert "openai: _panelProviderFailureState(this._statusData, 'openai', ['30d'])" in source  # nosec B101
    assert "geminiai: _panelProviderFailureState(this._statusData, 'geminiai', ['30d'])" in source  # nosec B101


def test_panel_cost_text_keeps_zero_values_visible_with_currency_symbol() -> None:
    """
    @brief Verify panel cost formatter returns currency-prefixed text for numeric zero.
    @satisfies TST-007
    """
    source = EXTENSION_PATH.read_text(encoding="utf-8")
    assert "if (metrics.cost === null || metrics.cost === undefined)" in source  # nosec B101
    assert "return `${currencySymbol}${numeric.toFixed(2)}`;" in source  # nosec B101


def test_extension_reads_gnome_refresh_interval_from_json_extension_section() -> None:
    """
    @brief Verify extension reads gnome_refresh_interval_seconds from JSON extension section.
    @details Asserts extension source parses `json.extension.gnome_refresh_interval_seconds`,
    `json.extension.idle_delay_seconds`, and `json.extension.window_labels`, validates
    interval semantics, updates `this._refreshIntervalSeconds` when changed, and
    reschedules the auto-refresh timer.
    @satisfies DES-006
    @satisfies REQ-003
    @satisfies TST-004
    """
    source = EXTENSION_PATH.read_text(encoding="utf-8")
    assert "json.extension" in source  # nosec B101
    assert "gnome_refresh_interval_seconds" in source  # nosec B101
    assert "this._refreshIntervalSeconds" in source  # nosec B101
    assert "_startAutoRefresh()" in source  # nosec B101
    assert "this._refreshIntervalSeconds = newInterval;" in source  # nosec B101
    assert "idle_delay_seconds" in source  # nosec B101
    assert (  # nosec B101
        "this._idleDelaySeconds = Math.floor(extensionData.idle_delay_seconds);"
        in source
    )
    assert "extensionData.window_labels" in source  # nosec B101
    assert "this._windowLabels = {...DEFAULT_WINDOW_LABELS};" in source  # nosec B101


def test_extension_default_refresh_interval_is_60_seconds() -> None:
    """
    @brief Verify GNOME extension default refresh interval constant is 60 seconds.
    @satisfies DES-006
    """
    source = EXTENSION_PATH.read_text(encoding="utf-8")
    assert "const REFRESH_INTERVAL_SECONDS = 60;" in source  # nosec B101


def test_extension_auto_refresh_uses_configurable_interval() -> None:
    """
    @brief Verify auto-refresh timer uses `this._refreshIntervalSeconds` not a hard-coded constant.
    @satisfies DES-006
    """
    source = EXTENSION_PATH.read_text(encoding="utf-8")
    assert "this._refreshIntervalSeconds," in source  # nosec B101
    assert "REFRESH_INTERVAL_SECONDS," not in source  # nosec B101


def test_geminiai_extension_tab_order_label_and_bright_pink_styles() -> None:
    """
    @brief Verify GeminiAI extension integration uses expected order, label, and colors.
    @details Asserts provider ordering array places `openai` before `geminiai` with GeminiAI last,
    display-name mapping renders `GEMINIAI`, and stylesheet defines bright-purple
    tab/card classes for GeminiAI.
    @satisfies REQ-061
    @satisfies REQ-062
    @satisfies TST-029
    """
    extension_source = EXTENSION_PATH.read_text(encoding="utf-8")
    stylesheet_source = STYLESHEET_PATH.read_text(encoding="utf-8")

    assert (  # nosec B101
        "this._providerOrder = ['agy', 'openrouter', 'copilot', 'codex', 'openai', 'geminiai', 'zai', 'deepseek'];"
        in extension_source
    )
    assert "const PROVIDER_DISPLAY_NAMES = {" in extension_source  # nosec B101
    assert "geminiai: 'GEMINIAI'" in extension_source  # nosec B101
    assert "zai: 'Z.AI'" in extension_source  # nosec B101
    assert "_getProviderDisplayName(providerName)" in extension_source  # nosec B101
    assert "text: _getProviderDisplayName(providerName)" in extension_source  # nosec B101

    assert ".aibar-tab-active-geminiai {" in stylesheet_source  # nosec B101
    assert ".aibar-tab-label-geminiai {" in stylesheet_source  # nosec B101
    assert ".aibar-provider-geminiai {" in stylesheet_source  # nosec B101
    assert "#BF5AF2" in stylesheet_source  # nosec B101


def test_panel_icon_color_thresholds_and_blink_logic_are_defined() -> None:
    """
    @brief Verify panel icon threshold and blink behavior is implemented in source.
    @satisfies REQ-069
    @satisfies TST-007
    """
    source = EXTENSION_PATH.read_text(encoding="utf-8")
    assert "const PANEL_ICON_COLORS = {" in source  # nosec B101
    assert "if (safePercent > 75)" in source  # nosec B101
    assert "else if (safePercent > 50)" in source  # nosec B101
    assert "else if (safePercent > 25)" in source  # nosec B101
    assert "const shouldBlink = safePercent > 90;" in source  # nosec B101
    assert "GLib.timeout_add_seconds(" in source  # nosec B101
    assert "PANEL_ICON_COLORS.redDim" in source  # nosec B101


def test_panel_icon_threshold_aggregates_openrouter_usage_percent() -> None:
    """
    @brief Verify panel icon threshold aggregation includes the OpenRouter usage percentage.
    @details Source-level Level-0 regression pinning the aggregated provider set that
    feeds `_updateIconColor(...)`: OpenRouter contributes its `metrics.usage_percent`
    value (REQ-149) through the `openrouterMax` panel aggregate so the icon threshold
    reacts to any rendered percentage per REQ-069, including over-credit >100 values
    (REQ-150). Panel label rendering and canonical provider order stay unchanged
    (REQ-021, REQ-022, REQ-133).
    @satisfies REQ-069
    @satisfies REQ-149
    @satisfies REQ-150
    @satisfies TST-007
    """
    source = EXTENSION_PATH.read_text(encoding="utf-8")
    assert (  # nosec B101
        "const openrouterUsage = getPanelUsageValues('openrouter',"
        " this._usageData.openrouter);" in source
    )
    assert "openrouterMax: openrouterUsage.primary," in source  # nosec B101
    assert "panelValues.openrouterMax," in source  # nosec B101


def test_provider_color_palette_is_applied_to_tabs_cards_and_progress_fills() -> None:
    """
    @brief Verify provider bright color palette is applied consistently in stylesheet.
    @satisfies REQ-022
    @satisfies REQ-067
    """
    stylesheet_source = STYLESHEET_PATH.read_text(encoding="utf-8")
    assert (  # nosec B101
        ".aibar-tab-label-agy {" in stylesheet_source
        and "#FF3B30" in stylesheet_source
    )
    assert (  # nosec B101
        ".aibar-tab-label-openrouter {" in stylesheet_source
        and "#FF8C00" in stylesheet_source
    )
    assert (  # nosec B101
        ".aibar-tab-label-copilot {" in stylesheet_source
        and "#FFD60A" in stylesheet_source
    )
    assert (  # nosec B101
        ".aibar-tab-label-codex {" in stylesheet_source
        and "#32D74B" in stylesheet_source
    )
    assert (  # nosec B101
        ".aibar-tab-label-openai {" in stylesheet_source
        and "#0A84FF" in stylesheet_source
    )
    assert (  # nosec B101
        ".aibar-tab-label-geminiai {" in stylesheet_source
        and "#BF5AF2" in stylesheet_source
    )
    assert ".aibar-progress-provider-agy {" in stylesheet_source  # nosec B101
    assert ".aibar-progress-provider-openrouter {" in stylesheet_source  # nosec B101
    assert ".aibar-progress-provider-copilot {" in stylesheet_source  # nosec B101
    assert ".aibar-progress-provider-codex {" in stylesheet_source  # nosec B101
    assert ".aibar-progress-provider-openai {" in stylesheet_source  # nosec B101
    assert ".aibar-progress-provider-geminiai {" in stylesheet_source  # nosec B101


def test_extension_uses_cached_status_error_for_provider_cards() -> None:
    """
    @brief Verify extension card rendering consumes cache `status` failure entries.
    @details Asserts update flow resolves window-specific status entries and uses
    `statusEntry.error` fallback when payload data has no inline error.
    @satisfies REQ-061
    @satisfies TST-029
    """
    source = EXTENSION_PATH.read_text(encoding="utf-8")
    assert "const providerStatus = this._statusData[providerName];" in source  # nosec B101
    assert "const statusEntry = (" in source  # nosec B101
    assert "const statusError = (" in source  # nosec B101
    assert "const effectiveError = statusError || data.error;" in source  # nosec B101
    assert "statusEntry.retry_after_seconds" in source  # nosec B101


def test_progress_bar_handles_percentages_over_100() -> None:
    """
    @brief Verify GNOME over-limit progress bars remain scoped to bar-enabled providers.
    @details Asserts one shared geometry helper is used by single-window bars,
    dual-window bars, and fallback progress rows for `agy/openrouter/copilot/codex`,
    while `openai/geminiai` switch to text-only usage rendering without bar geometry calls.
    @satisfies REQ-121
    @satisfies REQ-130
    @satisfies TST-052
    """
    source = EXTENSION_PATH.read_text(encoding="utf-8")
    assert "function _attachOverLimitActors(backgroundActor, fillActor)" in source  # nosec B101
    assert "fillActor._aibarMarkerActor = markerActor;" in source  # nosec B101
    assert "fillActor._aibarOverLimitActor = overLimitActor;" in source  # nosec B101
    assert "function _applyProgressSegmentRadii(fillActor, markerActor, overLimitActor, fillWidth, markerWidth, overLimitWidth)" in source  # nosec B101
    assert "const markerWidth = isOverLimit ? Math.min(2, bgWidth) : 0;" in source  # nosec B101
    assert "const clampedOverLimitPercent = Math.min(normalizedPct - 100, 100);" in source  # nosec B101
    assert "fillWidth = Math.max(0, availableWidth - overLimitWidth);" in source  # nosec B101
    assert "const visibleSegments = segments.filter(segment => segment.actor && segment.width > 0);" in source  # nosec B101
    assert "firstVisible.add_style_class_name('aibar-progress-shape-left');" in source  # nosec B101
    assert "lastVisible.add_style_class_name('aibar-progress-shape-right');" in source  # nosec B101
    assert "visibleSegments[0].actor.add_style_class_name('aibar-progress-shape-full');" in source  # nosec B101
    assert "_applyProgressSegmentRadii(fillActor, markerActor, overLimitActor, fillWidth, effectiveMarkerWidth, overLimitWidth);" in source  # nosec B101
    assert "_applyProgressFillGeometry(bar.barFill, bar.barBg, pct);" in source  # nosec B101
    assert "_applyProgressFillGeometry(card.progressFill, card.progressBg, pct);" in source  # nosec B101
    assert "if (isTextUsageProvider) {" in source  # nosec B101
    assert "card._barData.progress = null;" in source  # nosec B101
    assert "card.progressBg.hide();" in source  # nosec B101
    assert "card.progressLabel.text = `Usage: ${configuredWindowLabel} ${usagePercent.toFixed(1)}%`;" in source  # nosec B101

    stylesheet_source = STYLESHEET_PATH.read_text(encoding="utf-8")
    assert ".aibar-progress-shape-none {" in stylesheet_source  # nosec B101
    assert ".aibar-progress-shape-full {" in stylesheet_source  # nosec B101
    assert ".aibar-progress-shape-left {" in stylesheet_source  # nosec B101
    assert ".aibar-progress-shape-right {" in stylesheet_source  # nosec B101
    assert ".aibar-progress-marker {" in stylesheet_source  # nosec B101
    assert ".aibar-progress-over-limit-fill {" in stylesheet_source  # nosec B101
    assert "border-radius: 3px 0 0 3px;" in stylesheet_source  # nosec B101
    assert "border-radius: 0 3px 3px 0;" in stylesheet_source  # nosec B101
    assert "width: 34px;" in stylesheet_source  # nosec B101
    assert "width: 56px;" in stylesheet_source  # nosec B101


def test_progress_bar_rounding_handles_small_and_large_overflow_segments() -> None:
    """
    @brief Verify GNOME over-limit rounding keeps a visible rounded right cap.
    @details Reproduces the status-bar defect where percentages slightly above
    `100` assigned the right edge to a too-thin neutral overflow segment while
    the neutral actor stylesheet forced that segment back to square corners.
    Requires runtime geometry logic that absorbs sub-roundable overflow into the
    100%-boundary marker and stylesheet selectors that allow marker and neutral
    overflow actors to honor right-edge shape classes.
    @satisfies REQ-121
    @satisfies TST-052
    """
    source = EXTENSION_PATH.read_text(encoding="utf-8")
    assert "const PROGRESS_ROUNDED_END_MIN_WIDTH_PX = 3;" in source  # nosec B101
    assert "let effectiveMarkerWidth = markerWidth;" in source  # nosec B101
    assert "overLimitWidth > 0 &&" in source  # nosec B101
    assert "overLimitWidth < PROGRESS_ROUNDED_END_MIN_WIDTH_PX" in source  # nosec B101
    assert "effectiveMarkerWidth = Math.min(bgWidth, markerWidth + overLimitWidth);" in source  # nosec B101
    assert "overLimitWidth = 0;" in source  # nosec B101

    stylesheet_source = STYLESHEET_PATH.read_text(encoding="utf-8")
    assert ".aibar-progress-marker.aibar-progress-shape-right," in stylesheet_source  # nosec B101
    assert ".aibar-progress-over-limit-fill.aibar-progress-shape-right {" in stylesheet_source  # nosec B101


def test_over_limit_styles_use_visible_neutral_contrast() -> None:
    """
    @brief Verify GNOME overflow styles stay visible against the dark popup background.
    @details Reproduces the screenshot-reported defect where percentages above
    `100` were geometrically present but visually blended into the popup because
    the marker used a dark fill and the excess segment used a low-contrast alpha
    color. Requires a bright-neutral boundary marker and an opaque neutral excess
    segment so the over-limit quota remains visible without reusing provider hue.
    @satisfies REQ-121
    @satisfies TST-052
    """
    stylesheet_source = STYLESHEET_PATH.read_text(encoding="utf-8")
    assert ".aibar-progress-marker {" in stylesheet_source  # nosec B101
    assert "background-color: #f2f2f2;" in stylesheet_source  # nosec B101
    assert ".aibar-progress-over-limit-fill {" in stylesheet_source  # nosec B101
    assert "background-color: #8c8c8c;" in stylesheet_source  # nosec B101
    assert "background-color: #000;" not in stylesheet_source  # nosec B101
    assert "rgba(255, 255, 255, 0.35)" not in stylesheet_source  # nosec B101


def test_extension_filters_disabled_providers_before_ui_projection() -> None:
    """
    @brief Verify extension parses `enabled_providers` before provider extraction and hides disabled-provider UI.
    @details Asserts extension source defines normalization/filter helpers for
    `enabled_providers`, applies them before assigning `json.payload`, and hides
    tab buttons plus provider cards when `this._enabledProviders[providerName]`
    is `false`.
    @return {None} Function return value.
    @satisfies REQ-127
    @satisfies TST-057
    """
    source = EXTENSION_PATH.read_text(encoding="utf-8")
    assert "const DEFAULT_ENABLED_PROVIDERS = Object.freeze({" in source  # nosec B101
    assert "function _normalizeEnabledProvidersSection(enabledProviders)" in source  # nosec B101
    assert (  # nosec B101
        "function _filterProviderObjectByEnabledProviders(providerData, enabledProviders)"
        in source
    )
    assert "json.enabled_providers" in source  # nosec B101
    assert "this._enabledProviders = _normalizeEnabledProvidersSection(" in source  # nosec B101
    assert "this._usageData = _filterProviderObjectByEnabledProviders(" in source  # nosec B101
    assert source.index("json.enabled_providers") < source.index("this._usageData = _filterProviderObjectByEnabledProviders(")  # nosec B101
    assert "if (this._enabledProviders[providerName] === false)" in source  # nosec B101
    assert "tabData.button.hide();" in source  # nosec B101
    assert "card.container.hide();" in source  # nosec B101


def test_openrouter_key_rows_render_on_card_labels() -> None:
    """
    @brief Verify OpenRouter card renders the Key monetary rows on dedicated labels.
    @details Asserts the card renders `Key limit (30d)` on `costLabel` from
    `metrics.limit`, `Key spent (30d)` on `byokLabel` from `metrics.cost`, and
    `Key remaining (30d)` on `requestsLabel` from `metrics.remaining`, keeps the
    Codex/Copilot `Remaining credits` gate untouched with its legacy anchor
    comment, and keeps the `byokLabel` hide path for rows without values.
    @return {None} Function return value.
    @satisfies REQ-269
    @satisfies REQ-270
    @satisfies TST-120
    """
    source = EXTENSION_PATH.read_text(encoding="utf-8")
    assert (  # nosec B101
        "`Key limit (30d): ${_boldWhiteMarkup(keyLimitText)}`"
    ) in source
    assert (  # nosec B101
        "`Key spent (30d): ${_boldWhiteMarkup(keySpentText)}`"
    ) in source
    assert (  # nosec B101
        "`Key remaining (30d): ${_boldWhiteMarkup(keyRemainingText)}`"
    ) in source
    assert "(providerName === 'codex' || providerName === 'copilot') &&" in source  # nosec B101
    assert (  # nosec B101
        "// Legacy source-pattern anchor: Remaining credits: "
        "<b>${metrics.remaining.toFixed(1)}</b>/${metrics.limit.toFixed(1)}"
    ) in source
    assert "card.byokLabel.hide();" in source  # nosec B101


def test_openrouter_account_rows_render_on_tokens_label() -> None:
    """
    @brief Verify OpenRouter card renders the Account rows on a multi-line tokensLabel.
    @details Asserts the card gates the account rows on `raw.openrouter_credits`
    and finite `metrics.total_cost`, combines `Account remaining credit`,
    `Account usage (all-time)`, and `Account spent (all-time)` into one
    multi-line `tokensLabel`, and keeps the FAIL-path `tokensLabel` hide so the
    rows stay hidden on failed states.
    @return {None} Function return value.
    @satisfies REQ-273
    @satisfies REQ-274
    @satisfies REQ-276
    @satisfies REQ-277
    @satisfies TST-122
    @satisfies TST-123
    """
    source = EXTENSION_PATH.read_text(encoding="utf-8")
    assert "const openrouterCredits = (" in source  # nosec B101
    assert "raw.openrouter_credits" in source  # nosec B101
    assert (  # nosec B101
        "`Account remaining credit: ${_boldWhiteMarkup(accountRemainingText)}`"
    ) in source
    assert (  # nosec B101
        "`Account usage (all-time): ${_boldWhiteMarkup(accountUsageText)}`"
    ) in source
    assert (  # nosec B101
        "`Account spent (all-time): ${_boldWhiteMarkup(accountSpentText)}`"
    ) in source
    assert "card.tokensLabel.clutter_text.set_markup(accountRows.join('\\n'))" in source  # nosec B101
    assert (  # nosec B101
        "card.tokensLabel.text = '';\n                card.tokensLabel.hide();"
    ) in source


def test_agy_quota_bar_labels_render_without_fixed_width_clipping() -> None:
    """
    @brief Verify AGY quota-bar labels are not clipped by a fixed label width.
    @details Reproduces the defect where the stored AGY quota labels
    ("Gemini Models Usage:   5h", "Gemini Models Usage:   7d",
    "Claude and GPT models: 5h", "Claude and GPT models: 7d") render clipped
    inside provider cards because the quota-bar label style class declares a
    fixed CSS allocation width sized for short window tokens. Requires the
    `.aibar-window-label` rule to keep the `min-width` alignment floor used by
    the short `5h`/`7d`/`1w`/`1m` tokens while declaring no fixed `width`
    declaration, so the label actor expands to its natural text width and the
    verbatim stored label text stays fully visible, and requires the AGY card
    branch to keep applying the stored label text verbatim.
    @return {None} Function return value.
    @satisfies REQ-168
    """
    stylesheet_source = STYLESHEET_PATH.read_text(encoding="utf-8")
    label_rule = re.search(r"\.aibar-window-label\s*\{[^}]*\}", stylesheet_source)
    assert label_rule is not None  # nosec B101
    rule_text = label_rule.group(0)
    assert "min-width: 34px;" in rule_text  # nosec B101
    assert (
        re.search(r"(?<![-\w])width:\s*\d+px\s*;", rule_text) is None
    )  # nosec B101

    source = EXTENSION_PATH.read_text(encoding="utf-8")
    assert "bar.label.set_text(quotaLabel);" in source  # nosec B101

