"""
@file
@brief GeminiAI cross-surface integration source assertions.
@details Verifies GeminiAI registration across CLI, setup/config, GNOME extension,
and uv-based dependency manifests.
@satisfies REQ-054
@satisfies REQ-059
@satisfies REQ-060
@satisfies REQ-061
@satisfies REQ-062
"""

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
CLI_PATH = PROJECT_ROOT / "src" / "aibar" / "aibar" / "cli.py"
CONFIG_PATH = PROJECT_ROOT / "src" / "aibar" / "aibar" / "config.py"
EXTENSION_PATH = (
    PROJECT_ROOT
    / "src"
    / "aibar"
    / "aibar"
    / "gnome-extension"
    / "aibar@aibar.panel"
    / "extension.js"
)
PYPROJECT_PATH = PROJECT_ROOT / "pyproject.toml"
UV_LOCK_PATH = PROJECT_ROOT / "uv.lock"


def test_cli_registers_geminiai_provider_and_login_paths() -> None:
    """
    @brief Verify CLI source registers GeminiAI provider for show/setup/login.
    """
    source = CLI_PATH.read_text(encoding="utf-8")
    assert "ProviderName.GEMINIAI: GeminiAIProvider()," in source  # nosec B101
    assert "geminiai service-account source" in source  # nosec B101
    assert "billing_data" in source  # nosec B101
    assert 'click.Choice(["skip", "file", "paste"])' in source  # nosec B101
    assert "p != ProviderName.AGY" in source  # nosec B101
    assert 'help="Provider to query (agy, openai, openrouter, copilot, codex, geminiai, zai, deepseek, all)"' in source  # nosec B101
    assert 'help="Provider to login to (copilot, geminiai)"' in source  # nosec B101
    assert "_login_geminiai()" in source  # nosec B101
    assert 'if provider_name == ProviderName.GEMINIAI:' in source  # nosec B101
    assert 'return "GEMINIAI"' in source  # nosec B101


def test_config_includes_geminiai_runtime_surfaces() -> None:
    """
    @brief Verify config/runtime source includes GeminiAI surfaces.
    """
    config_source = CONFIG_PATH.read_text(encoding="utf-8")

    assert 'GEMINIAI_OAUTH_ACCESS_TOKEN' not in config_source  # nosec B101
    assert '"name": "GeminiAI"' in config_source  # nosec B101
    assert '"description": "Google Gemini API usage via service account"' in config_source  # nosec B101
    assert "geminiai_project_id: str | None = Field(default=None)" in config_source  # nosec B101
    assert "billing_data: str = Field(default=DEFAULT_BILLING_DATASET, min_length=1)" in config_source  # nosec B101


def test_extension_and_dependencies_include_geminiai_support() -> None:
    """
    @brief Verify GNOME extension and Python dependencies include GeminiAI support.
    """
    extension_source = EXTENSION_PATH.read_text(encoding="utf-8")
    pyproject_source = PYPROJECT_PATH.read_text(encoding="utf-8")
    uv_lock_source = UV_LOCK_PATH.read_text(encoding="utf-8")

    assert "this._providerOrder = ['agy', 'openrouter', 'copilot', 'codex', 'openai', 'geminiai', 'zai', 'deepseek'];" in extension_source  # nosec B101
    assert "geminiai: 'GEMINIAI'" in extension_source  # nosec B101
    assert "google-api-python-client" in pyproject_source  # nosec B101
    assert "google-cloud-bigquery" in pyproject_source  # nosec B101
    assert "google-auth-httplib2" in pyproject_source  # nosec B101
    assert "google-auth-oauthlib" not in pyproject_source  # nosec B101
    assert 'name = "google-api-python-client"' in uv_lock_source  # nosec B101
    assert 'name = "google-cloud-bigquery"' in uv_lock_source  # nosec B101
    assert 'name = "google-auth-httplib2"' in uv_lock_source  # nosec B101
    assert 'name = "google-auth-oauthlib"' not in uv_lock_source  # nosec B101
