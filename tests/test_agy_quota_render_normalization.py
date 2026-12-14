"""@file Reproducer tests for legacy AGY cache payload rendering.

@details Covers the defect where `aibar show` rendered cached
`raw.agy_quotas` records carrying legacy labels (`G 7d`, `CG 5h`, ...)
and the legacy weekly-before-five-hour order instead of the canonical
window-paired REQ-278 render order and the REQ-159/REQ-160 model-family labels.
@satisfies TST-064
"""
import re
from pathlib import Path

from aibar.cli import _build_agy_quota_lines
from aibar.providers.agy import AntigravityProvider
from aibar.providers.base import (
    ProviderName,
    ProviderResult,
    UsageMetrics,
    WindowPeriod,
)

EXTENSION_PATH = (
    Path(__file__).resolve().parent.parent
    / "src"
    / "aibar"
    / "aibar"
    / "gnome-extension"
    / "aibar@aibar.panel"
    / "extension.js"
)

_ANSI_PATTERN = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")

_LEGACY_QUOTAS = [
    {
        "quota_key": "gemini_weekly",
        "label": "G 7d",
        "remaining_percent": 25.0,
        "percentage": 75.0,
    },
    {
        "quota_key": "gemini_five_hour",
        "label": "G 5h",
        "remaining_percent": 100.0,
        "percentage": 0.0,
    },
    {
        "quota_key": "claude_gpt_weekly",
        "label": "CG 7d",
        "remaining_percent": 50.0,
        "percentage": 50.0,
    },
    {
        "quota_key": "claude_gpt_five_hour",
        "label": "CG 5h",
        "remaining_percent": 100.0,
        "percentage": 0.0,
    },
]


def _build_legacy_result() -> ProviderResult:
    """@brief Build one AGY result carrying a legacy cached quota payload.

    @details Mirrors the `raw.agy_quotas` array persisted by provider
    versions before the model-family label format: legacy labels with the
    weekly window stored before the five-hour window.
    @return {ProviderResult} AGY result with legacy quota records.
    """
    return ProviderResult(
        provider=ProviderName.AGY,
        window=WindowPeriod.DAY_30,
        metrics=UsageMetrics(),
        raw={"agy_quotas": _LEGACY_QUOTAS},
    )


def test_legacy_cache_payload_renders_canonical_order_and_labels() -> None:
    """@brief Verify CLI rendering reconciles legacy cached AGY payloads.

    @details `_build_agy_quota_lines` must emit the window-paired REQ-278
    render order (Gemini Models 5h, Claude and GPT models 5h, Gemini Models
    7d, Claude and GPT models 7d) with REQ-159/REQ-160 model-family labels,
    preserving each record's cached used percentage, regardless of the
    label/order state persisted by older provider versions.
    @satisfies REQ-278, TST-064
    """
    lines = [
        _ANSI_PATTERN.sub("", line)
        for line in _build_agy_quota_lines(_build_legacy_result())
    ]
    assert len(lines) == 4  # nosec B101
    assert lines[0].startswith("Gemini Models Usage:   5h ")  # nosec B101
    assert lines[0].endswith(" 0.0%")  # nosec B101
    assert lines[1].startswith("Claude and GPT models: 5h ")  # nosec B101
    assert lines[1].endswith(" 0.0%")  # nosec B101
    assert lines[2].startswith("Gemini Models Usage:   7d ")  # nosec B101
    assert lines[2].endswith(" 75.0%")  # nosec B101
    assert lines[3].startswith("Claude and GPT models: 7d ")  # nosec B101
    assert lines[3].endswith(" 50.0%")  # nosec B101


def test_canonicalize_quota_records_reconciles_legacy_payloads() -> None:
    """@brief Verify the provider reconciler maps legacy records by identity.

    @details `AntigravityProvider.canonicalize_quota_records` must resolve
    each legacy record to its canonical `quota_key` (field first, then the
    retired `G`/`CG` label aliases), rewrite the label to the REQ-159/REQ-160
    model-family label, sort records into the window-paired REQ-278 order, keep the
    cached percentage values, and stay idempotent on canonical input.
    @satisfies REQ-278
    """
    canonical = AntigravityProvider.canonicalize_quota_records(_LEGACY_QUOTAS)
    assert [record["quota_key"] for record in canonical] == [  # nosec B101
        "gemini_five_hour",
        "claude_gpt_five_hour",
        "gemini_weekly",
        "claude_gpt_weekly",
    ]
    assert [record["label"] for record in canonical] == [  # nosec B101
        "Gemini Models Usage:   5h",
        "Claude and GPT models: 5h",
        "Gemini Models Usage:   7d",
        "Claude and GPT models: 7d",
    ]
    assert canonical[2]["percentage"] == 75.0  # nosec B101
    assert AntigravityProvider.canonicalize_quota_records(canonical) == canonical  # nosec B101


def test_gnome_extension_canonicalizes_agy_card_bars() -> None:
    """@brief Verify the GNOME card path canonicalizes AGY quota bars.

    @details Source-level assertions: the extension defines the module-level
    `canonicalizeAgyQuotas` reconciler with the legacy `G`/`CG` label alias
    table, and the AGY branch of `_populateProviderCard` feeds its per-quota
    bars through the reconciler in the window-paired order.
    @satisfies REQ-278
    """
    source = EXTENSION_PATH.read_text(encoding="utf-8")
    assert "function canonicalizeAgyQuotas(quotas)" in source  # nosec B101
    assert "const agyQuotas = canonicalizeAgyQuotas(raw.agy_quotas);" in source  # nosec B101
    assert "'G 5h': 'gemini_five_hour'" in source  # nosec B101
    assert "'CG 7d': 'claude_gpt_weekly'" in source  # nosec B101
    assert (  # nosec B101
        source.index("'Gemini Models Usage:   5h'")
        < source.index("'Claude and GPT models: 5h'")
        < source.index("'Gemini Models Usage:   7d'")
    )
