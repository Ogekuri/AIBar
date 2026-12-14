# Files Structure
```
.
└── src
    └── aibar
        └── aibar
            ├── __init__.py
            ├── __main__.py
            ├── cli.py
            ├── config.py
            ├── config_cli.py
            ├── gnome-extension
            │   └── aibar@aibar.panel
            │       └── extension.js
            └── providers
                ├── __init__.py
                ├── agy.py
                ├── base.py
                ├── codex.py
                ├── copilot.py
                ├── deepseek.py
                ├── geminiai.py
                ├── openai_usage.py
                ├── openrouter.py
                └── zai.py
```

# __init__.py | Python | 16L | 1 symbols | 0 imports | 8 comments
> Path: `src/aibar/aibar/__init__.py`
- @brief Package metadata for aibar.
- @details Exposes the package version for the multi-provider usage monitoring application.

## Definitions

- var `PROGRAM_NAME = "aibar"` (L16)
- @brief Program name of the aibar distribution.
- @details Single source of truth for the current program/project name
(`<program-name>`); all GitHub release-report and upgrade URLs are composed
from this constant, and no other repository literal is duplicated in URL
construction (PyPI project name: `aibar`; console script: `aibar`).
- @satisfies REQ-191
- @satisfies CTN-020
## Symbol Index
|Symbol|Kind|Vis|Lines|Sig|
|---|---|---|---|---|
|`PROGRAM_NAME`|var|pub|16||


---

# __main__.py | Python | 11L | 0 symbols | 1 imports | 1 comments
> Path: `src/aibar/aibar/__main__.py`
- @brief Module execution entry point for aibar.
- @details Delegates to aibar.cli:main to enable `python -m aibar` invocation.
- @satisfies REQ-024

## Imports
```
from aibar.cli import main
```


---

# cli.py | Python | 5894L | 150 symbols | 31 imports | 270 comments
> Path: `src/aibar/aibar/cli.py`
- @brief Command-line interface for aibar.
- @details Defines command parsing, provider dispatch, formatted output, setup helpers, login flows, and UI launch hooks.

## Imports
```
import asyncio
import email.utils
import json
import math
import os
import platform
import re
import shutil
import subprocess  # nosec B404
import sys
import textwrap
import time
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import NoReturn
from urllib import error as urllib_error
from urllib import request as urllib_request
import click
from click.core import ParameterSource
from pydantic import ValidationError
from aibar.config import (
from aibar.config_cli import (
from aibar.providers import (
from aibar.providers.base import (
from . import PROGRAM_NAME, __version__
from aibar.providers.agy import AntigravityProvider
from aibar.config import (
from aibar.providers.geminiai import GeminiAICredentialStore
from aibar.providers.copilot import CopilotProvider
```

## Definitions

### class `class RetrievalPipelineOutput` `@dataclass(frozen=True)` (L285-312)
- @brief Define shared provider-retrieval pipeline output.
- @details Encodes deterministic retrieval state produced by the shared cache-based pipeline used by `show` and Text UI refresh execution. The pipeline enforces force-flag handling, idle-time gating, conditional refresh into `cache.json`, and deterministic payload projection for rendering.
- @note `payload` contains cache JSON sections: `payload` and `status`.
- @note `results` contains validated ProviderResult objects keyed by provider id.
- @note `idle_time_by_provider` contains provider-keyed idle-time freshness state.
- @note `idle_active` indicates provider-scoped idle-time gating blocked at least one selected provider refresh.
- @note `cache_available` indicates `cache.json` was readable for this run.
- @satisfies REQ-009
- @satisfies REQ-039
- @satisfies REQ-042
- @satisfies REQ-043
- @satisfies REQ-044
- @satisfies REQ-045
- @satisfies REQ-046
- @satisfies REQ-047

### class `class StartupReleaseCheckResponse` `@dataclass(frozen=True)` (L316-338)
- @brief Represent one startup PyPI release-check execution result.
- @details Encodes normalized response state for startup preflight control-flow. `latest_version` is populated only on successful metadata retrieval. `status_code`, `error_message`, and `retry_after_seconds` carry normalized failure metadata used by 429 idle-time expansion and bright-red diagnostics.
- @note Immutable dataclass to keep preflight decisions deterministic.
- @note `raw_tag` carries the unmodified GitHub `tag_name` (leading `v` preserved) so `--upgrade --develop` can pin the uv install ref to the exact release tag; None for PyPI checks and failed GitHub checks.
- @satisfies REQ-070
- @satisfies REQ-073
- @satisfies REQ-074
- @satisfies REQ-075
- @satisfies REQ-189

### fn `def _startup_idle_state_path() -> Path` `priv` (L349-356)
- @brief Cache of the most recent startup PyPI release-check response.
- @brief Resolve startup update idle-state JSON path.
- @details Module-level mutable state written by `_run_startup_update_preflight`
after each online fetch so `_handle_version_option` reuses the forced
preflight result without issuing a duplicate PyPI HTTP request.
- @details Builds `~/.cache/aibar/check_version_idle-time.json` in user scope.
- @return {Path} Absolute path for startup idle-state persistence.
- @satisfies REQ-078
- @satisfies CTN-013

### fn `def _startup_human_timestamp(epoch_seconds: int) -> str` `priv` (L359-369)
- @brief Convert epoch seconds to UTC ISO-8601 timestamp text.
- @details Normalizes negative input to zero and emits timezone-aware UTC values so startup idle-state JSON remains machine-parseable and stable.
- @param epoch_seconds {int} Epoch timestamp in seconds.
- @return {str} UTC ISO-8601 timestamp string.
- @satisfies CTN-013

### fn `def _startup_parse_int(value: object, default: int = 0) -> int` `priv` (L372-387)
- @brief Parse integer-like values for startup idle-state normalization.
- @details Supports int, float, and numeric strings; invalid values return provided default. Parsed values are clamped to non-negative integers.
- @param value {object} Raw decoded value from JSON or headers.
- @param default {int} Fallback integer when parsing fails.
- @return {int} Non-negative parsed integer or fallback default.

### fn `def _load_startup_idle_state() -> dict[str, object] | None` `priv` (L390-407)
- @brief Load startup update idle-state JSON from disk.
- @details Reads `~/.cache/aibar/check_version_idle-time.json` and returns decoded JSON object when valid. Corrupt, missing, or unreadable files normalize to None.
- @return {dict[str, object] | None} Parsed idle-state mapping or None.
- @satisfies CTN-013

### fn `def _startup_idle_epochs(state: dict[str, object] | None) -> tuple[int, int]` `priv` (L410-429)
- @brief Extract normalized startup idle-state epoch timestamps.
- @details Reads `last_success_at_epoch` and `idle_until_epoch` from decoded state object and normalizes missing/invalid values to zero.
- @param state {dict[str, object] | None} Decoded startup idle-state mapping.
- @return {tuple[int, int]} Tuple `(last_success_epoch, idle_until_epoch)`.
- @satisfies CTN-013

### fn `def _save_startup_idle_state(last_success_epoch: int, idle_until_epoch: int) -> None` `priv` (L432-460)
- @brief Persist startup update idle-state JSON.
- @details Writes epoch and UTC human-readable values for last successful startup release check and idle-disable-until timestamp to `~/.cache/aibar/check_version_idle-time.json`.
- @param last_success_epoch {int} Last successful startup check epoch.
- @param idle_until_epoch {int} Startup idle gate expiry epoch.
- @return {None} Function return value.
- @throws {OSError} Propagates filesystem write failures.
- @satisfies CTN-013
- @satisfies REQ-072

### fn `def _cleanup_startup_idle_state_artifacts() -> int` `priv` (L463-486)
- @brief Remove startup update idle-state artifacts for Linux uninstall.
- @details Deletes `~/.cache/aibar/check_version_idle-time.json` when present, then removes `~/.cache/aibar/` recursively when present. Emits bright-red diagnostics and returns non-zero on filesystem failures.
- @return {int} Zero on success; one when cleanup fails.
- @satisfies REQ-077

### fn `def _emit_startup_preflight_message(message: str, color_code: str, err: bool = False) -> None` `priv` (L489-503)
- @brief Emit colorized startup preflight diagnostics.
- @details Wraps message text with ANSI bright color escape sequences so update availability notices and failures are visually distinct in terminal output.
- @param message {str} Rendered diagnostic message text.
- @param color_code {str} ANSI SGR color escape prefix.
- @param err {bool} When true, write to stderr stream.
- @return {None} Function return value.
- @satisfies REQ-073
- @satisfies REQ-074

### fn `def _parse_retry_after_header(retry_after_raw: str | None) -> int` `priv` (L506-528)
- @brief Parse HTTP Retry-After header to delay seconds.
- @details Supports integer-second values and HTTP-date formats. Date values are converted to seconds relative to current UTC time and clamped to zero.
- @param retry_after_raw {str | None} Retry-After header value.
- @return {int} Non-negative delay seconds.
- @satisfies REQ-075

### fn `def _normalize_release_version(raw_version: object) -> str | None` `priv` (L531-545)
- @brief Normalize release version text extracted from PyPI JSON API payload.
- @details Accepts string-like values, trims whitespace, and returns None for empty/invalid payload values.
- @param raw_version {object} Decoded `info.version` value from PyPI project JSON.
- @return {str | None} Normalized release version string.
- @satisfies REQ-073

### fn `def _normalize_github_release_tag(raw_tag: object) -> str | None` `priv` (L548-563)
- @brief Normalize GitHub release tag text for version reporting.
- @details Trims whitespace, strips one optional leading `v` prefix so tags such as `v0.54.0` normalize to `0.54.0`, and returns None for empty or non-string payload values. Complexity O(1); space O(1).
- @param raw_tag {object} Decoded `tag_name` value from GitHub release JSON.
- @return {str | None} Normalized release version string.
- @satisfies CTN-020

### fn `def _fetch_startup_latest_release() -> StartupReleaseCheckResponse` `priv` (L566-627)
- @brief Fetch latest PyPI release metadata for startup preflight.
- @details Executes one HTTP request to the canonical PyPI JSON API endpoint `https://pypi.org/pypi/aibar/json` with hardcoded timeout. Success returns the normalized latest version parsed from the `info.version` field. Failures return status/error metadata and parsed retry-after delay.
- @return {StartupReleaseCheckResponse} Normalized startup release-check result.
- @satisfies CTN-011
- @satisfies CTN-012
- @satisfies REQ-073
- @satisfies REQ-074
- @satisfies REQ-075

### fn `def _fetch_github_latest_release() -> StartupReleaseCheckResponse` `priv` (L630-698)
- @brief Fetch latest GitHub release metadata for version reporting.
- @details Executes one HTTP request to the GitHub releases API endpoint `https://api.github.com/repos/Ogekuri/{PROGRAM_NAME}/releases/latest` (program-name composed, REQ-191) with the hardcoded startup timeout. Success returns the normalized latest release tag parsed from the `tag_name` field plus the unmodified `tag_name` in `raw_tag` so `--upgrade --develop` can pin the uv install ref (REQ-189). Failures return status/error metadata with `raw_tag=None` so callers render an explicit unavailable label and skip tag-pinned upgrades (REQ-190).
- @return {StartupReleaseCheckResponse} Normalized GitHub release-check result.
- @satisfies CTN-020
- @satisfies REQ-078
- @satisfies REQ-189
- @satisfies REQ-192

### fn `def _parse_version_triplet(version_text: str) -> tuple[int, int, int] | None` `priv` (L701-717)
- @brief Parse semantic version tuple from version text.
- @details Accepts optional `v` prefix and optional suffix metadata. Returns first `major.minor.patch` triplet or None when parsing fails.
- @param version_text {str} Raw version string.
- @return {tuple[int, int, int] | None} Parsed semantic version tuple.
- @satisfies REQ-073

### fn `def _is_newer_release(installed_version: str, latest_version: str) -> bool` `priv` (L720-734)
- @brief Compare installed and latest release semantic versions.
- @details Uses normalized `major.minor.patch` tuples. Invalid version formats disable upgrade notice emission to avoid false positives.
- @param installed_version {str} Installed program version text.
- @param latest_version {str} Latest release version text.
- @return {bool} True when latest release is newer than installed version.
- @satisfies REQ-073

### fn `def _run_startup_update_preflight() -> None` `priv` (L737-821)
- @brief Execute startup update-check preflight with optional idle-time bypass.
- @details Evaluates startup idle-state file; skips HTTP calls while idle is active; performs latest-release fetch when idle expires or file is missing; prints bright-green update notice for newer releases; prints bright-red error diagnostics on failures; updates idle-state after success and HTTP 429.
- @return {None} Function return value.
- @satisfies CTN-013
- @satisfies CTN-014
- @satisfies REQ-070
- @satisfies REQ-071
- @satisfies REQ-072
- @satisfies REQ-073
- @satisfies REQ-074
- @satisfies REQ-075
- @satisfies REQ-112
- @satisfies REQ-078

### fn `def _startup_force_ignore_idle_from_args(args: Sequence[str] | None) -> bool` `priv` (L824-842)
- @brief Detect whether startup preflight must bypass idle gating from argv.
- @details Returns true when invocation arguments contain `--version` or `--ver`, forcing one online startup release check regardless of persisted startup idle-time file state.
- @param args {Sequence[str] | None} CLI argv sequence excluding executable name when provided by Click group main.
- @return {bool} True when startup preflight must bypass idle-time gating.
- @satisfies REQ-071
- @satisfies REQ-078
- @satisfies REQ-188

### fn `def _github_upgrade_requested_from_args(args: Sequence[str] | None) -> bool` `priv` (L845-861)
- @brief Detect whether `--upgrade` must use the GitHub package source.
- @details Returns true when invocation arguments contain the literal token `--develop` or its equivalent alias `--dev`, independent of ordering relative to the eager `--upgrade` callback execution. Complexity O(A) over argv tokens A; space O(A).
- @param args {Sequence[str] | None} CLI argv sequence; `None` uses `sys.argv[1:]`.
- @return {bool} True when the GitHub package source is requested.
- @satisfies REQ-176

### fn `def _upgrade_force_requested_from_args(args: Sequence[str] | None) -> bool` `priv` (L864-880)
- @brief Detect whether `--upgrade` must force full download and reinstallation.
- @details Returns true when invocation arguments contain the literal token `--force`, independent of ordering relative to the eager `--upgrade` callback execution. Consumed only by `_resolve_upgrade_lifecycle_command` during `--upgrade` handling, so the token has no effect on invocations without `--upgrade` (REQ-196). Complexity O(A) over argv tokens A; space O(A).
- @param args {Sequence[str] | None} CLI argv sequence; `None` uses `sys.argv[1:]`.
- @return {bool} True when the forced upgrade mode is requested.
- @satisfies REQ-196

### fn `def _insert_upgrade_force_options(command: list[str]) -> list[str]` `priv` (L883-904)
- @brief Insert forcing options into one upgrade lifecycle argv.
- @details Locates the uv `--force` token and inserts `_UPGRADE_FORCE_OPTIONS` (`--reinstall`, `--refresh`) immediately after it, yielding `uv tool install aibar --force --reinstall --refresh` for the PyPI source (REQ-197) and `uv tool install --force --reinstall --refresh git+<repo>@<tag_name>` for the GitHub source (REQ-198). Returns a new list; commands without a `--force` token are copied unchanged. Complexity O(C) over argv tokens C; space O(C).
- @param command {list[str]} Resolved upgrade lifecycle argv.
- @return {list[str]} Forced upgrade argv when the `--force` token exists; otherwise an unchanged copy.
- @satisfies REQ-196
- @satisfies REQ-197
- @satisfies REQ-198

### fn `def _resolve_github_upgrade_lifecycle_command() -> list[str] | None` `priv` (L907-942)
- @brief Build the GitHub upgrade argv pinned to the latest GitHub release tag.
- @details Fetches the latest GitHub release metadata from `https://api.github.com/repos/Ogekuri/{PROGRAM_NAME}/releases/latest` (program-name composed, REQ-191), reads the raw `tag_name`, and returns the base `uv tool install --force` argv completed with `git+https://github.com/Ogekuri/{PROGRAM_NAME}@<tag_name>` so `--upgrade --develop`/`--dev` always installs the most recently tagged release regardless of the branch carrying the tag (REQ-189). When `tag_name` is unavailable or unparsable, emits one bright-red diagnostic on stderr and returns None so the caller exits without executing any install command (REQ-190). Complexity O(1) beyond one HTTP request; space O(1).
- @return {list[str] | None} Tag-pinned GitHub upgrade argv, or None when the latest release tag is unresolved.
- @satisfies CTN-015
- @satisfies REQ-177
- @satisfies REQ-189
- @satisfies REQ-190

### fn `def _resolve_upgrade_lifecycle_command() -> list[str] | None` `priv` (L945-978)
- @brief Resolve the `--upgrade` lifecycle command source from argv.
- @details Returns a copy of the tag-pinned GitHub uv install command when argv contains `--develop` or `--dev`; otherwise returns a copy of the default PyPI install command. When argv contains `--force`, inserts the `_UPGRADE_FORCE_OPTIONS` forcing options (`--reinstall`, `--refresh`) after the command's `--force` token so the upgrade forces the full package download and reinstallation (REQ-196, REQ-197, REQ-198); standard-process invocations keep the exact CTN-015 command strings. Returns None when the GitHub source is requested but the latest GitHub release tag cannot be resolved (REQ-190). Complexity O(A) over argv tokens A; space O(1) beyond constants.
- @return {list[str] | None} Lifecycle command argv for `--upgrade`, or None when the GitHub release tag is unresolved.
- @satisfies CTN-015
- @satisfies REQ-076
- @satisfies REQ-176
- @satisfies REQ-177
- @satisfies REQ-189
- @satisfies REQ-190
- @satisfies REQ-196
- @satisfies REQ-197
- @satisfies REQ-198

### fn `def _resolve_lifecycle_subprocess_env() -> dict[str, str]` `priv` (L981-1007)
- @brief Build the lifecycle subprocess environment with uv cache bypass.
- @details Copies the current process environment and forces `UV_NO_CACHE=1` via `_LIFECYCLE_SUBPROCESS_FRESH_RESOLUTION_ENV` so the spawned uv lifecycle process never reads cached registry metadata or cached resolution data. The CTN-015 lifecycle argv `uv tool install aibar --force` carries only `--force`, which uv documents as "Force installation of the tool" without any cached-data refresh (`--refresh` is the documented refresh directive), so without this override a uv cache-hit built before the latest release publication resolves the stale release and reinstalls it, leaving `--upgrade` to finish with exit status 0 without upgrading. The argv stays unchanged so the standard-process lifecycle command strings of CTN-015 are preserved. Complexity O(E) over environment entries E; space O(E).
- @return {dict[str, str]} Subprocess environment copy carrying the `UV_NO_CACHE=1` override plus every inherited parent-process entry.
- @see _execute_lifecycle_subprocess
- @satisfies CTN-015
- @satisfies REQ-076
- @satisfies REQ-077

### fn `def _execute_lifecycle_subprocess(command: list[str]) -> int` `priv` (L1010-1040)
- @brief Execute lifecycle subprocess command for upgrade/uninstall options.
- @details Runs provided command via `subprocess.run` with the fresh-resolution environment from `_resolve_lifecycle_subprocess_env` (`UV_NO_CACHE=1`) and returns the subprocess exit code, so every lifecycle execution resolves against live registry metadata instead of cached resolution data while keeping the argv byte-identical to the CTN-015 lifecycle command strings. Command execution failures return non-zero status with red error.
- @param command {list[str]} Lifecycle command argv.
- @return {int} Subprocess exit code.
- @see _resolve_lifecycle_subprocess_env
- @satisfies CTN-015
- @satisfies REQ-076
- @satisfies REQ-077

### fn `def _resolve_installed_aibar_executable() -> str | None` `priv` (L1043-1062)
- @brief Resolve the freshly installed `aibar` console script from `PATH`.
- @details Executes `shutil.which(PROGRAM_NAME)` after the upgrade subprocess completes so the lookup observes the console script written by `uv tool install` (the same `PATH` entry that started the current process). An absent or blank resolution yields None so the caller can abort with a deterministic diagnostic instead of spawning an unknown executable.
- @return {str | None} Absolute console-script path, or None when unresolved.
- @note Complexity O(P) over `PATH` entries P; space O(1).
- @satisfies REQ-255
- @satisfies REQ-256

### fn `def _run_post_upgrade_gnome_install() -> int` `priv` (L1065-1091)
- @brief Execute `gnome-install` of the newly installed version.
- @details Resolves the freshly installed `aibar` console script through `_resolve_installed_aibar_executable` and spawns `[<aibar>, gnome-install]` through `_execute_lifecycle_subprocess` so the extension synchronize step runs the upgraded package. When the console script cannot be resolved, emits one bright-red stderr diagnostic and returns a non-zero status without spawning any subprocess.
- @return {int} Post-upgrade subprocess exit status, or `1` when the console script is unresolved.
- @satisfies REQ-254
- @satisfies REQ-255
- @satisfies REQ-256

### fn `def _is_linux_runtime() -> bool` `priv` (L1094-1104)
- @brief Determine whether lifecycle subprocess execution is allowed.
- @details Returns true only for Linux runtimes. Lifecycle subprocesses for `--upgrade` and `--uninstall` are Linux-only and must be skipped elsewhere.
- @return {bool} True when current runtime platform is Linux.
- @satisfies REQ-076
- @satisfies REQ-077
- @satisfies REQ-088

### fn `def _emit_non_linux_lifecycle_guidance(option_name: str, command: Sequence[str]) -> int` `priv` (L1107-1131)
- @brief Emit manual lifecycle command guidance for non-Linux platforms.
- @details Builds one deterministic warning message containing detected operating-system label and exact manual command text, then emits it through startup preflight styled diagnostics with stderr routing.
- @param option_name {str} Lifecycle option token (`--upgrade` or `--uninstall`).
- @param command {Sequence[str]} Lifecycle command argv to present as manual guidance.
- @return {int} Deterministic non-zero exit code indicating command was not executed.
- @satisfies CTN-015
- @satisfies REQ-088
- @satisfies REQ-089

### fn `def _handle_upgrade_option(ctx: click.Context, param: click.Parameter, value: bool) -> None` `priv` (L1134-1182)
- @brief Handle eager `--upgrade` lifecycle option callback.
- @details Resolves the upgrade command source (PyPI by default; tag-pinned GitHub when argv contains `--develop`/`--dev`; the resolved argv carries the `--reinstall --refresh` forcing options when argv also contains `--force`, REQ-197/REQ-198), executes the lifecycle subprocess on Linux, and exits with propagated subprocess code; on non-Linux emits manual command guidance for the resolved command and exits without subprocess execution. When the latest GitHub release tag cannot be resolved, exits non-zero with the bright-red diagnostic emitted by the resolver and without executing any install command (REQ-190). On Linux, a zero install exit status is followed by `gnome-install` of the newly installed version through `_run_post_upgrade_gnome_install`, whose exit status becomes the command exit status; a non-zero install status skips that step (REQ-254, REQ-255, REQ-256).
- @param ctx {click.Context} Active Click context.
- @param param {click.Parameter} Option metadata (unused).
- @param value {bool} Parsed `--upgrade` flag value.
- @return {None} Function return value.
- @satisfies CTN-015
- @satisfies REQ-076
- @satisfies REQ-177
- @satisfies REQ-088
- @satisfies REQ-089
- @satisfies REQ-189
- @satisfies REQ-190
- @satisfies REQ-254
- @satisfies REQ-255
- @satisfies REQ-256

### fn `def _handle_uninstall_option(ctx: click.Context, param: click.Parameter, value: bool) -> None` `priv` (L1185-1216)
- @brief Handle eager `--uninstall` lifecycle option callback.
- @details Executes required lifecycle subprocess on Linux, cleans startup idle-state artifacts under `~/.cache/aibar/`, and exits with propagated subprocess code unless cleanup fails after successful subprocess execution. On non-Linux emits manual command guidance and exits without subprocess execution.
- @param ctx {click.Context} Active Click context.
- @param param {click.Parameter} Option metadata (unused).
- @param value {bool} Parsed `--uninstall` flag value.
- @return {None} Function return value.
- @satisfies CTN-015
- @satisfies REQ-077
- @satisfies REQ-088
- @satisfies REQ-089

### fn `def _format_release_report_value(response: StartupReleaseCheckResponse, failure_prefix: str = "unavailable",) -> str` `priv` (L1219-1248)
- @brief Render one release-check response as version-report value text.
- @details Returns the normalized latest version on success; returns `<failure_prefix> (<reason>)` text when the check failed or metadata was absent, where `<reason>` is the fetch error message or the `release metadata unavailable` fallback. The default prefix preserves the PyPI report wording; the GitHub call site passes the `_GITHUB_REPORT_UNKNOWN_PREFIX` prefix so a failed releases/latest check (any HTTP error, including 404) renders the failure value `unknown (<reason>)` inside the aligned `Latest @ GitHub` report line (REQ-195). For GitHub responses the success value equals the raw tag minus its leading `v` prefix (`_normalize_github_release_tag`), so the reported version is exactly the release pinned by `--upgrade --develop`/`--dev` (REQ-193). Complexity O(1); space O(1).
- @param response {StartupReleaseCheckResponse} Release-check result to render.
- @param failure_prefix {str} Text prepended to the parenthesized failure reason.
- @return {str} Human-readable version-report value.
- @satisfies REQ-078
- @satisfies REQ-193
- @satisfies REQ-195

### fn `def _format_version_report_line(label: str, value: str) -> str` `priv` (L1251-1264)
- @brief Render one aligned label line of the `--version`/`--ver` report.
- @details Left-justifies the label inside the shared `_VERSION_REPORT_LABEL_WIDTH` field and appends `: <value>` so the three report lines (`Current Installed`, `Latest @ PyPI`, `Latest @ GitHub`) align their colon separator vertically. Complexity O(W) over rendered width W; space O(W).
- @param label {str} Report label text (`Current Installed`, `Latest @ PyPI`, or `Latest @ GitHub`).
- @param value {str} Version value rendered after the aligned colon separator.
- @return {str} One aligned report line `<label padded to 18> : <value>`.
- @satisfies REQ-199

### fn `def _emit_version_option_release_report() -> None` `priv` (L1267-1313)
- @brief Emit the aligned three-line `--version`/`--ver` release report.
- @details Reuses the cached startup PyPI release-check response when the forced preflight already fetched it (falling back to one direct fetch), executes exactly one fresh GitHub release fetch per invocation (never idle-gated, REQ-192) against the program-name releases/latest endpoint, and prints exactly three stdout lines with left-justified labels `Current Installed`, `Latest @ PyPI`, and `Latest @ GitHub` padded to one shared field width so all colons align (REQ-199): the installed package version, the latest PyPI release value, and the latest GitHub release value. The GitHub line reports the same release that `--upgrade --develop`/`--dev` installs (REQ-193). A failed GitHub releases/latest check (any HTTP error, including 404, normalized by `_fetch_github_latest_release` per REQ-194) renders the GitHub line with failure value `unknown (<reason>)` (REQ-195), where `<reason>` is the fetch failure message; the PyPI line renders failure value `unavailable (<reason>)`. Complexity O(1) beyond one HTTP request per repository.
- @return {None} Function return value.
- @satisfies CTN-011
- @satisfies CTN-020
- @satisfies REQ-078
- @satisfies REQ-192
- @satisfies REQ-193
- @satisfies REQ-195
- @satisfies REQ-199

### fn `def _handle_version_option(ctx: click.Context, param: click.Parameter, value: bool) -> None` `priv` (L1316-1335)
- @brief Handle eager `--version` and `--ver` option callback.
- @details Prints the aligned three-line release report (installed version, latest PyPI release, latest GitHub release) to stdout and exits before command dispatch when either version flag is present.
- @param ctx {click.Context} Active Click context.
- @param param {click.Parameter} Option metadata (unused).
- @param value {bool} Parsed version-option flag value.
- @return {None} Function return value.
- @satisfies REQ-078
- @satisfies REQ-188

### fn `def _update_runtime_logging_flags(*, log_enabled: bool | None = None, debug_enabled: bool | None = None,) -> None` `priv` (L1338-1368)
- @brief Persist runtime logging-flag updates into runtime config.
- @details Loads current `RuntimeConfig`, applies provided logging-flag overrides, writes updated config to disk, and emits one configuration log entry when execution logging is enabled after update.
- @param log_enabled {bool | None} Optional replacement for `log_enabled`.
- @param debug_enabled {bool | None} Optional replacement for `debug_enabled`.
- @return {None} Function return value.
- @satisfies REQ-107
- @satisfies REQ-109
- @satisfies REQ-110

### fn `def _handle_enable_log_option(ctx: click.Context, param: click.Parameter, value: bool) -> None` `priv` (L1371-1389)
- @brief Enable runtime execution logging via eager CLI option.
- @details Sets `RuntimeConfig.log_enabled` to true without mutating `RuntimeConfig.debug_enabled`, then exits before command dispatch.
- @param ctx {click.Context} Active Click context.
- @param param {click.Parameter} Option metadata (unused).
- @param value {bool} Parsed `--enable-log` flag value.
- @return {None} Function return value.
- @satisfies REQ-107
- @satisfies REQ-109

### fn `def _handle_disable_log_option(ctx: click.Context, param: click.Parameter, value: bool) -> None` `priv` (L1392-1410)
- @brief Disable runtime execution logging via eager CLI option.
- @details Sets `RuntimeConfig.log_enabled` to false without mutating `RuntimeConfig.debug_enabled`, then exits before command dispatch.
- @param ctx {click.Context} Active Click context.
- @param param {click.Parameter} Option metadata (unused).
- @param value {bool} Parsed `--disable-log` flag value.
- @return {None} Function return value.
- @satisfies REQ-107
- @satisfies REQ-109

### fn `def _handle_enable_debug_option(ctx: click.Context, param: click.Parameter, value: bool) -> None` `priv` (L1413-1431)
- @brief Enable runtime API debug logging via eager CLI option.
- @details Sets `RuntimeConfig.debug_enabled` to true without mutating `RuntimeConfig.log_enabled`, then exits before command dispatch.
- @param ctx {click.Context} Active Click context.
- @param param {click.Parameter} Option metadata (unused).
- @param value {bool} Parsed `--enable-debug` flag value.
- @return {None} Function return value.
- @satisfies REQ-107
- @satisfies REQ-110

### fn `def _handle_disable_debug_option(ctx: click.Context, param: click.Parameter, value: bool) -> None` `priv` (L1434-1452)
- @brief Disable runtime API debug logging via eager CLI option.
- @details Sets `RuntimeConfig.debug_enabled` to false without mutating `RuntimeConfig.log_enabled`, then exits before command dispatch.
- @param ctx {click.Context} Active Click context.
- @param param {click.Parameter} Option metadata (unused).
- @param value {bool} Parsed `--disable-debug` flag value.
- @return {None} Function return value.
- @satisfies REQ-107
- @satisfies REQ-110

### fn `def _handle_configuration_print_option(ctx: click.Context, param: click.Parameter, value: str | None) -> None` `priv` (L1455-1473)
- @brief Render the configuration tree through `--print` and exit.
- @details Delegates to the shared configuration CLI subsystem for the whole tree when no path follows the option, or for one canonical path subtree.
- @param ctx {click.Context} Active Click context.
- @param param {click.Parameter} Option metadata (unused).
- @param value {str | None} Optional canonical path selector.
- @return {None} Function return value.
- @satisfies REQ-200
- @satisfies REQ-217
- @satisfies REQ-223

### fn `def _handle_configuration_info_option(ctx: click.Context, param: click.Parameter, value: str | None) -> None` `priv` (L1476-1494)
- @brief Render configuration schema documentation through `--info` and exit.
- @details Uses the same renderer as `--print` with the documentation detail formatter, for the whole schema or one canonical path.
- @param ctx {click.Context} Active Click context.
- @param param {click.Parameter} Option metadata (unused).
- @param value {str | None} Optional canonical path selector.
- @return {None} Function return value.
- @satisfies REQ-200
- @satisfies REQ-222
- @satisfies REQ-223

### fn `def _handle_configuration_print_raw_option(ctx: click.Context, param: click.Parameter, value: bool) -> None` `priv` (L1497-1514)
- @brief Emit the raw configuration file bytes through `--print-raw` and exit.
- @param ctx {click.Context} Active Click context.
- @param param {click.Parameter} Option metadata (unused).
- @param value {bool} Parsed `--print-raw` flag value.
- @return {None} Function return value.
- @satisfies REQ-200
- @satisfies REQ-216

### fn `def _handle_configuration_get_option(ctx: click.Context, param: click.Parameter, value: str | None) -> None` `priv` (L1517-1532)
- @brief Emit one configuration value as JSON through `--get` and exit.
- @param ctx {click.Context} Active Click context.
- @param param {click.Parameter} Option metadata (unused).
- @param value {str | None} Canonical path text.
- @return {None} Function return value.
- @satisfies REQ-200
- @satisfies REQ-215

### fn `def _handle_configuration_set_option(ctx: click.Context, param: click.Parameter, value: tuple[str, str] | None,) -> None` `priv` (L1535-1554)
- @brief Apply one configuration mutation through `--set` and exit.
- @param ctx {click.Context} Active Click context.
- @param param {click.Parameter} Option metadata (unused).
- @param value {tuple[str, str] | None} Canonical path and raw value pair.
- @return {None} Function return value.
- @satisfies REQ-200
- @satisfies REQ-218
- @satisfies REQ-221

### fn `def _handle_configuration_unset_option(ctx: click.Context, param: click.Parameter, value: str | None) -> None` `priv` (L1557-1573)
- @brief Reset one configuration target through `--unset` and exit.
- @param ctx {click.Context} Active Click context.
- @param param {click.Parameter} Option metadata (unused).
- @param value {str | None} Canonical path text.
- @return {None} Function return value.
- @satisfies REQ-200
- @satisfies REQ-219
- @satisfies REQ-220

### class `class StartupPreflightGroup(click.Group)` : click.Group (L1576-1669)
- @brief Click group subclass that enforces startup preflight ordering and preserves epilog formatting.
- @details Executes startup update-check preflight before Click argument parsing and command dispatch. This guarantees preflight execution even when invocation later fails due to invalid arguments. Overrides epilog rendering to preserve multi-line example formatting without text wrapping.
- @satisfies REQ-070, REQ-068
- fn `def format_epilog(self, ctx: click.Context, formatter: click.HelpFormatter,) -> None` (L1586-1604)
  - @brief Click group subclass that enforces startup preflight ordering and preserves epilog formatting.
  - @brief Render epilog text preserving explicit line breaks.
  - @details Executes startup update-check preflight before Click argument
parsing and command dispatch. This guarantees preflight execution even when
invocation later fails due to invalid arguments. Overrides epilog rendering
to preserve multi-line example formatting without text wrapping.
  - @details Writes each epilog line verbatim to the help formatter, bypassing Click's default text-wrapping behavior that collapses multi-line examples into a single paragraph.
  - @param ctx {click.Context} Click invocation context.
  - @param formatter {click.HelpFormatter} Help output formatter instance.
  - @return {None} Function return value.
  - @satisfies REQ-070, REQ-068
  - @satisfies REQ-068
- fn `def main(self, args: Sequence[str] | None = None, prog_name: str | None = None, complete_var: str | None = None, standalone_mode: bool = True, windows_expand_args: bool = True, **extra: object,) -> NoReturn` (L1606-1669)
  - @brief Execute startup preflight before Click main dispatch.
  - @details Appends execution-start log entry, runs update-check preflight, delegates to Click parser/dispatcher, and appends execution-end outcome plus one trailing separator line when runtime logging is enabled. The preflight bypasses startup idle gating when invocation includes the eager `--version` or `--ver` option.
  - @param args {Sequence[str] | None} Optional argv sequence.
  - @param prog_name {str | None} Program display name override.
  - @param complete_var {str | None} Shell-completion environment variable.
  - @param standalone_mode {bool} Click standalone execution mode flag.
  - @param windows_expand_args {bool} Windows argument expansion flag.
  - @param extra {object} Additional keyword arguments forwarded to Click.
  - @return {NoReturn} Click main dispatcher return contract.
  - @satisfies REQ-070
  - @satisfies REQ-111
  - @satisfies REQ-113

### fn `def _normalize_utc(value: datetime) -> datetime` `priv` (L1672-1682)
- @brief Normalize datetime values to timezone-aware UTC instances.
- @details Ensures consistent timestamp arithmetic for idle-time persistence and refresh-delay computations when source datetimes are naive or non-UTC.
- @param value {datetime} Source datetime to normalize.
- @return {datetime} Timezone-aware UTC datetime.

### fn `def _format_local_datetime(value: datetime) -> str` `priv` (L1685-1695)
- @brief Format one datetime in local timezone with `%Y-%m-%d %H:%M`.
- @details Normalizes source datetime to UTC, projects it to runtime local timezone, and emits minute-precision text for CLI freshness labels.
- @param value {datetime} Source datetime to format.
- @return {str} Local timezone datetime string.
- @satisfies REQ-084

### fn `def _epoch_to_utc_datetime(epoch_seconds: int) -> datetime` `priv` (L1698-1704)
- @brief Convert epoch-seconds to timezone-aware UTC datetime.
- @param epoch_seconds {int} Epoch timestamp in seconds.
- @return {datetime} UTC datetime from epoch.

### fn `def _build_freshness_line(result: ProviderResult, freshness_state: IdleTimeState | None,) -> str` `priv` (L1707-1731)
- @brief Build `Updated/Next` freshness line for CLI panel rendering.
- @details Uses provider idle-time state when available (`last_success_timestamp`, `idle_until_timestamp`) and falls back to payload `updated_at` plus runtime interval fallback (`60s`) when idle-time state is unavailable.
- @param result {ProviderResult} Provider result carrying fallback `updated_at`.
- @param freshness_state {IdleTimeState | None} Provider idle-time state.
- @return {str} Deterministic `Updated: ..., Next: ...` label.
- @satisfies REQ-084

### fn `def _next_utc_month_boundary(reference_time: datetime | None = None) -> datetime` `priv` (L1734-1761)
- @brief Resolve the first UTC instant of the next calendar month.
- @details Normalizes an optional reference time to UTC, truncates it to the current month boundary, and returns the next month boundary. CLI OpenRouter rendering uses this helper to restore `Resets in:` output when the provider payload omits `metrics.reset_at` for its monthly quota surface. Time complexity O(1). Space complexity O(1).
- @param reference_time {datetime | None} Optional source datetime. `None` uses current UTC time.
- @return {datetime} First UTC instant of the next calendar month.
- @satisfies REQ-011
- @satisfies REQ-034

### fn `def _apply_api_call_delay(throttle_state: dict[str, float | int] | None) -> None` `priv` (L1764-1791)
- @brief Enforce minimum spacing between consecutive provider API calls.
- @details Uses monotonic clock values in `throttle_state` to sleep before a live API request when elapsed time is below configured delay.
- @param throttle_state {dict[str, float | int] | None} Mutable state containing `delay_milliseconds` and `last_call_started`.
- @return {None} Function return value.
- @satisfies REQ-040

### fn `def _coerce_retry_after_seconds(value: object) -> int | None` `priv` (L1794-1823)
- @brief Normalize retry-after metadata to positive integer seconds.
- @details Accepts integer/float/string payload values and converts them to normalized relative-delay seconds. When numeric values represent absolute epoch timestamps (seconds or milliseconds), converts them to `max(0, epoch-now)`. Non-numeric, invalid, and non-positive values return None.
- @param value {object} Retry-after candidate value.
- @return {int | None} Positive retry-after seconds or None when unavailable.
- @satisfies REQ-037
- @satisfies REQ-041

### fn `def _extract_retry_after_seconds(result: ProviderResult) -> int` `priv` (L1826-1844)
- @brief Extract normalized retry-after seconds from provider error payload.
- @details Reads `raw.retry_after_seconds` and clamps to non-negative integer seconds. When unavailable and payload marks `raw.retry_after_unavailable=true`, returns `RuntimeConfig.default_retry_after_seconds`. Invalid or missing values without fallback marker normalize to zero.
- @param result {ProviderResult} Provider result to inspect.
- @return {int} Non-negative retry-after delay in seconds.
- @satisfies REQ-041

### fn `def _classify_provider_failure_log_category(result: ProviderResult) -> str | None` `priv` (L1847-1866)
- @brief Classify provider failure category for runtime logging.
- @details Maps failed provider results to runtime-log categories used by logging requirement checks. Returns `rate_limit` when `raw.status_code` is `429`; returns `oauth` when error text contains OAuth-authentication markers.
- @param result {ProviderResult} Provider result candidate.
- @return {str | None} Failure category token or None when not log-targeted.
- @satisfies REQ-115

### fn `def _append_provider_failure_runtime_log(result: ProviderResult) -> None` `priv` (L1869-1904)
- @brief Append runtime-log row for OAuth and rate-limit provider failures.
- @details Emits non-debug runtime-log entries for provider failure categories `oauth` and `rate_limit` when logging is enabled. Includes `retry_after_seconds` plus extraction source when available; when unavailable, appends explicit `retry_after_unavailable=true` evidence payload.
- @param result {ProviderResult} Provider result to log.
- @return {None} Function return value.
- @satisfies REQ-115

### fn `def _extract_retry_after_for_failure_log(result: ProviderResult) -> tuple[int | None, str]` `priv` (L1907-1936)
- @brief Extract retry-after seconds and source path for failure runtime logs.
- @details Probes normalized and fallback raw payload fields in deterministic order: `raw.retry_after_seconds`, `raw.retry_after`, `raw.error.retry_after_seconds`, and `raw.error.retry_after`. Returns first positive parsed value.
- @param result {ProviderResult} Provider result to inspect.
- @return {tuple[int | None, str]} Tuple `(retry_after_seconds_or_none, source_key)`.
- @satisfies REQ-115

### fn `def _retry_after_probe_payload(raw_payload: dict[str, object]) -> dict[str, object]` `priv` (L1939-1960)
- @brief Build compact retry-after probe evidence for failure runtime logs.
- @details Serializes inspected retry-after fields and top-level key inventory so logs provide explicit evidence when retry-after extraction fails.
- @param raw_payload {dict[str, object]} Provider raw payload dictionary.
- @return {dict[str, object]} JSON-safe probe payload.
- @satisfies REQ-115

### fn `def _is_http_429_result(result: ProviderResult) -> bool` `priv` (L1963-1971)
- @brief Check whether result payload represents HTTP 429 rate limiting.
- @details Uses normalized raw payload marker `status_code == 429`.
- @param result {ProviderResult} Provider result to classify.
- @return {bool} True when result indicates HTTP 429.
- @satisfies REQ-041

### fn `def _serialize_results_payload(results: dict[str, ProviderResult],) -> dict[str, dict[str, object]]` `priv` (L1974-1989)
- @brief Serialize ProviderResult mapping to `show --json` payload schema.
- @details Converts each provider result to JSON-safe dict using Pydantic serialization with stable key structure.
- @param results {dict[str, ProviderResult]} Provider results keyed by provider id.
- @return {dict[str, dict[str, object]]} JSON payload suitable for CLI output and cache.
- @satisfies REQ-003
- @satisfies CTN-004

### fn `def _empty_cache_document() -> dict[str, object]` `priv` (L1992-2004)
- @brief Build empty cache document in canonical sectioned schema.
- @details Returns deterministic cache shape with top-level `payload` and `status` objects so downstream consumers can parse stable keys without null checks.
- @return {dict[str, object]} Empty cache document.
- @satisfies CTN-004
- @satisfies REQ-003

### fn `def _normalize_cache_document(cache_document: dict[str, object] | None,) -> dict[str, object]` `priv` (L2007-2028)
- @brief Normalize decoded cache payload to canonical sectioned schema.
- @details Accepts decoded cache document and enforces object-typed `payload` and `status` sections. Missing or invalid sections normalize to empty objects.
- @param cache_document {dict[str, object] | None} Decoded cache payload from disk.
- @return {dict[str, object]} Canonical cache document with `payload`/`status`.
- @satisfies CTN-004
- @satisfies REQ-003

### fn `def _cache_payload_section(cache_document: dict[str, object]) -> dict[str, object]` `priv` (L2031-2041)
- @brief Extract payload section from canonical cache document.
- @details Returns mutable provider-result mapping from normalized document.
- @param cache_document {dict[str, object]} Canonical cache document.
- @return {dict[str, object]} Provider payload section.

### fn `def _cache_status_section(cache_document: dict[str, object]) -> dict[str, object]` `priv` (L2044-2054)
- @brief Extract status section from canonical cache document.
- @details Returns mutable provider/window status mapping from normalized document.
- @param cache_document {dict[str, object]} Canonical cache document.
- @return {dict[str, object]} Provider/window status section.

### fn `def _serialize_attempt_status(result: ProviderResult) -> dict[str, object]` `priv` (L2057-2075)
- @brief Serialize one provider/window fetch attempt status for cache persistence.
- @details Converts ProviderResult error state to status object using `OK`/`FAIL`, preserving error text, update timestamp, and optional HTTP status code.
- @param result {ProviderResult} Provider result from current refresh attempt.
- @return {dict[str, object]} Attempt-status payload.
- @satisfies REQ-044

### fn `def _record_attempt_status(status_section: dict[str, object], result: ProviderResult,) -> None` `priv` (L2078-2097)
- @brief Persist one provider/window attempt status into cache status section.
- @details Upserts `status[provider][window]` with serialized attempt metadata and preserves statuses for untouched providers/windows.
- @param status_section {dict[str, object]} Mutable cache status section.
- @param result {ProviderResult} Provider result to encode.
- @return {None} Function return value.
- @satisfies REQ-044
- @satisfies REQ-046

### fn `def _get_window_attempt_status(status_section: dict[str, object], provider_key: str, window: WindowPeriod,) -> dict[str, object] | None` `priv` (L2100-2120)
- @brief Read provider/window attempt status from cache status section.
- @details Resolves nested `status[provider][window]` object and validates mapping shape before returning it to projection helpers.
- @param status_section {dict[str, object]} Cache status section.
- @param provider_key {str} Provider identifier.
- @param window {WindowPeriod} Window identifier.
- @return {dict[str, object] | None} Attempt status object or None.

### fn `def _overlay_cached_failure_status(provider_key: str, target_window: WindowPeriod, projected_result: ProviderResult, status_section: dict[str, object],) -> ProviderResult` `priv` (L2123-2175)
- @brief Overlay cached failure status onto projected result.
- @details Reads `status[provider][window]`; when status marks `FAIL` with a non-empty error string, returns a copy of projected result carrying the cached error and optional status code while preserving payload metrics.
- @param provider_key {str} Provider id in cache sections.
- @param target_window {WindowPeriod} Requested window used for status lookup.
- @param projected_result {ProviderResult} Cached payload result after projection.
- @param status_section {dict[str, object]} Cache status section.
- @return {ProviderResult} Result with overlaid cached error state when applicable.
- @satisfies REQ-085
- @satisfies REQ-060
- @satisfies REQ-061

### fn `def _filter_cached_payload(cache_document: dict[str, object], provider_filter: ProviderName | None, allowed_provider_keys: set[str] | None = None,) -> dict[str, object]` `priv` (L2178-2234)
- @brief Filter canonical cache document by provider selector and enable-state.
- @details Filters both cache sections (`payload`, `status`) so output contains only provider nodes allowed by `allowed_provider_keys` and the optional selected provider. Schema keys remain stable even when all providers are filtered out.
- @param cache_document {dict[str, object]} Canonical cache document.
- @param provider_filter {ProviderName | None} Optional provider selector.
- @param allowed_provider_keys {set[str] | None} Optional enabled-provider key set.
- @return {dict[str, object]} Filtered cache document with canonical sections.
- @satisfies REQ-126

### fn `def _filter_idle_time_by_provider(idle_time_by_provider: dict[str, IdleTimeState], provider_filter: ProviderName | None, allowed_provider_keys: set[str] | None = None,) -> dict[str, IdleTimeState]` `priv` (L2237-2270)
- @brief Filter provider-keyed idle-time map by selector and enable-state.
- @param idle_time_by_provider {dict[str, IdleTimeState]} Provider idle-time state map.
- @param provider_filter {ProviderName | None} Optional provider selector.
- @param allowed_provider_keys {set[str] | None} Optional enabled-provider key set.
- @return {dict[str, IdleTimeState]} Filtered provider idle-time map.
- @satisfies REQ-003
- @satisfies REQ-084
- @satisfies REQ-124
- @satisfies REQ-126

### fn `def _enabled_provider_keys(runtime_config: RuntimeConfig) -> set[str]` `priv` (L2273-2290)
- @brief Resolve enabled-provider key set from runtime configuration.
- @details Converts `resolve_enabled_providers(...)` mapping output into a set of enabled provider keys used by cache, idle-time, and render filtering. Time complexity O(P). Space complexity O(P), where P is provider count.
- @param runtime_config {RuntimeConfig} Runtime configuration carrying provider flags.
- @return {set[str]} Enabled provider keys.
- @satisfies CTN-017
- @satisfies REQ-123
- @satisfies REQ-124
- @satisfies REQ-126

### fn `def _serialize_enabled_providers(runtime_config: RuntimeConfig,) -> dict[str, bool]` `priv` (L2293-2307)
- @brief Serialize provider-enable flags for `show --json`.
- @details Returns normalized provider-keyed booleans for all known providers. Missing config keys normalize to `true` for backward compatibility.
- @param runtime_config {RuntimeConfig} Runtime configuration carrying provider flags.
- @return {dict[str, bool]} Provider-keyed enabled-state mapping.
- @satisfies CTN-017
- @satisfies REQ-126
- @satisfies REQ-127

### fn `def _serialize_idle_time_state(idle_time_by_provider: dict[str, IdleTimeState],) -> dict[str, dict[str, object]]` `priv` (L2310-2323)
- @brief Serialize provider-keyed idle-time state for `show --json`.
- @param idle_time_by_provider {dict[str, IdleTimeState]} Provider idle-time map.
- @return {dict[str, dict[str, object]]} JSON-safe provider idle-time section.
- @satisfies REQ-003
- @satisfies CTN-009

### fn `def _serialize_freshness_state(idle_time_by_provider: dict[str, IdleTimeState],) -> dict[str, dict[str, object]]` `priv` (L2326-2348)
- @brief Serialize provider-keyed freshness data for `show --json`.
- @details Projects idle-time timestamps into GNOME-aligned `freshness` entries and emits local-time `%Y-%m-%d %H:%M` strings for direct parity checks.
- @param idle_time_by_provider {dict[str, IdleTimeState]} Provider idle-time map.
- @return {dict[str, dict[str, object]]} JSON-safe provider freshness section.
- @satisfies REQ-003
- @satisfies REQ-084

### fn `def _fixed_effective_window(provider_name: ProviderName) -> WindowPeriod | None` `priv` (L2351-2363)
- @brief Resolve provider fixed effective window override for `show` surfaces.
- @details Returns `30d` for providers that ignore requested window arguments and must expose a canonical window in payload, text, and JSON output.
- @param provider_name {ProviderName} Provider enum key.
- @return {WindowPeriod | None} Fixed window override, or None when provider is variable-window.
- @satisfies REQ-010
- @satisfies REQ-011
- @satisfies REQ-012
- @satisfies REQ-097

### fn `def _serialize_extension_window_labels(enabled_provider_keys: set[str] | None = None,) -> dict[str, str]` `priv` (L2366-2387)
- @brief Serialize provider window labels for GNOME extension bar rendering.
- @details Exports provider-keyed fixed window labels from canonical fixed-window provider mapping for `show --json` `extension.window_labels`. When `enabled_provider_keys` is provided, disabled providers are omitted.
- @param enabled_provider_keys {set[str] | None} Optional enabled-provider key set.
- @return {dict[str, str]} Provider-keyed window label map.
- @satisfies REQ-003
- @satisfies REQ-017
- @satisfies REQ-126

### fn `def _project_cached_window(result: ProviderResult, target_window: WindowPeriod, providers: dict[ProviderName, BaseProvider],) -> ProviderResult` `priv` (L2390-2443)
- @brief Project cached raw payload to requested window without network I/O.
- @details Attempts provider-specific `_parse_response` projection when cached window differs from requested window; providers with fixed effective windows (`copilot`, `openrouter`, `openai`, `geminiai`, `zai`, `deepseek`) bypass projection and preserve canonical window values. Returns original result on projection failure or when parser is unavailable.
- @param result {ProviderResult} Cached normalized provider result.
- @param target_window {WindowPeriod} Requested CLI window.
- @param providers {dict[ProviderName, BaseProvider]} Provider registry.
- @return {ProviderResult} Result aligned to requested window when possible.
- @satisfies REQ-009
- @satisfies REQ-010
- @satisfies REQ-011
- @satisfies REQ-012
- @satisfies REQ-042
- @satisfies REQ-097

### fn `def _load_cached_results(cache_document: dict[str, object], provider_filter: ProviderName | None, target_window: WindowPeriod, providers: dict[ProviderName, BaseProvider],) -> dict[str, ProviderResult]` `priv` (L2446-2491)
- @brief Decode cached JSON payload into ProviderResult mapping.
- @details Validates cached payload entries using `ProviderResult` schema, applies provider filtering, and projects cached windows to requested window when possible. Invalid entries are skipped. GeminiAI cached FAIL status is overlaid from `status` section onto projected payload result for surface-level error rendering.
- @param cache_document {dict[str, object]} Canonical cache document loaded from disk.
- @param provider_filter {ProviderName | None} Optional provider selector.
- @param target_window {WindowPeriod} Requested CLI window for projection.
- @param providers {dict[ProviderName, BaseProvider]} Provider registry.
- @return {dict[str, ProviderResult]} Validated cached results keyed by provider id.
- @satisfies REQ-009
- @satisfies REQ-042
- @satisfies REQ-044
- @satisfies REQ-046
- @satisfies REQ-060

### fn `def _update_idle_time_after_refresh(fetched_results: list[ProviderResult], runtime_config: RuntimeConfig,) -> None` `priv` (L2494-2572)
- @brief Persist provider-scoped idle-time metadata after refresh completion.
- @details Computes per-provider idle-time state after refresh execution. Successful-only provider cycles schedule `idle_until = last_success_at + idle_delay_seconds`. Provider cycles containing failures schedule `idle_until = last_attempt_at + max(idle_delay_seconds, resolved_retry_after_seconds)`, where fallback resolution uses `RuntimeConfig.default_retry_after_seconds` when provider payload marks `retry_after_unavailable=true`.
- @param fetched_results {list[ProviderResult]} Live results produced by refresh calls.
- @param runtime_config {RuntimeConfig} Runtime delay configuration.
- @return {None} Function return value.
- @satisfies REQ-038
- @satisfies REQ-041

### fn `def _project_next_reset(resets_at_str: str, window: WindowPeriod) -> datetime | None` `priv` (L2575-2604)
- @brief Compute the next reset boundary after a stale resets_at timestamp.
- @details Advances `resets_at_str` by multiples of the window period until the result is strictly greater than current UTC time. Returns None if `resets_at_str` is unparseable or the window period is not in `_WINDOW_PERIOD_TIMEDELTA`.
- @param resets_at_str {str} ISO 8601 timestamp string of the last known reset boundary. May have a Z suffix (converted to +00:00) or an explicit timezone offset.
- @param window {WindowPeriod} Window period whose duration drives the projection step.
- @return {datetime | None} Projected future reset datetime in UTC, or None on parse error.
- @note Uses `math.ceil` to determine the minimum number of full cycles to advance.
- @satisfies REQ-002

### fn `def _apply_reset_projection(result: ProviderResult) -> ProviderResult` `priv` (L2607-2639)
- @brief Return a copy of `result` with `metrics.reset_at` set to the projected next reset boundary when it is currently None but the raw payload contains a parseable past `resets_at` string for the result's window.
- @details When a ProviderResult is obtained from stale disk cache (last-good path) or from a cross-window raw re-parse, `_parse_response` correctly sets `reset_at=None` for past timestamps. This function recovers the display information by projecting the next future reset boundary from the raw payload's `resets_at` field, ensuring the 'Resets in:' countdown is shown even when the cached timestamp has already elapsed. If `reset_at` is already non-None, or the raw payload has no parseable `resets_at` for the window, or projection fails, the original result is returned unchanged.
- @param result {ProviderResult} Candidate result whose reset_at may require projection.
- @return {ProviderResult} Original result unchanged if no projection is needed; otherwise a new ProviderResult with metrics.reset_at set to the projected datetime.
- @see _project_next_reset
- @satisfies REQ-002

### fn `def get_providers() -> dict[ProviderName, BaseProvider]` (L2642-2657)
- @brief Execute get providers.
- @details Applies get providers logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
- @return {dict[ProviderName, BaseProvider]} Function return value.

### fn `def parse_window(window: str) -> WindowPeriod` (L2660-2677)
- @brief Execute parse window.
- @details Applies parse window logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
- @param window {str} Input parameter `window`.
- @return {WindowPeriod} Function return value.
- @throws {Exception} Propagates explicit raised error states from internal validation or provider operations.

### fn `def parse_provider(provider: str) -> ProviderName | None` (L2680-2694)
- @brief Execute parse provider.
- @details Applies parse provider logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
- @param provider {str} Input parameter `provider`.
- @return {ProviderName | None} Function return value.
- @throws {Exception} Propagates explicit raised error states from internal validation or provider operations.

### fn `def _provider_result_debug_summary(result: ProviderResult) -> str` `priv` (L2697-2720)
- @brief Serialize provider result payload for debug log rows.
- @details Builds JSON summary including provider id, window id, error state, error text, and raw payload object using deterministic key ordering. Serialization failures fallback to minimal scalar diagnostics.
- @param result {ProviderResult} Provider result instance to summarize.
- @return {str} JSON debug summary string.
- @satisfies REQ-114

### fn `def _extract_error_json_payload_for_debug_log(result: ProviderResult) -> str | None` `priv` (L2723-2742)
- @brief Extract unmodified JSON error payload text for debug logging.
- @details Returns the original `raw["body"]` string only when provider result is an error and `raw["body"]` is a syntactically valid JSON text payload. Content is returned byte-for-byte without normalization or re-serialization.
- @param result {ProviderResult} Provider result instance to inspect.
- @return {str | None} Raw JSON payload text, or None when unavailable/non-JSON.
- @satisfies REQ-114

### fn `def _append_provider_debug_runtime_log(result: ProviderResult) -> None` `priv` (L2745-2768)
- @brief Append debug runtime-log rows for one provider fetch result.
- @details Emits canonical provider debug summary row and, for failed API calls with JSON error bodies, appends an additional row including the full unmodified JSON response payload exactly as received from the API.
- @param result {ProviderResult} Provider result to log.
- @return {None} Function return value.
- @satisfies REQ-114

### fn `def _fetch_result(provider: BaseProvider, window: WindowPeriod, throttle_state: dict[str, float | int] | None = None,) -> ProviderResult` `priv` (L2771-2821)
- @brief Execute one provider refresh call without legacy TTL cache reuse.
- @details Executes throttled provider fetch and returns normalized success/error results for the requested window.
- @param provider {BaseProvider} Provider instance to fetch from.
- @param window {WindowPeriod} Time window for the fetch.
- @param throttle_state {dict[str, float | int] | None} Mutable throttling state used to enforce inter-call spacing for live API requests.
- @return {ProviderResult} Refreshed provider result for requested window.
- @satisfies CTN-004
- @satisfies REQ-043
- @satisfies REQ-040
- @satisfies REQ-112
- @satisfies REQ-114
- @satisfies REQ-115

### fn `def _refresh_and_persist_cache_payload(providers: dict[ProviderName, BaseProvider], target_window: WindowPeriod, runtime_config: RuntimeConfig, cache_document: dict[str, object],) -> dict[str, object]` `priv` (L2824-2903)
- @brief Execute modular API calls, merge results into cache in memory, then persist.
- @details Executes provider fetches for configured providers only, records per-provider/window attempt status in memory, updates payload only for successful provider/window outcomes, computes new idle-time values using `idle_until = max(current_time + retry_after, current_time + idle_delay)` for errors, then writes updated `cache.json` and `idle-time.json` under lock in a single write. The `cache_document` parameter is the previously loaded cache content passed from `retrieve_results_via_cache_pipeline` to avoid redundant disk reads.
- @param providers {dict[ProviderName, BaseProvider]} Provider scope for refresh.
- @param target_window {WindowPeriod} Requested window for refresh execution.
- @param runtime_config {RuntimeConfig} Runtime throttling configuration.
- @param cache_document {dict[str, object]} Previously loaded canonical cache document.
- @return {dict[str, object]} Updated cache document after merge and persistence.
- @satisfies CTN-004
- @satisfies REQ-009
- @satisfies REQ-038
- @satisfies REQ-041
- @satisfies REQ-043
- @satisfies REQ-044
- @satisfies REQ-045
- @satisfies REQ-046
- @satisfies REQ-047
- @satisfies REQ-066
- @satisfies REQ-091
- @satisfies REQ-092
- @satisfies REQ-094

### fn `def retrieve_results_via_cache_pipeline(provider_filter: ProviderName | None, target_window: WindowPeriod, force_refresh: bool, providers: dict[ProviderName, BaseProvider], enabled_provider_keys: set[str] | None = None,) -> RetrievalPipelineOutput` (L2906-3097)
- @brief Execute shared cache-based retrieval pipeline for CLI `show`.
- @details Implements the canonical `show` process flow: (1) Evaluate idle-time per provider to determine refresh need. (2) If at least one provider has expired idle-time: execute modular API calls only for expired providers, collect results in memory, compute new idle-time values, write updated `cache.json` and `idle-time.json` under lock file. (3) Read `cache.json` under lock file (single read per execution). (4) Return decoded results for presentation. Performs at most one `load_cli_cache` disk read per execution when no refresh is needed, and at most one read (before refresh) plus one write when refresh occurs. After refresh, the in-memory cache document is used directly without a second read.
- @param provider_filter {ProviderName | None} Optional provider selector.
- @param target_window {WindowPeriod} Target window requested by caller.
- @param force_refresh {bool} Force-refresh flag for current execution.
- @param providers {dict[ProviderName, BaseProvider]} Provider registry.
- @param enabled_provider_keys {set[str] | None} Optional enabled-provider key set.
- @return {RetrievalPipelineOutput} Shared retrieval state and decoded results.
- @satisfies REQ-009
- @satisfies REQ-039
- @satisfies REQ-042
- @satisfies REQ-043
- @satisfies REQ-044
- @satisfies REQ-045
- @satisfies REQ-046
- @satisfies REQ-047
- @satisfies REQ-066
- @satisfies REQ-091
- @satisfies REQ-092
- @satisfies REQ-093
- @satisfies REQ-094
- @satisfies REQ-124
- @satisfies REQ-126

### fn `def _build_cached_dual_window_results(provider_name: ProviderName, result: ProviderResult, providers: dict[ProviderName, BaseProvider],) -> tuple[ProviderResult, ProviderResult] | None` `priv` (L3100-3131)
- @brief Build Codex dual-window display results from cached payload data.
- @details Attempts parser-based 5h/7d projection from cached raw payload when provider parser is available.
- @param provider_name {ProviderName} Provider associated with cached result.
- @param result {ProviderResult} Cached provider result.
- @param providers {dict[ProviderName, BaseProvider]} Provider registry.
- @return {tuple[ProviderResult, ProviderResult] | None} (5h, 7d) results when dual-window expansion succeeds; otherwise None.
- @satisfies REQ-002
- @satisfies REQ-036
- @satisfies REQ-043

### fn `def main(ctx: click.Context) -> None` `@click.pass_context` (L3301-3309)
- @brief Execute main.
- @details Applies main logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
- @return {None} Function return value.
- @satisfies REQ-068

### fn `def show(provider: str, window: str, output_json: bool, force_refresh: bool) -> None` (L3344-3555)
- @brief Execute `show` with idle-time cache gating and throttled provider refresh.
- @details Delegates provider retrieval to a shared cache-based pipeline that applies force handling, idle-time gating, conditional cache refresh, and deterministic readback from `cache.json` before rendering. When `--provider` targets `agy`, `copilot`, `openrouter`, `openai`, `geminiai`, `zai`, or `deepseek`, effective window is forced to `30d` regardless of `--window`.
- @param provider {str} CLI provider selector string.
- @param window {str} CLI window period string.
- @param output_json {bool} When True, emit JSON output instead of formatted text.
- @param force_refresh {bool} When True, bypass idle-time gate for this execution.
- @return {None} Function return value.
- @satisfies REQ-003
- @satisfies REQ-002
- @satisfies REQ-009
- @satisfies REQ-038
- @satisfies REQ-039
- @satisfies REQ-040
- @satisfies REQ-041
- @satisfies REQ-042
- @satisfies REQ-043
- @satisfies REQ-084
- @satisfies REQ-085
- @satisfies REQ-067
- @satisfies REQ-097
- @satisfies REQ-123
- @satisfies REQ-124
- @satisfies REQ-125
- @satisfies REQ-126

### fn `def _provider_display_name(provider_name: ProviderName) -> str` `priv` (L3558-3572)
- @brief Resolve human-facing provider title for terminal panel rendering.
- @details Maps machine-readable provider keys to display names aligned with CLI and GNOME extension output surfaces; applies uppercase `GEMINIAI` override for provider key `geminiai`.
- @param provider_name {ProviderName} Provider enum key.
- @return {str} Human-facing provider display name.
- @satisfies REQ-062

### fn `def _provider_panel_sort_key(provider_name: ProviderName) -> tuple[int, str]` `priv` (L3575-3588)
- @brief Build deterministic provider sort key for CLI `show` panel ordering.
- @details Applies canonical provider order `agy/openrouter/copilot/codex/openai/geminiai/zai/deepseek`; unknown providers are appended after known providers using lexical fallback.
- @param provider_name {ProviderName} Provider enum key.
- @return {tuple[int, str]} `(rank, provider_name.value)` sort key.
- @satisfies REQ-067
- @satisfies TST-030

### fn `def _ordered_rendered_panels(rendered_panels: list[tuple[ProviderName, str, list[str]]],) -> list[tuple[ProviderName, str, list[str]]]` `priv` (L3591-3605)
- @brief Order rendered CLI provider panels by canonical provider sequence.
- @details Sorts the already-filtered CLI render queue with `_provider_panel_sort_key(...)` so visible panels keep stable `agy/openrouter/copilot/codex/openai/geminiai/zai/deepseek` ordering regardless of which disabled providers were removed earlier. Time complexity O(P log P). Space complexity O(P).
- @param rendered_panels {list[tuple[ProviderName, str, list[str]]]} CLI render queue after provider filtering.
- @return {list[tuple[ProviderName, str, list[str]]]} New render queue in canonical provider order.
- @satisfies REQ-067
- @satisfies REQ-133

### fn `def _provider_panel_color_code(provider_name: ProviderName) -> str` `priv` (L3608-3615)
- @brief Resolve ANSI color code for one provider output surface.
- @param provider_name {ProviderName} Provider enum key.
- @return {str} ANSI foreground color code.
- @satisfies REQ-067

### fn `def _provider_supports_api_counters(provider_name: ProviderName) -> bool` `priv` (L3618-3631)
- @brief Determine whether provider panels always render API counter lines.
- @details Returns true for providers that expose requests/token counters in CLI and GNOME output surfaces, enforcing null-to-zero normalization. OpenRouter is excluded: its key API exposes no per-key request/token counters, so its `OK` blocks render the `Total cost:` row instead of `Requests`/`Tokens` rows (REQ-155).
- @param provider_name {ProviderName} Provider enum key.
- @return {bool} True when requests/tokens lines must render on OK state.
- @satisfies REQ-036
- @satisfies REQ-155

### fn `def _should_render_cli_progress_bar(provider_name: ProviderName) -> bool` `priv` (L3634-3656)
- @brief Determine whether one CLI usage row must include a progress bar.
- @details Returns true only for providers whose CLI `show` rows use the fixed-width bracketed progress-bar surface: `agy`, `openrouter`, `copilot`, `codex`, and `zai`. Returns false for `openai`, `geminiai`, and `deepseek`, which render text-only usage or balance rows. Time complexity O(1). Space complexity O(1).
- @param provider_name {ProviderName} Provider enum key.
- @return {bool} True when CLI usage rendering must include bar glyphs.
- @satisfies REQ-122
- @satisfies REQ-128
- @satisfies REQ-131
- @satisfies REQ-132
- @satisfies REQ-140
- @satisfies REQ-168

### fn `def _build_cli_usage_line(provider_name: ProviderName, window_label: str, percent: float) -> str` `priv` (L3659-3681)
- @brief Build one CLI usage row with provider-specific progress-bar policy.
- @details Uses `_should_render_cli_progress_bar(...)` to emit `Usage: <window> <progress_bar> <percent>%` for `agy`, `openrouter`, `copilot`, and `codex`. Returns `Usage: <window> <percent>%` for `openai/geminiai` so those providers omit progress-bar glyphs while preserving explicit window and percentage text. Time complexity O(W) when a progress bar is rendered and O(1) otherwise. Space complexity O(W) when a progress bar is rendered and O(1) otherwise.
- @param provider_name {ProviderName} Provider enum key.
- @param window_label {str} Effective usage-window label for rendered text.
- @param percent {float} Usage percentage value.
- @return {str} Rendered CLI usage row.
- @satisfies REQ-128
- @satisfies REQ-131
- @satisfies REQ-132

### fn `def _strip_ansi_sequences(value: str) -> str` `priv` (L3684-3693)
- @brief Remove ANSI SGR color escape sequences from terminal text.
- @details Strips `\x1b[...m` segments so panel width calculations can use visible glyph length instead of byte length with hidden control codes.
- @param value {str} Input string that may include ANSI color escapes.
- @return {str} String with ANSI SGR escapes removed.
- @satisfies REQ-067

### fn `def _visible_text_length(value: str) -> int` `priv` (L3696-3705)
- @brief Compute visible text length for terminal panel alignment.
- @details Calculates string length after ANSI SGR stripping to keep bordered-panel width deterministic for colored progress bar rows.
- @param value {str} Input string potentially containing ANSI escapes.
- @return {int} Visible glyph count used by panel width and padding logic.
- @satisfies REQ-067

### fn `def _ansi_ljust(value: str, width: int) -> str` `priv` (L3708-3718)
- @brief Left-pad ANSI-colored text to one visible width.
- @details Appends trailing spaces using visible-length semantics so rows that include ANSI escapes align with border columns exactly.
- @param value {str} Source text rendered inside one panel cell.
- @param width {int} Target visible width for the panel cell.
- @return {str} Padded terminal text preserving existing ANSI sequences.
- @satisfies REQ-067

### fn `def _ansi_rjust(value: str, width: int) -> str` `priv` (L3721-3731)
- @brief Right-pad ANSI-colored text to one visible width.
- @details Prefixes leading spaces using visible-length semantics so rows that include ANSI escapes align right to panel content width deterministically.
- @param value {str} Source text rendered inside one panel cell.
- @param width {int} Target visible width for the panel cell.
- @return {str} Right-aligned terminal text preserving ANSI sequences.
- @satisfies REQ-067

### fn `def _is_right_aligned_panel_line(value: str) -> bool` `priv` (L3734-3744)
- @brief Determine whether one panel body line must render right-aligned.
- @details Marks freshness rows (`Updated: ..., Next: ...`) for right-aligned rendering while all other body rows remain left-aligned.
- @param value {str} Panel body line candidate.
- @return {bool} True when line requires right alignment.
- @satisfies REQ-067
- @satisfies REQ-084

### fn `def _format_bright_white_bold(value: str) -> str` `priv` (L3747-3757)
- @brief Wrap one metric value with bright-white bold ANSI style.
- @details Applies ANSI SGR sequences for bold (`1`) and bright-white foreground (`97`) and appends reset (`0`) for deterministic inline metric emphasis.
- @param value {str} Visible metric value string.
- @return {str} Styled value with ANSI SGR wrappers.
- @satisfies REQ-035
- @satisfies REQ-051

### fn `def _wrap_panel_lines(body_lines: list[str], wrap_width: int) -> list[str]` `priv` (L3760-3782)
- @brief Wrap panel body lines to one deterministic visible width.
- @details Applies ANSI-aware wrapping: lines containing ANSI SGR sequences are measured by visible glyph length and wrapped on stripped text only when needed.
- @param body_lines {list[str]} Raw panel body lines.
- @param wrap_width {int} Maximum visible width for one wrapped line.
- @return {list[str]} Wrapped panel lines ready for width calculation/rendering.
- @satisfies REQ-067

### fn `def _panel_content_width(title: str, body_lines: list[str]) -> int` `priv` (L3785-3802)
- @brief Resolve one panel visible content width from title and body lines.
- @details Computes width from wrapped visible-line lengths and clamps to configured min/max panel boundaries.
- @param title {str} Panel title string.
- @param body_lines {list[str]} Raw body lines for the panel.
- @return {int} Content width used for bordered panel rendering.
- @satisfies REQ-067

### fn `def _resolve_shared_panel_content_width(rendered_panels: list[tuple[ProviderName, str, list[str]]],) -> int` `priv` (L3805-3821)
- @brief Resolve shared panel width for one CLI show rendering cycle.
- @details Selects the largest computed content width across all rendered provider panels, then applies that width to every panel in the cycle.
- @param rendered_panels {list[tuple[ProviderName, str, list[str]]]} Render queue.
- @return {int} Shared content width used by all emitted panels.
- @satisfies REQ-067

### fn `def _emit_provider_panel(provider_name: ProviderName, title: str, body_lines: list[str], content_width: int | None = None,) -> None` `priv` (L3824-3875)
- @brief Render provider-colored ANSI bordered output panel with wrapped content lines.
- @details Creates fixed-width terminal panels aligned with GNOME extension card layout, preserving deterministic borders and line wrapping behavior. The panel frame follows the generated-table border contract: rounded corners `╭`/`╮`/`╰`/`╯` and the title/body separator rendered as the double-line border `╞` + `═` fills + `╡` (REQ-267, REQ-268). Border and title color use provider-specific ANSI palette.
- @param provider_name {ProviderName} Provider enum key.
- @param title {str} Panel header text.
- @param body_lines {list[str]} Content lines rendered in panel body.
- @param content_width {int | None} Shared content width override for this panel.
- @return {None} Function return value.
- @satisfies REQ-067
- @satisfies REQ-267
- @satisfies REQ-268

### fn `def _format_http_status_retry_line(status_code_raw: object, retry_after_raw: object,) -> str | None` `priv` (L3878-3899)
- @brief Build normalized HTTP status/retry diagnostic line for text output.
- @details Returns one deterministic line matching requirement wording: `HTTP status: <code>, Retry after: <seconds> sec.` when both values exist.
- @param status_code_raw {object} Status code candidate from result raw payload.
- @param retry_after_raw {object} Retry-after candidate from result raw payload.
- @return {str | None} Diagnostic line or None when both values are missing.
- @satisfies REQ-037

### fn `def _build_fail_panel_lines(result: ProviderResult, reason: str, freshness_state: IdleTimeState | None,) -> list[str]` `priv` (L3902-3923)
- @brief Build deterministic CLI body lines for one failed provider panel.
- @details Emits the required failed-state block layout: `Status: FAIL`, blank separator, `Reason: <reason>`, blank separator, and one right-aligned freshness line (`Updated: ..., Next: ...`) using provider freshness state.
- @param result {ProviderResult} Provider result used for freshness fallback.
- @param reason {str} Normalized failure reason text.
- @param freshness_state {IdleTimeState | None} Optional provider freshness state.
- @return {list[str]} Ordered panel body lines for failed-state rendering.
- @satisfies REQ-036
- @satisfies REQ-084

### fn `def _extract_copilot_extra_premium_cost(result: ProviderResult) -> float | None` `priv` (L3926-3984)
- @brief Resolve Copilot premium-request overage cost from normalized raw payload.
- @details Computes Copilot overage primarily from `metrics.remaining` semantics: `0` when `remaining >= 0`, otherwise `-remaining * unit_cost`. Falls back to direct `premium_requests_extra_cost` or `max(premium_requests - premium_requests_included, 0) * unit_cost` when `remaining` is unavailable.
- @param result {ProviderResult} Copilot provider result candidate.
- @return {float | None} Non-negative overage cost value or None when unavailable.
- @satisfies REQ-012
- @satisfies REQ-129

### fn `def _build_copilot_extra_premium_cost_line(result: ProviderResult) -> str | None` `priv` (L3987-4000)
- @brief Build CLI Copilot cost row from premium-request overage payload fields.
- @details Formats fallback Copilot cost text as `Cost: <currency><value>` when `metrics.cost` is unavailable and overage fields can still be resolved from raw payload.
- @param result {ProviderResult} Copilot provider result candidate.
- @return {str | None} Formatted row `Cost: ...` or None.
- @satisfies REQ-129

### fn `def _quota_reset_from_epoch_ms(epoch_ms: object) -> datetime | None` `priv` (L4003-4016)
- @brief Decode a cached quota reset timestamp for AGY or Z.ai.
- @param epoch_ms {object} Candidate Unix timestamp in milliseconds.
- @return {datetime | None} UTC reset time when representable.
- @satisfies REQ-145
- @satisfies REQ-168

### fn `def _coerce_zai_quota_reset_at(quota: dict[str, object]) -> datetime | None` `priv` (L4019-4049)
- @brief Resolve a Z.ai quota reset datetime from round-trip-safe fields.
- @details The shared cache pipeline serializes provider results with `model_dump(mode="json")`, which converts the untyped `raw.zai_quotas[i].reset_at` datetime into an ISO-8601 string, and reloads it via `ProviderResult.model_validate` without reconverting nested raw values. This helper restores a timezone-aware UTC datetime by preferring the round-trip-safe `reset_at_epoch_ms` integer (consumed identically by the GNOME extension card) and falling back to a `datetime` or ISO-8601 string `reset_at`, so `Resets in:` rows render on both the fresh-fetch and cached `show` paths.
- @param quota {dict[str, object]} Normalized Z.ai quota record.
- @return {datetime | None} UTC reset datetime or None when unavailable/invalid.
- @satisfies REQ-137

### fn `def _build_zai_quota_lines(result: ProviderResult) -> list[str]` `priv` (L4052-4097)
- @brief Build Z.ai per-quota usage and reset rows for CLI text panels.
- @details Projects the normalized `raw.zai_quotas` array into one `Usage: <label> <progress_bar> <percent>%` row followed by one `Resets in: <duration>` row per quota when a reset timestamp is available. Quotas without a parseable percentage normalize to `0.0%`; quotas without a future reset time omit the reset row. Usage rows delegate to `_build_cli_usage_line(ProviderName.ZAI, ...)` so Z.ai renders the standard fixed-width bracketed progress bar like `agy/openrouter/copilot/codex`. Quota labels resolve from the `label` field with the round-trip-safe `quota_key` fallback. Reset datetimes are resolved via `_coerce_zai_quota_reset_at` from the round-trip-safe `reset_at_epoch_ms` field (with `datetime`/ISO-string `reset_at` fallback) so cached `show` executions render `Resets in:` rows after the `model_dump(mode="json")` -> `model_validate` cache round-trip.
- @param result {ProviderResult} Z.ai provider result.
- @return {list[str]} Ordered quota usage/reset detail lines.
- @satisfies REQ-137
- @satisfies REQ-140

### fn `def _build_agy_quota_lines(result: ProviderResult) -> list[str]` `priv` (L4100-4212)
- @brief Build window-paired Antigravity usage rows and reset countdowns.
- @details Reconciles `raw.agy_quotas` through `AntigravityProvider.canonicalize_quota_records(...)`, then renders Gemini/Claude 5h rows, Gemini/Claude 7d rows, and `A 7d` last. Each available future reset remains below its source quota row, including when paired rows have identical timestamps. A future reset is reused for a paired quota only when `reset_at_source_nonempty` is explicitly false; legacy rows without the marker do not inherit timers. Cached legacy labels remain canonicalized, the generic `Usage:` prefix is omitted, and fixed-width AGY progress bars use verbatim labels. Complexity O(Q log Q). Side effects: none.
- @param result {ProviderResult} Antigravity provider result.
- @return {list[str]} Ordered quota usage detail lines.
- @satisfies REQ-168
- @satisfies REQ-278
- @satisfies REQ-279

### fn `def append_quota(quota: dict, reset_at_epoch_ms: object) -> None` (L4128-4145)

### fn `def reset_field_is_missing(quota: dict) -> bool` (L4147-4152)

### fn `def reset_for_display(quota: dict, paired_quotas: list[dict]) -> object` (L4154-4164)

### fn `def _build_deepseek_balance_lines(result: ProviderResult) -> list[str]` `priv` (L4215-4289)
- @brief Build DeepSeek monetary balance rows for CLI text panels.
- @details Projects `metrics.remaining` into one `Balance: <currency_symbol><value>` row rendered in bold bright white, then appends `Topped up: <currency_symbol><topped_up_balance>` and `Granted: <currency_symbol><granted_balance>` from the preferred `raw.deepseek_balance_infos[0]` record when those values are finite (REQ-251). The DeepSeek balance API exposes no quota, percentage, request, token, or spend basis, so no `Usage:`, progress-bar, `Requests`, `Tokens`, `Spent`, or `Cost` row is produced (REQ-246, REQ-252). Additional normalized `raw.deepseek_balance_infos` records are appended as `Balance (<currency>): <currency_symbol><value>` rows so multi-currency accounts stay visible without re-parsing API strings.
- @param result {ProviderResult} DeepSeek provider result.
- @return {list[str]} Ordered balance detail lines.
- @satisfies REQ-245
- @satisfies REQ-246
- @satisfies REQ-251
- @satisfies REQ-252

### fn `def _build_result_panel(name: ProviderName, result: ProviderResult, label: str | None = None, freshness_state: IdleTimeState | None = None,) -> tuple[str, list[str]]` `priv` (L4292-4596)
- @brief Build one provider panel title/body payload for CLI text rendering.
- @details Formats deterministic panel lines for one provider/window result and preserves provider-specific metrics/error rendering rules used by `show`. `FAIL` states emit `Status: FAIL`, `Reason: <reason>`, and `Updated/Next` separated by blank lines. `OK` states emit `Status: OK` first, render `agy/openrouter/copilot/codex` usage rows as `Usage: <window> <progress_bar> <percent>%`, render `openai/geminiai` usage rows as `Usage: <window> <percent>%`, render `deepseek` as monetary balance rows only (`Balance: <currency_symbol><remaining>`), default OpenRouter usage display to `0.0%` when quota inputs are unavailable so the CLI stays aligned with GNOME single-window progress-bar behavior, do not emit `Window <window>` headings, insert one blank separator between Copilot `Remaining credits` and `Cost` rows, and end with one right-aligned freshness line. OpenRouter `OK` blocks render the currency-symbol-prefixed key rows `Key limit (30d)`, `Key spent (30d)`, and `Key remaining (30d)` followed by the account rows `Account remaining credit`, `Account usage (all-time)`, and `Account spent (all-time)` after one blank separator, each omitted when its value is absent (REQ-269, REQ-273, REQ-275, REQ-277), and MUST NOT render `Requests`/`Tokens` rows because the key API exposes no request/token counters (REQ-155).
- @param name {ProviderName} Provider name enum value.
- @param result {ProviderResult} Provider result to render.
- @param label {str | None} Optional window label suffix (e.g. `"5h"`, `"7d"`).
- @param freshness_state {IdleTimeState | None} Optional provider idle-time state carrying `last_success_timestamp` and `idle_until_timestamp` freshness values.
- @return {tuple[str, list[str]]} Panel title and body lines.
- @satisfies REQ-084
- @satisfies REQ-034
- @satisfies REQ-035
- @satisfies REQ-036
- @satisfies REQ-051
- @satisfies REQ-012
- @satisfies REQ-060
- @satisfies REQ-067
- @satisfies REQ-084
- @satisfies REQ-128
- @satisfies REQ-129
- @satisfies REQ-131
- @satisfies REQ-132
- @satisfies REQ-155
- @satisfies REQ-157
- @satisfies REQ-269
- @satisfies REQ-273
- @satisfies REQ-275
- @satisfies REQ-277
- @satisfies REQ-245
- @satisfies REQ-246

### fn `def _format_billing_service_descriptions(services: list[object]) -> str | None` `priv` (L4599-4624)
- @brief Build human-readable GeminiAI billing service summary.
- @details Extracts ordered `service_description` values from billing service entries and returns all valid names in source order as one comma-separated summary string.
- @param services {list[object]} Billing service entries from GeminiAI raw billing payload.
- @return {str | None} Comma-separated service names summary without surrounding parentheses, or `None` when no valid names exist.
- @satisfies REQ-106

### fn `def _build_dual_window_section(window_label: str, detail_lines: list[str],) -> list[str]` `priv` (L4627-4642)
- @brief Build one labeled dual-window CLI section.
- @details Prepends the raw window label (`5h` or `7d`) to the ordered detail lines for one dual-window provider section. The helper intentionally preserves duplicate metric text across sections so identical `Usage` or `Resets in` rows remain visible in both windows.
- @param window_label {str} Window label text rendered as the section heading.
- @param detail_lines {list[str]} Ordered non-empty detail lines for one window.
- @return {list[str]} Section heading followed by the provided detail lines.
- @satisfies REQ-002

### fn `def _build_dual_window_panel(name: ProviderName, result_5h: ProviderResult, result_7d: ProviderResult, freshness_state: IdleTimeState | None = None,) -> tuple[str, list[str]]` `priv` (L4645-4752)
- @brief Build one grouped CLI panel for dual-window providers.
- @details Produces one provider panel from `5h` and `7d` results while keeping explicit `5h` and `7d` section labels and preserving duplicate section content when both windows render identical metric text. `FAIL` states emit `Status: FAIL`, `Reason: <reason>`, and `Updated/Next` separated by blank lines. `OK` states emit `Status: OK` first, preserve usage rows formatted as `Usage: <window> <progress_bar> <percent>%`, avoid `Window <window>` headings, and append one trailing right-aligned freshness line.
- @param name {ProviderName} Provider enum value.
- @param result_5h {ProviderResult} Five-hour provider result.
- @param result_7d {ProviderResult} Seven-day provider result.
- @param freshness_state {IdleTimeState | None} Optional provider freshness state.
- @return {tuple[str, list[str]]} Provider title and grouped body lines.
- @satisfies REQ-002
- @satisfies REQ-035
- @satisfies REQ-067
- @satisfies REQ-084
- @satisfies REQ-128
- @satisfies REQ-129

### fn `def _print_result(name: ProviderName, result, label: str | None = None) -> None` `priv` (L4755-4777)
- @brief Render CLI text output for one provider result.
- @details Formats provider-specific usage text, reset countdown, remaining credits, cost, requests, and token counts for one provider/window result. `openai/geminiai` usage rows omit progress bars while other providers keep existing bar rendering. Cost is formatted using `metrics.currency_symbol` (never hardcoded `$`).
- @param name {ProviderName} Provider name enum value.
- @param result {ProviderResult} Provider result to render.
- @param label {str | None} Optional window label suffix (e.g. `"5h"`, `"7d"`).
- @return {None} Function return value.
- @satisfies REQ-034
- @satisfies REQ-035
- @satisfies REQ-051
- @satisfies REQ-067
- @satisfies REQ-128
- @satisfies REQ-129
- @satisfies REQ-131
- @satisfies REQ-132

### fn `def _format_reset_duration(seconds: float) -> str` `priv` (L4780-4793)
- @brief Execute format reset duration.
- @details Applies format reset duration logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
- @param seconds {float} Input parameter `seconds`.
- @return {str} Function return value.

### fn `def _progress_bar_layout(percent: float, width: int) -> tuple[int, int, int]` `priv` (L4796-4826)
- @brief Compute fixed-width CLI progress-bar segment widths.
- @details Normalizes `percent` to a non-negative finite value. Percentages up to `100` allocate provider-color fill plus empty cells. Percentages above `100` allocate one 100%-boundary marker cell and one over-limit segment scaled across the extra `0..100` range, clamped for larger values, and forced visible for any positive over-limit usage. Time complexity O(1). Space complexity O(1).
- @param percent {float} Raw usage percentage.
- @param width {int} Total cell width inside the surrounding brackets.
- @return {tuple[int, int, int]} Tuple `(base_width, over_limit_width, marker_width)`.
- @satisfies REQ-122

### fn `def _progress_bar(percent: float, provider_name: ProviderName, width: int = 20) -> str` `priv` (L4829-4851)
- @brief Render one fixed-width CLI usage bar.
- @details Uses provider-color fill for in-limit usage. Percentages above `100` preserve fixed bar width by rendering a bright-white `|` marker at the 100% boundary and a neutral shaded over-limit segment (`▓`) inside the same bar. Time complexity O(width). Space complexity O(width).
- @param percent {float} Raw usage percentage.
- @param provider_name {ProviderName} Provider enum key for base-fill color mapping.
- @param width {int} Total cell width inside the surrounding brackets.
- @return {str} ANSI-colored progress bar string.
- @satisfies REQ-122
- @satisfies REQ-128

### fn `def doctor() -> None` (L4858-4911)
- @brief Execute doctor.
- @details Applies doctor logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
- @return {None} Function return value.

### fn `def env() -> None` (L4918-4924)
- @brief Execute env.
- @details Applies env logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
- @return {None} Function return value.

### fn `def _expand_user_home_path(raw_path: str) -> str` `priv` (L4927-4937)
- @brief Expand home-directory references in one user-provided file path.
- @details Resolves a leading `~` or `~user` segment through `os.path.expanduser` and `$HOME`-style variable references through `os.path.expandvars`, returning the resolved path text unchanged when no reference applies.
- @param raw_path {str} Raw path text entered at the setup prompt.
- @return {str} Path text with home-directory references resolved.
- @satisfies REQ-265

### fn `def setup() -> None` (L4944-5327)
- @brief Execute setup.
- @details Prompts dedicated provider-activation section first, then prompts `idle_delay_seconds`, `api_call_delay_milliseconds`, `api_call_timeout_milliseconds`, `default_retry_after_seconds`, `gnome_refresh_interval_seconds`, and `billing_data` in order, then prompts dedicated Copilot overage pricing field `copilot_extra_premium_request_cost` (USD/request), then prompts provider currency symbols including `geminiai` (choices: `$`, `£`, `€`, default `$`), then persists all values to `~/.config/aibar/config.json`. Final setup section configures logging flags (`log_enabled`, `debug_enabled`). GeminiAI credential source supports `skip`, `file`, and `paste`; the source accepts a Google service-account key JSON (field `type=service_account`, validated on `project_id`, `private_key`, and `client_email`) and persists the document verbatim to `~/.config/aibar/geminiai_service_account.json`. Also prompts for provider API keys and writes them to `~/.config/aibar/env`.
- @return {None} Function return value.
- @satisfies REQ-005
- @satisfies REQ-049
- @satisfies REQ-123
- @satisfies REQ-108
- @satisfies REQ-116
- @satisfies REQ-055
- @satisfies REQ-056
- @satisfies REQ-059
- @satisfies REQ-257

### fn `def login(provider: str | None) -> None` (L5343-5369)
- @brief Execute provider login dispatch.
- @details With `--provider`, executes the single provider login flow and prints diagnostics with non-zero exit for unsupported provider values. Without `--provider`, delegates to `_login_error_state_providers(...)` so only login-capable providers whose cached last-attempt status is `FAIL` are re-authenticated (the former default `copilot` fallback is removed).
- @param provider {str | None} Optional provider selector (`copilot`, `geminiai`); `None` selects cached error-state providers.
- @return {None} Function return value.
- @throws {SystemExit} Exits non-zero for unsupported provider values and failed login flows.
- @satisfies REQ-172
- @satisfies REQ-173
- @satisfies REQ-174
- @satisfies REQ-175

### fn `def _login_copilot() -> None` `priv` (L5372-5397)
- @brief Execute login copilot.
- @details Applies login copilot logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
- @return {None} Function return value.

### fn `def _login_geminiai() -> None` `priv` (L5400-5422)
- @brief Print the GeminiAI service-account authentication guidance.
- @details GeminiAI authenticates exclusively through the service-account key JSON persisted by `aibar setup`; no interactive OAuth authorization flow exists, so the command prints an informational message and returns with exit status 0.
- @return {None} Function return value.
- @satisfies REQ-261

### fn `def _select_login_error_providers() -> list[ProviderName]` `priv` (L5431-5458)
- @brief Select login-capable providers whose cached last-attempt status is FAIL.
- @details Reads `~/.cache/aibar/cache.json` through the locked `load_cli_cache` reader, extracts the canonical `status` section via `_cache_status_section(...)`, and returns one registry-ordered entry per login-capable provider carrying at least one cached window status with `result == "FAIL"`. Providers whose cached window statuses are all `OK` or absent are skipped (REQ-173). Missing, corrupt, or empty cache documents yield an empty selection.
- @return {list[ProviderName]} Registry-ordered login-capable providers in error state.
- @note Complexity: O(P*W) time over providers P and cached windows W; O(P) space.
- @satisfies REQ-172
- @satisfies REQ-173

### fn `def _login_error_state_providers() -> None` `priv` (L5461-5504)
- @brief Re-authenticate login-capable providers currently in cached error state.
- @details Selects cached `result=FAIL` login-capable providers via `_select_login_error_providers(...)`. An empty selection prints one informational message and returns with exit status 0 (REQ-174). Each selected provider executes its login flow sequentially in registry order (REQ-172); `SystemExit` raised by a failed flow and any flow exception are captured per provider so remaining providers still execute. When at least one flow fails, one `ClickException` forces a non-zero exit after all flows complete (REQ-175).
- @return {None} Function return value.
- @throws {click.ClickException} When at least one executed login flow fails.
- @satisfies REQ-172
- @satisfies REQ-174
- @satisfies REQ-175

### fn `def _resolve_extension_target_dir() -> Path` `priv` (L5507-5526)
- @brief Resolve the GNOME Shell extension installation target directory.
- @details Returns `Path(AIBAR_EXT_TARGET_DIR)` when that environment override is set to a non-blank value, otherwise returns the module-level canonical target `~/.local/share/gnome-shell/extensions/aibar@aibar.panel` read at call time so per-test monkeypatching of `_EXT_TARGET_DIR` stays effective. The override lets isolated executions (unit-test suites, CI jobs) guarantee that no install/update/remove operation can mutate the developer's real extension directory (REQ-026, REQ-081).
- @return {Path} Absolute extension target directory candidate.
- @note Complexity O(1) time; O(1) space.
- @see _validate_extension_metadata
- @satisfies REQ-026
- @satisfies REQ-081

### fn `def _validate_extension_metadata(metadata_path: Path) -> str | None` `priv` (L5529-5567)
- @brief Validate one GNOME Shell extension `metadata.json` document.
- @details Decodes `metadata_path` as UTF-8 JSON and enforces the GNOME Shell load contract: the root node MUST be a JSON object, `uuid` MUST be a non-empty string, and `shell-version` MUST be a non-empty array of non-empty strings. Every failure mode (missing file, unreadable file, invalid JSON, contract violation) returns one deterministic diagnostic instead of raising, so `gnome_install` can abort before `os.makedirs`, `shutil.copy2`, `gnome-extensions disable`, or `gnome-extensions enable` execute. This prevents a source tree with placeholder metadata (`{}`) from overwriting a valid installed extension and making it unloadable (REQ-027, REQ-029).
- @param metadata_path {Path} Candidate extension metadata file path.
- @return {str | None} Failure diagnostic text; None when the document is loadable by GNOME Shell.
- @note Complexity O(B) time and O(B) space over document bytes B.
- @see _resolve_extension_target_dir
- @satisfies REQ-027
- @satisfies REQ-030

### fn `def _resolve_extension_source_dir() -> Path` `priv` (L5570-5580)
- @brief Resolve GNOME extension source directory from within the `aibar` package.
- @details Uses `Path(__file__).resolve().parent` to locate the `aibar` package directory, then appends `gnome-extension/<UUID>/`. Works in development (editable install), wheel-installed, and `uv tool install` layouts because the extension directory resides inside the `aibar` Python package subtree.
- @return {Path} Absolute path to the extension source directory.
- @satisfies REQ-025, REQ-083

### fn `def _read_extension_state_token(info_stdout: str) -> str | None` `priv` (L5583-5599)
- @brief Extract the uppercase state token from `gnome-extensions info` output.
- @details Scans the decoded stdout lines of one `gnome-extensions info <uuid>` probe for the first `State:` label and returns its uppercase normalized value (for example `ACTIVE`, `INACTIVE`, `ERROR`); returns None when no `State:` line exists. Complexity O(L) over stdout lines L; space O(1).
- @param info_stdout {str} Decoded stdout of one `gnome-extensions info` probe.
- @return {str | None} Uppercase state token, or None when the label is absent.
- @satisfies REQ-032

### fn `def _wait_for_extension_state_inactive(timeout_seconds: float, poll_interval_seconds: float) -> bool` `priv` (L5602-5649)
- @brief Block until GNOME Shell reports the AIBar extension no longer ACTIVE.
- @details `gnome-extensions disable` returns before GNOME Shell finishes the asynchronous disable transition (Shell 45+ unloads the extension after the CLI reply), so an immediate re-enable request can arrive while the extension is still DISABLING and be dropped, leaving the extension unloaded after `--upgrade`. This poller executes `gnome-extensions info <uuid>` probes every `poll_interval_seconds` until the probed state token differs from `ACTIVE` (for example `INACTIVE`), or until `timeout_seconds` elapse. Returns True (settled, nothing to wait for) when the `gnome-extensions` binary is absent, when the info probe exits non-zero (extension unknown to Shell), or when a probe process cannot be spawned; returns False on timeout so the caller can emit a warning and continue the update flow. Complexity O(T/P * L) over timeout T, poll interval P, and stdout lines L; space O(1).
- @param timeout_seconds {float} Upper bound for the settlement wait.
- @param poll_interval_seconds {float} Sleep between consecutive state probes.
- @return {bool} True when the extension state is settled (non-ACTIVE, unknown to Shell, or unsynchronizable); False when ACTIVE persisted until timeout.
- @note Uses `time.monotonic()` so wall-clock adjustments cannot extend the wait.
- @see _read_extension_state_token
- @satisfies REQ-032
- @satisfies REQ-099

### fn `def gnome_install() -> None` (L5662-5808)
- @brief Install or update the AIBar GNOME Shell extension to the user's local extensions directory.
- @details Resolves extension source from the installed package path, validates source directory contains `metadata.json` and is non-empty, validates the metadata document against the GNOME Shell load contract (`uuid`, `shell-version`) before any target mutation, then executes one of two flows: install flow (`target` absent) creates target and copies files before enabling extension; update flow (`target` present) disables extension, waits for the asynchronous Shell-side disable transition to settle before copying files, then enables extension. The target directory resolves through `_resolve_extension_target_dir`, so an `AIBAR_EXT_TARGET_DIR` override keeps isolated executions away from the real user extension directory. Update flow masks non-zero disable outcomes caused by missing extension and continues. Produces colored Click-styled terminal output for all status messages.
- @return {None} Function return value.
- @throws {SystemExit} Exits with code 1 on prerequisite validation failure.
- @see _validate_extension_metadata
- @satisfies PRJ-008, REQ-025, REQ-026, REQ-027, REQ-028, REQ-029, REQ-030, REQ-032, REQ-099

### fn `def gnome_uninstall() -> None` (L5820-5890)
- @brief Remove the AIBar GNOME Shell extension from the user's local extensions directory.
- @details Disables the extension via `gnome-extensions disable`, then removes the entire extension directory resolved by `_resolve_extension_target_dir` (canonical `~/.local/share/gnome-shell/extensions/aibar@aibar.panel/`, overridable through `AIBAR_EXT_TARGET_DIR`). Exits with code 1 if the extension directory does not exist. Produces colored Click-styled terminal output for all status messages.
- @return {None} Function return value.
- @throws {SystemExit} Exits with code 1 when extension directory does not exist.
- @satisfies REQ-028, REQ-080, REQ-081, REQ-082

## Symbol Index
|Symbol|Kind|Vis|Lines|Sig|
|---|---|---|---|---|
|`RetrievalPipelineOutput`|class|pub|285-312|class RetrievalPipelineOutput|
|`StartupReleaseCheckResponse`|class|pub|316-338|class StartupReleaseCheckResponse|
|`_startup_idle_state_path`|fn|priv|349-356|def _startup_idle_state_path() -> Path|
|`_startup_human_timestamp`|fn|priv|359-369|def _startup_human_timestamp(epoch_seconds: int) -> str|
|`_startup_parse_int`|fn|priv|372-387|def _startup_parse_int(value: object, default: int = 0) -...|
|`_load_startup_idle_state`|fn|priv|390-407|def _load_startup_idle_state() -> dict[str, object] | None|
|`_startup_idle_epochs`|fn|priv|410-429|def _startup_idle_epochs(state: dict[str, object] | None)...|
|`_save_startup_idle_state`|fn|priv|432-460|def _save_startup_idle_state(last_success_epoch: int, idl...|
|`_cleanup_startup_idle_state_artifacts`|fn|priv|463-486|def _cleanup_startup_idle_state_artifacts() -> int|
|`_emit_startup_preflight_message`|fn|priv|489-503|def _emit_startup_preflight_message(message: str, color_c...|
|`_parse_retry_after_header`|fn|priv|506-528|def _parse_retry_after_header(retry_after_raw: str | None...|
|`_normalize_release_version`|fn|priv|531-545|def _normalize_release_version(raw_version: object) -> st...|
|`_normalize_github_release_tag`|fn|priv|548-563|def _normalize_github_release_tag(raw_tag: object) -> str...|
|`_fetch_startup_latest_release`|fn|priv|566-627|def _fetch_startup_latest_release() -> StartupReleaseChec...|
|`_fetch_github_latest_release`|fn|priv|630-698|def _fetch_github_latest_release() -> StartupReleaseCheck...|
|`_parse_version_triplet`|fn|priv|701-717|def _parse_version_triplet(version_text: str) -> tuple[in...|
|`_is_newer_release`|fn|priv|720-734|def _is_newer_release(installed_version: str, latest_vers...|
|`_run_startup_update_preflight`|fn|priv|737-821|def _run_startup_update_preflight() -> None|
|`_startup_force_ignore_idle_from_args`|fn|priv|824-842|def _startup_force_ignore_idle_from_args(args: Sequence[s...|
|`_github_upgrade_requested_from_args`|fn|priv|845-861|def _github_upgrade_requested_from_args(args: Sequence[st...|
|`_upgrade_force_requested_from_args`|fn|priv|864-880|def _upgrade_force_requested_from_args(args: Sequence[str...|
|`_insert_upgrade_force_options`|fn|priv|883-904|def _insert_upgrade_force_options(command: list[str]) -> ...|
|`_resolve_github_upgrade_lifecycle_command`|fn|priv|907-942|def _resolve_github_upgrade_lifecycle_command() -> list[s...|
|`_resolve_upgrade_lifecycle_command`|fn|priv|945-978|def _resolve_upgrade_lifecycle_command() -> list[str] | None|
|`_resolve_lifecycle_subprocess_env`|fn|priv|981-1007|def _resolve_lifecycle_subprocess_env() -> dict[str, str]|
|`_execute_lifecycle_subprocess`|fn|priv|1010-1040|def _execute_lifecycle_subprocess(command: list[str]) -> int|
|`_resolve_installed_aibar_executable`|fn|priv|1043-1062|def _resolve_installed_aibar_executable() -> str | None|
|`_run_post_upgrade_gnome_install`|fn|priv|1065-1091|def _run_post_upgrade_gnome_install() -> int|
|`_is_linux_runtime`|fn|priv|1094-1104|def _is_linux_runtime() -> bool|
|`_emit_non_linux_lifecycle_guidance`|fn|priv|1107-1131|def _emit_non_linux_lifecycle_guidance(option_name: str, ...|
|`_handle_upgrade_option`|fn|priv|1134-1182|def _handle_upgrade_option(ctx: click.Context, param: cli...|
|`_handle_uninstall_option`|fn|priv|1185-1216|def _handle_uninstall_option(ctx: click.Context, param: c...|
|`_format_release_report_value`|fn|priv|1219-1248|def _format_release_report_value(response: StartupRelease...|
|`_format_version_report_line`|fn|priv|1251-1264|def _format_version_report_line(label: str, value: str) -...|
|`_emit_version_option_release_report`|fn|priv|1267-1313|def _emit_version_option_release_report() -> None|
|`_handle_version_option`|fn|priv|1316-1335|def _handle_version_option(ctx: click.Context, param: cli...|
|`_update_runtime_logging_flags`|fn|priv|1338-1368|def _update_runtime_logging_flags(*, log_enabled: bool | ...|
|`_handle_enable_log_option`|fn|priv|1371-1389|def _handle_enable_log_option(ctx: click.Context, param: ...|
|`_handle_disable_log_option`|fn|priv|1392-1410|def _handle_disable_log_option(ctx: click.Context, param:...|
|`_handle_enable_debug_option`|fn|priv|1413-1431|def _handle_enable_debug_option(ctx: click.Context, param...|
|`_handle_disable_debug_option`|fn|priv|1434-1452|def _handle_disable_debug_option(ctx: click.Context, para...|
|`_handle_configuration_print_option`|fn|priv|1455-1473|def _handle_configuration_print_option(ctx: click.Context...|
|`_handle_configuration_info_option`|fn|priv|1476-1494|def _handle_configuration_info_option(ctx: click.Context,...|
|`_handle_configuration_print_raw_option`|fn|priv|1497-1514|def _handle_configuration_print_raw_option(ctx: click.Con...|
|`_handle_configuration_get_option`|fn|priv|1517-1532|def _handle_configuration_get_option(ctx: click.Context, ...|
|`_handle_configuration_set_option`|fn|priv|1535-1554|def _handle_configuration_set_option(ctx: click.Context, ...|
|`_handle_configuration_unset_option`|fn|priv|1557-1573|def _handle_configuration_unset_option(ctx: click.Context...|
|`StartupPreflightGroup`|class|pub|1576-1669|class StartupPreflightGroup(click.Group)|
|`StartupPreflightGroup.format_epilog`|fn|pub|1586-1604|def format_epilog(self, ctx: click.Context, formatter: cl...|
|`StartupPreflightGroup.main`|fn|pub|1606-1669|def main(self, args: Sequence[str] | None = None, prog_na...|
|`_normalize_utc`|fn|priv|1672-1682|def _normalize_utc(value: datetime) -> datetime|
|`_format_local_datetime`|fn|priv|1685-1695|def _format_local_datetime(value: datetime) -> str|
|`_epoch_to_utc_datetime`|fn|priv|1698-1704|def _epoch_to_utc_datetime(epoch_seconds: int) -> datetime|
|`_build_freshness_line`|fn|priv|1707-1731|def _build_freshness_line(result: ProviderResult, freshne...|
|`_next_utc_month_boundary`|fn|priv|1734-1761|def _next_utc_month_boundary(reference_time: datetime | N...|
|`_apply_api_call_delay`|fn|priv|1764-1791|def _apply_api_call_delay(throttle_state: dict[str, float...|
|`_coerce_retry_after_seconds`|fn|priv|1794-1823|def _coerce_retry_after_seconds(value: object) -> int | None|
|`_extract_retry_after_seconds`|fn|priv|1826-1844|def _extract_retry_after_seconds(result: ProviderResult) ...|
|`_classify_provider_failure_log_category`|fn|priv|1847-1866|def _classify_provider_failure_log_category(result: Provi...|
|`_append_provider_failure_runtime_log`|fn|priv|1869-1904|def _append_provider_failure_runtime_log(result: Provider...|
|`_extract_retry_after_for_failure_log`|fn|priv|1907-1936|def _extract_retry_after_for_failure_log(result: Provider...|
|`_retry_after_probe_payload`|fn|priv|1939-1960|def _retry_after_probe_payload(raw_payload: dict[str, obj...|
|`_is_http_429_result`|fn|priv|1963-1971|def _is_http_429_result(result: ProviderResult) -> bool|
|`_serialize_results_payload`|fn|priv|1974-1989|def _serialize_results_payload(results: dict[str, Provide...|
|`_empty_cache_document`|fn|priv|1992-2004|def _empty_cache_document() -> dict[str, object]|
|`_normalize_cache_document`|fn|priv|2007-2028|def _normalize_cache_document(cache_document: dict[str, o...|
|`_cache_payload_section`|fn|priv|2031-2041|def _cache_payload_section(cache_document: dict[str, obje...|
|`_cache_status_section`|fn|priv|2044-2054|def _cache_status_section(cache_document: dict[str, objec...|
|`_serialize_attempt_status`|fn|priv|2057-2075|def _serialize_attempt_status(result: ProviderResult) -> ...|
|`_record_attempt_status`|fn|priv|2078-2097|def _record_attempt_status(status_section: dict[str, obje...|
|`_get_window_attempt_status`|fn|priv|2100-2120|def _get_window_attempt_status(status_section: dict[str, ...|
|`_overlay_cached_failure_status`|fn|priv|2123-2175|def _overlay_cached_failure_status(provider_key: str, tar...|
|`_filter_cached_payload`|fn|priv|2178-2234|def _filter_cached_payload(cache_document: dict[str, obje...|
|`_filter_idle_time_by_provider`|fn|priv|2237-2270|def _filter_idle_time_by_provider(idle_time_by_provider: ...|
|`_enabled_provider_keys`|fn|priv|2273-2290|def _enabled_provider_keys(runtime_config: RuntimeConfig)...|
|`_serialize_enabled_providers`|fn|priv|2293-2307|def _serialize_enabled_providers(runtime_config: RuntimeC...|
|`_serialize_idle_time_state`|fn|priv|2310-2323|def _serialize_idle_time_state(idle_time_by_provider: dic...|
|`_serialize_freshness_state`|fn|priv|2326-2348|def _serialize_freshness_state(idle_time_by_provider: dic...|
|`_fixed_effective_window`|fn|priv|2351-2363|def _fixed_effective_window(provider_name: ProviderName) ...|
|`_serialize_extension_window_labels`|fn|priv|2366-2387|def _serialize_extension_window_labels(enabled_provider_k...|
|`_project_cached_window`|fn|priv|2390-2443|def _project_cached_window(result: ProviderResult, target...|
|`_load_cached_results`|fn|priv|2446-2491|def _load_cached_results(cache_document: dict[str, object...|
|`_update_idle_time_after_refresh`|fn|priv|2494-2572|def _update_idle_time_after_refresh(fetched_results: list...|
|`_project_next_reset`|fn|priv|2575-2604|def _project_next_reset(resets_at_str: str, window: Windo...|
|`_apply_reset_projection`|fn|priv|2607-2639|def _apply_reset_projection(result: ProviderResult) -> Pr...|
|`get_providers`|fn|pub|2642-2657|def get_providers() -> dict[ProviderName, BaseProvider]|
|`parse_window`|fn|pub|2660-2677|def parse_window(window: str) -> WindowPeriod|
|`parse_provider`|fn|pub|2680-2694|def parse_provider(provider: str) -> ProviderName | None|
|`_provider_result_debug_summary`|fn|priv|2697-2720|def _provider_result_debug_summary(result: ProviderResult...|
|`_extract_error_json_payload_for_debug_log`|fn|priv|2723-2742|def _extract_error_json_payload_for_debug_log(result: Pro...|
|`_append_provider_debug_runtime_log`|fn|priv|2745-2768|def _append_provider_debug_runtime_log(result: ProviderRe...|
|`_fetch_result`|fn|priv|2771-2821|def _fetch_result(provider: BaseProvider, window: WindowP...|
|`_refresh_and_persist_cache_payload`|fn|priv|2824-2903|def _refresh_and_persist_cache_payload(providers: dict[Pr...|
|`retrieve_results_via_cache_pipeline`|fn|pub|2906-3097|def retrieve_results_via_cache_pipeline(provider_filter: ...|
|`_build_cached_dual_window_results`|fn|priv|3100-3131|def _build_cached_dual_window_results(provider_name: Prov...|
|`main`|fn|pub|3301-3309|def main(ctx: click.Context) -> None|
|`show`|fn|pub|3344-3555|def show(provider: str, window: str, output_json: bool, f...|
|`_provider_display_name`|fn|priv|3558-3572|def _provider_display_name(provider_name: ProviderName) -...|
|`_provider_panel_sort_key`|fn|priv|3575-3588|def _provider_panel_sort_key(provider_name: ProviderName)...|
|`_ordered_rendered_panels`|fn|priv|3591-3605|def _ordered_rendered_panels(rendered_panels: list[tuple[...|
|`_provider_panel_color_code`|fn|priv|3608-3615|def _provider_panel_color_code(provider_name: ProviderNam...|
|`_provider_supports_api_counters`|fn|priv|3618-3631|def _provider_supports_api_counters(provider_name: Provid...|
|`_should_render_cli_progress_bar`|fn|priv|3634-3656|def _should_render_cli_progress_bar(provider_name: Provid...|
|`_build_cli_usage_line`|fn|priv|3659-3681|def _build_cli_usage_line(provider_name: ProviderName, wi...|
|`_strip_ansi_sequences`|fn|priv|3684-3693|def _strip_ansi_sequences(value: str) -> str|
|`_visible_text_length`|fn|priv|3696-3705|def _visible_text_length(value: str) -> int|
|`_ansi_ljust`|fn|priv|3708-3718|def _ansi_ljust(value: str, width: int) -> str|
|`_ansi_rjust`|fn|priv|3721-3731|def _ansi_rjust(value: str, width: int) -> str|
|`_is_right_aligned_panel_line`|fn|priv|3734-3744|def _is_right_aligned_panel_line(value: str) -> bool|
|`_format_bright_white_bold`|fn|priv|3747-3757|def _format_bright_white_bold(value: str) -> str|
|`_wrap_panel_lines`|fn|priv|3760-3782|def _wrap_panel_lines(body_lines: list[str], wrap_width: ...|
|`_panel_content_width`|fn|priv|3785-3802|def _panel_content_width(title: str, body_lines: list[str...|
|`_resolve_shared_panel_content_width`|fn|priv|3805-3821|def _resolve_shared_panel_content_width(rendered_panels: ...|
|`_emit_provider_panel`|fn|priv|3824-3875|def _emit_provider_panel(provider_name: ProviderName, tit...|
|`_format_http_status_retry_line`|fn|priv|3878-3899|def _format_http_status_retry_line(status_code_raw: objec...|
|`_build_fail_panel_lines`|fn|priv|3902-3923|def _build_fail_panel_lines(result: ProviderResult, reaso...|
|`_extract_copilot_extra_premium_cost`|fn|priv|3926-3984|def _extract_copilot_extra_premium_cost(result: ProviderR...|
|`_build_copilot_extra_premium_cost_line`|fn|priv|3987-4000|def _build_copilot_extra_premium_cost_line(result: Provid...|
|`_quota_reset_from_epoch_ms`|fn|priv|4003-4016|def _quota_reset_from_epoch_ms(epoch_ms: object) -> datet...|
|`_coerce_zai_quota_reset_at`|fn|priv|4019-4049|def _coerce_zai_quota_reset_at(quota: dict[str, object]) ...|
|`_build_zai_quota_lines`|fn|priv|4052-4097|def _build_zai_quota_lines(result: ProviderResult) -> lis...|
|`_build_agy_quota_lines`|fn|priv|4100-4212|def _build_agy_quota_lines(result: ProviderResult) -> lis...|
|`append_quota`|fn|pub|4128-4145|def append_quota(quota: dict, reset_at_epoch_ms: object) ...|
|`reset_field_is_missing`|fn|pub|4147-4152|def reset_field_is_missing(quota: dict) -> bool|
|`reset_for_display`|fn|pub|4154-4164|def reset_for_display(quota: dict, paired_quotas: list[di...|
|`_build_deepseek_balance_lines`|fn|priv|4215-4289|def _build_deepseek_balance_lines(result: ProviderResult)...|
|`_build_result_panel`|fn|priv|4292-4596|def _build_result_panel(name: ProviderName, result: Provi...|
|`_format_billing_service_descriptions`|fn|priv|4599-4624|def _format_billing_service_descriptions(services: list[o...|
|`_build_dual_window_section`|fn|priv|4627-4642|def _build_dual_window_section(window_label: str, detail_...|
|`_build_dual_window_panel`|fn|priv|4645-4752|def _build_dual_window_panel(name: ProviderName, result_5...|
|`_print_result`|fn|priv|4755-4777|def _print_result(name: ProviderName, result, label: str ...|
|`_format_reset_duration`|fn|priv|4780-4793|def _format_reset_duration(seconds: float) -> str|
|`_progress_bar_layout`|fn|priv|4796-4826|def _progress_bar_layout(percent: float, width: int) -> t...|
|`_progress_bar`|fn|priv|4829-4851|def _progress_bar(percent: float, provider_name: Provider...|
|`doctor`|fn|pub|4858-4911|def doctor() -> None|
|`env`|fn|pub|4918-4924|def env() -> None|
|`_expand_user_home_path`|fn|priv|4927-4937|def _expand_user_home_path(raw_path: str) -> str|
|`setup`|fn|pub|4944-5327|def setup() -> None|
|`login`|fn|pub|5343-5369|def login(provider: str | None) -> None|
|`_login_copilot`|fn|priv|5372-5397|def _login_copilot() -> None|
|`_login_geminiai`|fn|priv|5400-5422|def _login_geminiai() -> None|
|`_select_login_error_providers`|fn|priv|5431-5458|def _select_login_error_providers() -> list[ProviderName]|
|`_login_error_state_providers`|fn|priv|5461-5504|def _login_error_state_providers() -> None|
|`_resolve_extension_target_dir`|fn|priv|5507-5526|def _resolve_extension_target_dir() -> Path|
|`_validate_extension_metadata`|fn|priv|5529-5567|def _validate_extension_metadata(metadata_path: Path) -> ...|
|`_resolve_extension_source_dir`|fn|priv|5570-5580|def _resolve_extension_source_dir() -> Path|
|`_read_extension_state_token`|fn|priv|5583-5599|def _read_extension_state_token(info_stdout: str) -> str ...|
|`_wait_for_extension_state_inactive`|fn|priv|5602-5649|def _wait_for_extension_state_inactive(timeout_seconds: f...|
|`gnome_install`|fn|pub|5662-5808|def gnome_install() -> None|
|`gnome_uninstall`|fn|pub|5820-5890|def gnome_uninstall() -> None|


---

# config.py | Python | 947L | 54 symbols | 13 imports | 47 comments
> Path: `src/aibar/aibar/config.py`
- @brief Configuration and credential resolution for aibar.
- @details Provides environment-file parsing, token precedence resolution, and provider configuration status reporting.

## Imports
```
import json
import os
import tempfile
import time
from contextlib import contextmanager, suppress
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, ClassVar
from pydantic import BaseModel, Field, ValidationError
from aibar.providers.base import ProviderName
from aibar.providers.codex import CodexCredentialStore
from aibar.providers.copilot import CopilotCredentialStore
from aibar.providers import (
```

## Definitions

- var `APP_CONFIG_DIR = Path.home() / ".config" / "aibar"` (L21)
- var `APP_CACHE_DIR = Path.home() / ".cache" / "aibar"` (L22)
- var `ENV_FILE_PATH = APP_CONFIG_DIR / "env"` (L23)
- var `RUNTIME_CONFIG_PATH = APP_CONFIG_DIR / "config.json"` (L24)
- var `CACHE_FILE_PATH = APP_CACHE_DIR / "cache.json"` (L25)
- var `IDLE_TIME_PATH = APP_CACHE_DIR / "idle-time.json"` (L26)
- var `DEFAULT_IDLE_DELAY_SECONDS = 300` (L28)
- var `DEFAULT_API_CALL_DELAY_MILLISECONDS = 100` (L29)
- var `DEFAULT_API_CALL_TIMEOUT_MILLISECONDS = 5000` (L30)
- var `DEFAULT_RETRY_AFTER_SECONDS = 3600` (L31)
- var `DEFAULT_GNOME_REFRESH_INTERVAL_SECONDS = 60` (L32)
- var `DEFAULT_BILLING_DATASET = "billing_data"` (L33)
- var `DEFAULT_COPILOT_EXTRA_PREMIUM_REQUEST_COST = 0.04` (L34)
- var `DEFAULT_CURRENCY_SYMBOL = "$"` (L35)
- var `DEFAULT_LOG_ENABLED = False` (L36)
- var `DEFAULT_DEBUG_ENABLED = False` (L37)
- var `LOG_TIMESTAMP_FORMAT = "%Y-%m-%d %H:%M:%S"` (L38)
- var `LOCK_POLL_INTERVAL_SECONDS = 0.25` (L40)
- var `LOCK_ACQUIRE_TIMEOUT_SECONDS = 5.0` (L41)
### class `class RuntimeConfig(BaseModel)` : BaseModel (L50-111)
- @brief Define runtime configuration component for refresh throttling, timeout, currency, and provider-activation controls.
- @details Encodes persisted CLI runtime controls used by `show` refresh logic, GNOME extension scheduling, per-provider currency symbol resolution, and provider enable/disable gating. Fields are validated with defaults that reduce rate-limit pressure. `api_call_delay_milliseconds` defaults to `100` ms inter-call spacing. `api_call_timeout_milliseconds` defaults to `5000` ms HTTP response timeout applied to all provider API calls via `httpx.AsyncClient(timeout=<value>/1000.0)`. `default_retry_after_seconds` defaults to `3600` seconds and is used when provider failure payloads explicitly mark `retry_after_unavailable=true`. `currency_symbols` maps provider name strings to currency symbols (`$`, `£`, `€`); missing entries default to `DEFAULT_CURRENCY_SYMBOL` at resolution time. `billing_data` stores the Google BigQuery dataset name used for GeminiAI billing export table discovery. `copilot_extra_premium_request_cost` stores the configured unit price (USD) for one Copilot premium request above included-plan quota. `enabled_providers` stores provider-keyed booleans; missing keys normalize to `true` via `resolve_enabled_providers(...)` for backward compatibility. `log_enabled` controls append logging to `~/.cache/aibar/aibar.log`. `debug_enabled` controls API debug-result logging and requires `log_enabled`. Optional GeminiAI field persists Google Cloud project identifier used by OAuth-backed Monitoring API fetch execution.
- @satisfies CTN-008
- @satisfies REQ-107
- @satisfies REQ-109
- @satisfies REQ-110
- @satisfies REQ-049
- @satisfies REQ-005
- @satisfies REQ-041
- @satisfies REQ-095
- @satisfies REQ-096
- @satisfies REQ-116
- @satisfies CTN-017
- @satisfies REQ-123
- @satisfies REQ-124
- @satisfies REQ-126
- @satisfies REQ-148

### class `class IdleTimeState(BaseModel)` : BaseModel (L114-126)
- @brief Define persisted idle-time entry for one provider.
- @details Stores provider-local last-success and idle-until timestamps in epoch-seconds and local-timezone ISO-8601 formats. Serialized as one value under provider key in `~/.cache/aibar/idle-time.json`.
- @satisfies CTN-009

### class `class LockAcquisitionTimeoutError(RuntimeError)` : RuntimeError (L129-135)
- @brief Define lock-acquisition timeout error for cache-file synchronization.
- @details Raised when lock-file acquisition for `cache.json` or `idle-time.json` remains blocked beyond the configured timeout window.
- @satisfies REQ-066

### fn `def _ensure_app_config_dir() -> None` `priv` (L139-146)
- @brief Define lock-acquisition timeout error for cache-file synchronization.
- @brief Ensure AIBar configuration directory exists before file persistence.
- @details Raised when lock-file acquisition for `cache.json` or `idle-time.json`
remains blocked beyond the configured timeout window.
- @details Creates `~/.config/aibar` recursively when missing. This function is called by env-file and runtime-config persistence helpers.
- @return {None} Function return value.
- @satisfies REQ-066

### fn `def _ensure_app_cache_dir() -> None` `priv` (L149-156)
- @brief Ensure AIBar cache directory exists before cache and idle-time persistence.
- @details Creates `~/.cache/aibar` recursively when missing. This function is called by CLI cache and idle-time persistence helpers.
- @return {None} Function return value.

### fn `def _runtime_log_path() -> Path` `priv` (L159-167)
- @brief Resolve runtime execution log file path.
- @details Produces deterministic path `~/.cache/aibar/aibar.log` under user cache directory for append-only execution logging.
- @return {Path} Absolute runtime log file path.
- @satisfies REQ-111

### fn `def _runtime_log_flags() -> tuple[bool, bool]` `priv` (L170-184)
- @brief Resolve persisted runtime log and debug flags.
- @details Loads runtime configuration and extracts `log_enabled` and `debug_enabled`; invalid or unreadable config yields `(False, False)`.
- @return {tuple[bool, bool]} Tuple `(log_enabled, debug_enabled)`.
- @satisfies REQ-107
- @satisfies REQ-109
- @satisfies REQ-110

### fn `def append_runtime_log_line(message: str, debug_only: bool = False) -> None` (L187-210)
- @brief Append one timestamped runtime log line.
- @details Writes `<timestamp> <message>` rows in append mode to `~/.cache/aibar/aibar.log` when `log_enabled` is true. Debug-only rows are emitted only when both `log_enabled` and `debug_enabled` are true.
- @param message {str} Runtime log message payload without trailing newline.
- @param debug_only {bool} True to gate emission on debug flag.
- @return {None} Function return value.
- @satisfies REQ-111
- @satisfies REQ-114

### fn `def append_runtime_log_separator() -> None` (L213-229)
- @brief Append one trailing empty line to runtime log.
- @details Emits one blank separator row in append mode when `log_enabled` is true to delimit consecutive execution blocks.
- @return {None} Function return value.
- @satisfies REQ-113

### fn `def _lock_file_path(target_path: Path) -> Path` `priv` (L232-241)
- @brief Resolve lock-file path for one cache artifact.
- @details Produces deterministic lock-file names under `~/.cache/aibar/` using `<filename>.lock` to coordinate cross-process read/write exclusion.
- @param target_path {Path} Cache file path guarded by lock.
- @return {Path} Absolute lock-file path.
- @satisfies REQ-066

### fn `def _blocking_file_lock(target_path: Path)` `priv` `@contextmanager` (L245-291)
- @brief Acquire and release blocking lock-file for cache artifact I/O.
- @details Uses atomic `O_CREAT|O_EXCL` lock-file creation. When lock-file already exists, polls every `250ms` until lock release, then acquires lock. Raises timeout error after `5s` blocked wait and appends timeout diagnostics to runtime log when logging is enabled. Always removes owned lock-file during exit.
- @param target_path {Path} Cache artifact path protected by this lock.
- @return {Iterator[None]} Context manager yielding while lock is held.
- @throws {LockAcquisitionTimeoutError} When lock remains blocked beyond timeout.
- @satisfies REQ-066
- @satisfies REQ-112

### fn `def _sanitize_cache_payload(payload: dict[str, Any]) -> dict[str, Any]` `priv` (L294-326)
- @brief Redact sensitive keys from cache payload before disk persistence.
- @details Recursively traverses dictionaries/lists and replaces values for case-insensitive key matches in `{token,key,secret,password,authorization}` with deterministic placeholder string `[REDACTED]`.
- @param payload {dict[str, Any]} Cache document containing `payload` and `status` sections.
- @return {dict[str, Any]} Sanitized deep-copy structure safe for persistence.
- @satisfies DES-004

### fn `def clean(value: Any) -> Any` (L306-324)
- @brief Redact sensitive keys from cache payload before disk persistence.
- @brief Apply recursive redaction to one JSON-compatible node.
- @details Recursively traverses dictionaries/lists and replaces values for
case-insensitive key matches in `{token,key,secret,password,authorization}`
with deterministic placeholder string `[REDACTED]`.
- @details Preserves structural type (dict/list/scalar) while replacing values of sensitive keys with `[REDACTED]`.
- @param payload {dict[str, Any]} Cache document containing `payload` and `status` sections.
- @param value {Any} JSON-like node to sanitize.
- @return {dict[str, Any]} Sanitized deep-copy structure safe for persistence.
- @return {Any} Sanitized node.
- @satisfies DES-004

### fn `def load_runtime_config() -> RuntimeConfig` (L329-343)
- @brief Load runtime refresh configuration from disk with schema validation.
- @details Reads `~/.config/aibar/config.json`, validates fields against `RuntimeConfig`, and returns defaults when file is missing or invalid.
- @return {RuntimeConfig} Validated runtime configuration payload.
- @satisfies CTN-008

### fn `def _fsync_directory(directory: Path) -> None` `priv` (L346-367)
- @brief Flush directory metadata entries to persistent storage.
- @details Opens the directory read-only (adding `O_DIRECTORY` when the platform exposes it) and calls `os.fsync` so a preceding `os.replace` survives a crash. Platforms rejecting directory fsync are tolerated because the file-level flush already completed.
- @param directory {Path} Directory whose entries must be durable.
- @return {None} Function return value.
- @satisfies REQ-212

### fn `def write_json_document_atomic(target_path: Path, document: dict[str, Any]) -> None` (L370-412)
- @brief Persist a JSON document atomically with durability safeguards.
- @details Serializes `document` as pretty-printed UTF-8 JSON into a temporary file created in the target directory, flushes and fsyncs it, copies the mode of an existing target (or applies `0o600` for a new file), atomically replaces the target, and fsyncs the directory. A failure removes the temporary file so the previous target content survives unchanged.
- @param target_path {Path} JSON document destination path.
- @param document {dict[str, Any]} JSON-serializable mapping to persist.
- @return {None} Function return value.
- @throws {OSError} Propagates filesystem failures after cleanup.
- @satisfies REQ-212
- @satisfies REQ-213
- @satisfies REQ-214

### fn `def save_runtime_config(runtime_config: RuntimeConfig) -> None` (L415-430)
- @brief Persist runtime refresh configuration to disk.
- @details Serializes `RuntimeConfig` to `~/.config/aibar/config.json` as stable pretty-printed JSON (`indent=2`) through the shared atomic JSON writer so partial writes can never corrupt the persisted configuration.
- @param runtime_config {RuntimeConfig} Validated runtime configuration model.
- @return {None} Function return value.
- @satisfies CTN-008
- @satisfies CTN-017
- @satisfies REQ-212

### fn `def resolve_enabled_providers(runtime_config: RuntimeConfig | None = None,) -> dict[str, bool]` (L433-454)
- @brief Resolve normalized provider-enable flags from runtime configuration.
- @details Produces a provider-keyed boolean map for all `ProviderName` values. Missing `enabled_providers` keys normalize to `True` to preserve backward compatibility with pre-flag config documents. Time complexity O(P). Space complexity O(P), where P is provider count.
- @param runtime_config {RuntimeConfig | None} Optional preloaded runtime configuration.
- @return {dict[str, bool]} Provider-keyed enabled-state mapping for all providers.
- @satisfies CTN-017
- @satisfies REQ-123
- @satisfies REQ-124
- @satisfies REQ-126

### fn `def load_cli_cache() -> dict[str, Any] | None` (L457-481)
- @brief Load CLI cache payload from disk.
- @details Reads `~/.cache/aibar/cache.json` and returns parsed object only when payload root is a JSON object with canonical cache sections.
- @return {dict[str, Any] | None} Parsed cache payload or None if unavailable.
- @satisfies CTN-004
- @satisfies REQ-047
- @satisfies REQ-066
- @satisfies REQ-112

### fn `def resolve_currency_symbol(raw: dict[str, Any] | None, provider_name: str) -> str` (L484-513)
- @brief Resolve currency symbol for a provider result from API response or config.
- @details Extraction priority: 1. `raw["currency"]` field: if a recognized symbol (`$`, `£`, `€`) → use directly; if an ISO-4217 code (`USD`, `GBP`, `EUR`) → map to symbol. 2. `RuntimeConfig.currency_symbols[provider_name]` configured default. 3. `DEFAULT_CURRENCY_SYMBOL` (`"$"`) as final fallback.
- @param raw {dict[str, Any] | None} Raw API response dict from the provider fetch call, or None.
- @param provider_name {str} Provider name string key (e.g. `"codex"`, `"openai"`).
- @return {str} Resolved currency symbol; always a member of `VALID_CURRENCY_SYMBOLS`.
- @satisfies REQ-050

### fn `def save_cli_cache(payload: dict[str, Any]) -> None` (L516-540)
- @brief Persist canonical cache document to disk.
- @details Redacts sensitive keys from nested raw payload objects, then writes sanitized cache document to `~/.cache/aibar/cache.json` using pretty-printed JSON (`indent=2`) preserving `payload` and `status` sections.
- @param payload {dict[str, Any]} Canonical cache document.
- @return {None} Function return value.
- @satisfies CTN-004
- @satisfies DES-004
- @satisfies REQ-044
- @satisfies REQ-045
- @satisfies REQ-046
- @satisfies REQ-047
- @satisfies REQ-066
- @satisfies REQ-112

### fn `def build_idle_time_state(last_success_at: datetime, idle_until: datetime) -> IdleTimeState` (L543-575)
- @brief Build provider-local idle-time entry from UTC-compatible datetimes.
- @details Normalizes timestamps to UTC for epoch conversion, then emits human-readable ISO-8601 values in runtime local timezone for deterministic parity with CLI/GNOME freshness rendering.
- @param last_success_at {datetime} Last successful refresh timestamp.
- @param idle_until {datetime} Timestamp until provider refresh remains gated.
- @return {IdleTimeState} Normalized provider idle-time entry.
- @satisfies CTN-009

### fn `def load_idle_time() -> dict[str, IdleTimeState]` (L578-606)
- @brief Load provider-keyed idle-time state from disk.
- @details Reads `~/.cache/aibar/idle-time.json` and validates each provider value as `IdleTimeState`. Invalid provider entries are ignored. Missing or unreadable payloads return an empty map.
- @return {dict[str, IdleTimeState]} Provider-keyed idle-time state map.
- @satisfies CTN-009
- @satisfies REQ-066

### fn `def save_idle_time(idle_time_by_provider: dict[str, IdleTimeState],) -> dict[str, IdleTimeState]` (L609-642)
- @brief Persist provider-keyed idle-time state map.
- @details Validates each provider entry, serializes canonical epoch and ISO-8601 fields, and writes `~/.cache/aibar/idle-time.json` in pretty-printed JSON. Invalid map entries are skipped.
- @param idle_time_by_provider {dict[str, IdleTimeState]} Provider-keyed idle-time map.
- @return {dict[str, IdleTimeState]} Persisted provider-keyed idle-time map.
- @satisfies CTN-009
- @satisfies REQ-066

### fn `def remove_idle_time_file() -> None` (L645-658)
- @brief Remove persisted idle-time state file if present.
- @details Deletes `~/.cache/aibar/idle-time.json` to force immediate refresh behavior on subsequent `show` execution.
- @return {None} Function return value.
- @satisfies REQ-039
- @satisfies REQ-066

### fn `def get_api_call_timeout_seconds() -> float` (L661-675)
- @brief Resolve HTTP response timeout in seconds from runtime configuration.
- @details Reads `api_call_timeout_milliseconds` from `RuntimeConfig` and converts to seconds. Returns `DEFAULT_API_CALL_TIMEOUT_MILLISECONDS / 1000.0` when configuration is missing or invalid.
- @return {float} HTTP response timeout in seconds (>= 0.001).
- @satisfies REQ-095
- @satisfies CTN-003

### fn `def load_env_file() -> dict[str, str]` (L678-694)
- @brief Execute load env file.
- @details Applies load env file logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
- @return {dict[str, str]} Function return value.

### fn `def write_env_file(updates: dict[str, str]) -> None` (L697-734)
- @brief Execute write env file.
- @details Applies write env file logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
- @param updates {dict[str, str]} Input parameter `updates`.
- @return {None} Function return value.

### class `class Config` (L737-943)
- @brief Define config component.
- @details Encapsulates config state and operations for AIBar runtime flows with deterministic behavior and explicit interfaces.
- fn `def get_token(self, provider: ProviderName) -> str | None` (L805-838)
  - @brief Define config component.
  - @brief Execute get token.
  - @details Encapsulates config state and operations for AIBar runtime flows with deterministic behavior and explicit interfaces.
  - @details Applies get token logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
  - @param provider {ProviderName} Input parameter `provider`.
  - @return {str | None} Function return value.
- fn `def is_provider_configured(self, provider: ProviderName) -> bool` (L840-874)
  - @brief Execute is provider configured.
  - @details Applies is provider configured logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
  - @param provider {ProviderName} Input parameter `provider`.
  - @return {bool} Function return value.
- fn `def get_provider_status(self, provider: ProviderName) -> dict[str, Any]` (L876-899)
  - @brief Execute get provider status.
  - @details Applies get provider status logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
  - @param provider {ProviderName} Input parameter `provider`.
  - @return {dict[str, Any]} Function return value.
- fn `def get_all_provider_status(self) -> list[dict[str, Any]]` (L901-907)
  - @brief Execute get all provider status.
  - @details Applies get all provider status logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
  - @return {list[dict[str, Any]]} Function return value.
- fn `def _get_token_preview(self, provider: ProviderName) -> str | None` `priv` (L909-919)
  - @brief Execute get token preview.
  - @details Applies get token preview logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
  - @param provider {ProviderName} Input parameter `provider`.
  - @return {str | None} Function return value.
- fn `def get_env_var_help(self) -> str` (L921-943)
  - @brief Execute get env var help.
  - @details Applies get env var help logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
  - @return {str} Function return value.

## Symbol Index
|Symbol|Kind|Vis|Lines|Sig|
|---|---|---|---|---|
|`APP_CONFIG_DIR`|var|pub|21||
|`APP_CACHE_DIR`|var|pub|22||
|`ENV_FILE_PATH`|var|pub|23||
|`RUNTIME_CONFIG_PATH`|var|pub|24||
|`CACHE_FILE_PATH`|var|pub|25||
|`IDLE_TIME_PATH`|var|pub|26||
|`DEFAULT_IDLE_DELAY_SECONDS`|var|pub|28||
|`DEFAULT_API_CALL_DELAY_MILLISECONDS`|var|pub|29||
|`DEFAULT_API_CALL_TIMEOUT_MILLISECONDS`|var|pub|30||
|`DEFAULT_RETRY_AFTER_SECONDS`|var|pub|31||
|`DEFAULT_GNOME_REFRESH_INTERVAL_SECONDS`|var|pub|32||
|`DEFAULT_BILLING_DATASET`|var|pub|33||
|`DEFAULT_COPILOT_EXTRA_PREMIUM_REQUEST_COST`|var|pub|34||
|`DEFAULT_CURRENCY_SYMBOL`|var|pub|35||
|`DEFAULT_LOG_ENABLED`|var|pub|36||
|`DEFAULT_DEBUG_ENABLED`|var|pub|37||
|`LOG_TIMESTAMP_FORMAT`|var|pub|38||
|`LOCK_POLL_INTERVAL_SECONDS`|var|pub|40||
|`LOCK_ACQUIRE_TIMEOUT_SECONDS`|var|pub|41||
|`RuntimeConfig`|class|pub|50-111|class RuntimeConfig(BaseModel)|
|`IdleTimeState`|class|pub|114-126|class IdleTimeState(BaseModel)|
|`LockAcquisitionTimeoutError`|class|pub|129-135|class LockAcquisitionTimeoutError(RuntimeError)|
|`_ensure_app_config_dir`|fn|priv|139-146|def _ensure_app_config_dir() -> None|
|`_ensure_app_cache_dir`|fn|priv|149-156|def _ensure_app_cache_dir() -> None|
|`_runtime_log_path`|fn|priv|159-167|def _runtime_log_path() -> Path|
|`_runtime_log_flags`|fn|priv|170-184|def _runtime_log_flags() -> tuple[bool, bool]|
|`append_runtime_log_line`|fn|pub|187-210|def append_runtime_log_line(message: str, debug_only: boo...|
|`append_runtime_log_separator`|fn|pub|213-229|def append_runtime_log_separator() -> None|
|`_lock_file_path`|fn|priv|232-241|def _lock_file_path(target_path: Path) -> Path|
|`_blocking_file_lock`|fn|priv|245-291|def _blocking_file_lock(target_path: Path)|
|`_sanitize_cache_payload`|fn|priv|294-326|def _sanitize_cache_payload(payload: dict[str, Any]) -> d...|
|`clean`|fn|pub|306-324|def clean(value: Any) -> Any|
|`load_runtime_config`|fn|pub|329-343|def load_runtime_config() -> RuntimeConfig|
|`_fsync_directory`|fn|priv|346-367|def _fsync_directory(directory: Path) -> None|
|`write_json_document_atomic`|fn|pub|370-412|def write_json_document_atomic(target_path: Path, documen...|
|`save_runtime_config`|fn|pub|415-430|def save_runtime_config(runtime_config: RuntimeConfig) ->...|
|`resolve_enabled_providers`|fn|pub|433-454|def resolve_enabled_providers(runtime_config: RuntimeConf...|
|`load_cli_cache`|fn|pub|457-481|def load_cli_cache() -> dict[str, Any] | None|
|`resolve_currency_symbol`|fn|pub|484-513|def resolve_currency_symbol(raw: dict[str, Any] | None, p...|
|`save_cli_cache`|fn|pub|516-540|def save_cli_cache(payload: dict[str, Any]) -> None|
|`build_idle_time_state`|fn|pub|543-575|def build_idle_time_state(last_success_at: datetime, idle...|
|`load_idle_time`|fn|pub|578-606|def load_idle_time() -> dict[str, IdleTimeState]|
|`save_idle_time`|fn|pub|609-642|def save_idle_time(idle_time_by_provider: dict[str, IdleT...|
|`remove_idle_time_file`|fn|pub|645-658|def remove_idle_time_file() -> None|
|`get_api_call_timeout_seconds`|fn|pub|661-675|def get_api_call_timeout_seconds() -> float|
|`load_env_file`|fn|pub|678-694|def load_env_file() -> dict[str, str]|
|`write_env_file`|fn|pub|697-734|def write_env_file(updates: dict[str, str]) -> None|
|`Config`|class|pub|737-943|class Config|
|`Config.get_token`|fn|pub|805-838|def get_token(self, provider: ProviderName) -> str | None|
|`Config.is_provider_configured`|fn|pub|840-874|def is_provider_configured(self, provider: ProviderName) ...|
|`Config.get_provider_status`|fn|pub|876-899|def get_provider_status(self, provider: ProviderName) -> ...|
|`Config.get_all_provider_status`|fn|pub|901-907|def get_all_provider_status(self) -> list[dict[str, Any]]|
|`Config._get_token_preview`|fn|priv|909-919|def _get_token_preview(self, provider: ProviderName) -> s...|
|`Config.get_env_var_help`|fn|pub|921-943|def get_env_var_help(self) -> str|


---

# config_cli.py | Python | 1569L | 71 symbols | 15 imports | 56 comments
> Path: `src/aibar/aibar/config_cli.py`
- @brief Schema-driven configuration CLI subsystem for aibar.
- @details Defines the single canonical configuration schema, canonical path
resolution, typed value parsing and validation, atomic persistence, and the one
deterministic tree/table renderer shared by `--print` and `--info`. All output
is English and every published example is derived from the schema table, so the
schema, CLI behavior, and schema documentation cannot diverge.
- @satisfies REQ-200
- @satisfies REQ-222
- @satisfies REQ-235
- @satisfies REQ-238

## Imports
```
import copy
import json
import math
import shlex
import sys
import unicodedata
from collections.abc import Sequence
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import Any, BinaryIO, TextIO
from pydantic import ValidationError
from aibar import config as config_module
from aibar.config import RuntimeConfig, write_json_document_atomic
from aibar.providers.base import ProviderName
```

## Definitions

- var `TREE_VERTICAL = "│"` (L34)
- var `TREE_BRANCH = "├── "` (L35)
- var `TREE_LAST = "└── "` (L36)
- var `TREE_INDENT = "    "` (L37)
- var `TREE_CONTINUE = "│   "` (L38)
- var `VIRTUAL_ROOT_LABEL = "Application_Configuration"` (L41)
- var `ROOT_PRINT_HEADING = f"{VIRTUAL_ROOT_LABEL} - Current configuration"` (L42)
- var `ROOT_INFO_HEADING = f"{VIRTUAL_ROOT_LABEL} - Configuration schema"` (L43)
- var `RESERVED_ARRAY_OPERATION_TOKENS = frozenset({"append", "+", "insert"})` (L47)
### class `class ConfigCliError(Exception)` : Exception (L52-60)
- @brief Report one user-facing configuration CLI failure.
- @details Carries a deterministic English diagnostic that callers route to stderr before exiting with status 1. Invalid paths, invalid values, invalid documents, and persistence failures all use this single error type.
- @satisfies REQ-202
- @satisfies REQ-217

### class `class ConfigParamKind(str, Enum)` : str, Enum (L64-79)
- @brief Report one user-facing configuration CLI failure.
- @brief Enumerate the schema value kinds supported by the configuration CLI.
- @details Carries a deterministic English diagnostic that callers route to
stderr before exiting with status 1. Invalid paths, invalid values, invalid
documents, and persistence failures all use this single error type.
- @details `MAP` denotes a dynamic `Map[String, Value]` parameter; `SELECTION` denotes one value drawn from a closed domain; the remaining members denote primitive scalar parameters.
- @satisfies REQ-202
- @satisfies REQ-217
- @satisfies REQ-201
- var `INTEGER = "integer"` (L73)
  - @brief Enumerate the schema value kinds supported by the configuration CLI.
  - @details `MAP` denotes a dynamic `Map[String, Value]` parameter; `SELECTION`
denotes one value drawn from a closed domain; the remaining members denote
primitive scalar parameters.
  - @satisfies REQ-201
- var `FLOAT = "float"` (L74)
- var `BOOLEAN = "boolean"` (L75)
- var `STRING = "string"` (L76)
- var `OPTIONAL_STRING = "optional_string"` (L77)
- var `SELECTION = "selection"` (L78)
- var `MAP = "map"` (L79)

### class `class ConfigNodeKind(str, Enum)` : str, Enum (L82-91)
- @brief Enumerate configuration tree node kinds.
- @details Only `SECTION` nodes carry a `[Path: ...]` badge; `PARAMETER` nodes carry a value or schema heading.
- @satisfies REQ-222
- var `SECTION = "section"` (L90)
  - @brief Enumerate configuration tree node kinds.
  - @details Only `SECTION` nodes carry a `[Path: ...]` badge; `PARAMETER` nodes
carry a value or schema heading.
  - @satisfies REQ-222
- var `PARAMETER = "parameter"` (L91)

### class `class ConfigParamSpec` `@dataclass(frozen=True)` (L102-158)
- @brief Describe one `RuntimeConfig` field for every configuration CLI surface.
- @details Single source for path tokens, description text, constraint labels, `--set` examples, map action examples, and selection domains. Defaults are resolved from `RuntimeConfig` model fields by `field_default(...)` so the schema, validation, rendering, and `--info` documentation cannot diverge.
- @satisfies REQ-235
- fn `def type_label(self) -> str` (L126-158)
  - @brief Render the constraint label used inside `--info` headings.
  - @details Derives the label from the declared constraint fields so a constraint edit automatically updates the published documentation.
  - @return {str} Type-and-constraints label text.
  - @satisfies REQ-231
  - @satisfies REQ-235

### class `class ResolvedConfigPath` `@dataclass(frozen=True)` (L291-311)
- @brief Represent one resolved canonical configuration path.
- @details Carries the addressed schema parameter and the optional dynamic map key so callers never re-parse display text.
- @satisfies REQ-201
- fn `def canonical_path(self) -> str` (L303-311)
  - @brief Render the canonical colon-separated path of the resolved target.
  - @return {str} Canonical path text.
  - @satisfies REQ-201

### class `class ConfigTreeNode` `@dataclass(frozen=True)` (L315-347)
- @brief Represent one real configuration tree node.
- @details `heading` is one logical line rendered after the structural marker; `details` are attached metadata/table lines rendered with the node detail prefix; `children` are real configuration nodes only.
- @satisfies REQ-222
- @satisfies REQ-227
- fn `def __post_init__(self) -> None` `priv` (L332-347)
  - @brief Represent one real configuration tree node.
  - @brief Reject tree text that would break the one-line-per-node contract.
  - @details `heading` is one logical line rendered after the structural marker;
`details` are attached metadata/table lines rendered with the node detail
prefix; `children` are real configuration nodes only.
  - @details Raises when a heading or detail line embeds a newline, carriage return, tab, or ANSI escape so structural output can never be corrupted by configuration values.
  - @throws {ValueError} When structural text contains a control character.
  - @satisfies REQ-222
  - @satisfies REQ-227
  - @satisfies REQ-227

### fn `def field_default(key: str) -> Any` (L350-361)
- @brief Resolve the declared schema default of one configuration field.
- @details Reads the `RuntimeConfig` model field default (calling a factory when declared) so defaults have exactly one source of truth.
- @param key {str} `RuntimeConfig` field name.
- @return {Any} Declared default value.
- @satisfies REQ-209
- @satisfies REQ-235

### fn `def _verify_schema_alignment() -> None` `priv` (L364-382)
- @brief Verify the CLI schema table matches the `RuntimeConfig` model.
- @details Raises at import time when the schema table omits, reorders, or adds fields relative to `RuntimeConfig`, and validates every declared default against its own schema rules.
- @return {None} Function return value.
- @throws {RuntimeError} When schema fields and model fields diverge.
- @satisfies REQ-236

### fn `def _verify_single_line(text: str) -> str` `priv` (L385-399)
- @brief Reject multi-line or control-character text in one output line.
- @param text {str} Candidate output line.
- @return {str} Unmodified text when clean.
- @throws {ConfigCliError} When the text embeds a forbidden character.
- @satisfies REQ-227

### fn `def _split_path_tokens(path_text: str) -> list[str]` `priv` (L402-431)
- @brief Split one canonical configuration path into validated tokens.
- @details Rejects empty paths, empty tokens, virtual-root tokens, and reserved array-operation tokens before schema resolution runs.
- @param path_text {str} Canonical colon-separated path text.
- @return {list[str]} Validated path tokens.
- @throws {ConfigCliError} When the path grammar is violated.
- @satisfies REQ-202
- @satisfies REQ-203
- @satisfies REQ-204

### fn `def resolve_config_path(path_text: str) -> ResolvedConfigPath` (L434-472)
- @brief Resolve one canonical path against the configuration schema.
- @details Accepts `<Field>` for any parameter and `<Field>:<Key>` only for dynamic map parameters. Map keys are exact, case-sensitive JSON object keys and MUST NOT contain `:` because the colon separates path tokens.
- @param path_text {str} Canonical colon-separated path text.
- @return {ResolvedConfigPath} Resolved schema parameter and optional map key.
- @throws {ConfigCliError} When a token is unknown, surplus, or unusable.
- @satisfies REQ-201
- @satisfies REQ-202

### fn `def render_json_value(value: Any) -> str` (L475-485)
- @brief Render one configuration value as a JSON literal.
- @details Strings become JSON-quoted strings so newlines and control characters render as visible escapes; numbers, booleans, null, arrays, and objects render as JSON literals.
- @param value {Any} JSON-compatible value.
- @return {str} JSON literal text.
- @satisfies REQ-228

### fn `def format_cli_argument(value: Any) -> str` (L488-497)
- @brief Render one value as a shell-safe `--set` argument.
- @details Encodes the value as JSON and applies POSIX shell quoting so the published command is copy/paste executable for every value shape.
- @param value {Any} JSON-compatible value.
- @return {str} Shell-quoted JSON argument text.
- @satisfies REQ-235

### fn `def format_set_command(path_text: str, value: Any) -> str` (L500-508)
- @brief Build one copyable `--set` command for a canonical path.
- @param path_text {str} Canonical path text.
- @param value {Any} Schema-valid example value.
- @return {str} Copyable command text starting with `--set`.
- @satisfies REQ-235

### fn `def format_unset_command(path_text: str) -> str` (L511-518)
- @brief Build one copyable `--unset` command for a canonical path.
- @param path_text {str} Canonical path text.
- @return {str} Copyable command text starting with `--unset`.
- @satisfies REQ-235

### fn `def display_width(text: str) -> int` (L521-538)
- @brief Measure the terminal display width of one already-escaped text.
- @details Counts East-Asian wide and fullwidth characters as two cells and ignores combining marks so table borders stay aligned for Unicode data.
- @param text {str} Escaped cell text without control characters.
- @return {int} Display width in terminal cells.
- @satisfies REQ-234

### fn `def format_config_table(headers: Sequence[str], rows: Sequence[Sequence[str]]) -> tuple[str, ...]` (L541-587)
- @brief Render one rectangular box-drawing table with rounded borders.
- @details Column widths are measured from the header and every escaped cell, then shared by all border and row lines so the rounded corners `╭`, `╮`, `╰`, `╯`, the vertical `│`, the top/bottom junctions `┬`/`┴`, and the double-line separator junction `╪` align on one boundary set. The header row is separated from body rows by the double-line separator border `╞` + `═` fills + `╪` junctions + `╡` (REQ-268); top and bottom borders use `─` fills (REQ-267). Every line is a single logical line that the tree renderer prefixes with the owner detail prefix.
- @param headers {Sequence[str]} Column header texts.
- @param rows {Sequence[Sequence[str]]} Escaped cell rows, one entry per column.
- @return {tuple[str, ...]} Table lines from top border to bottom border.
- @throws {ValueError} When a row does not match the header column count.
- @satisfies REQ-233
- @satisfies REQ-234
- @satisfies REQ-267
- @satisfies REQ-268

### fn `def render_cells(cells: Sequence[str]) -> str` (L572-577)
- @brief Render one rectangular box-drawing table with rounded borders.
- @details Column widths are measured from the header and every escaped cell,
then shared by all border and row lines so the rounded corners `╭`, `╮`,
`╰`, `╯`, the vertical `│`, the top/bottom junctions `┬`/`┴`, and the
double-line separator junction `╪` align on one boundary set. The header
row is separated from body rows by the double-line separator border
`╞` + `═` fills + `╪` junctions + `╡` (REQ-268); top and bottom borders
use `─` fills (REQ-267). Every line is a single logical line that the
tree renderer prefixes with the owner detail prefix.
- @param headers {Sequence[str]} Column header texts.
- @param rows {Sequence[Sequence[str]]} Escaped cell rows, one entry per column.
- @return {tuple[str, ...]} Table lines from top border to bottom border.
- @throws {ValueError} When a row does not match the header column count.
- @satisfies REQ-233
- @satisfies REQ-234
- @satisfies REQ-267
- @satisfies REQ-268

### fn `def render_border(left: str, junction: str, right: str, fill: str = "─") -> str` (L579-581)

### fn `def validate_schema_value(spec: ConfigParamSpec, value: Any, *, path_label: str) -> None` (L590-636)
- @brief Validate one configuration value against its schema parameter.
- @details Map values are validated as JSON objects with string keys and per-entry value domains; scalar values are validated by type, minimum, non-empty, and selection-domain constraints.
- @param spec {ConfigParamSpec} Schema parameter declaration.
- @param value {Any} Candidate decoded value.
- @param path_label {str} Canonical path used inside diagnostics.
- @return {None} Function return value.
- @throws {ConfigCliError} When the value violates the declared constraints.
- @satisfies REQ-208
- @satisfies REQ-212

### fn `def _validate_scalar_value(spec: ConfigParamSpec, kind: ConfigParamKind, value: Any, *, path_label: str,) -> None` `priv` (L639-710)
- @brief Validate one scalar value against a schema kind.
- @param spec {ConfigParamSpec} Schema parameter supplying constraints.
- @param kind {ConfigParamKind} Scalar kind to enforce.
- @param value {Any} Candidate decoded value.
- @param path_label {str} Canonical path used inside diagnostics.
- @return {None} Function return value.
- @throws {ConfigCliError} When the value violates the declared constraints.
- @satisfies REQ-212

### fn `def validate_config_document(document: Any) -> None` (L713-744)
- @brief Validate one complete configuration document against the schema.
- @details Rejects non-object roots, fields absent from `RuntimeConfig`, and values violating declared constraints, then confirms the document against the `RuntimeConfig` model. Missing fields are accepted because defaults apply at load time.
- @param document {Any} Decoded configuration document.
- @return {None} Function return value.
- @throws {ConfigCliError} When the document is not schema-valid.
- @satisfies REQ-208
- @satisfies REQ-209

### fn `def configuration_file_path() -> Path` (L747-756)
- @brief Resolve the global configuration file path.
- @details Resolves the module-level `RUNTIME_CONFIG_PATH` at call time so the configuration CLI always targets `~/.config/aibar/config.json`; the application defines no project-local configuration layer.
- @return {Path} Absolute global configuration file path.
- @satisfies REQ-205

### fn `def display_configuration_path(path: Path) -> str` (L759-770)
- @brief Render one configuration path with a `~` home abbreviation.
- @param path {Path} Absolute configuration path.
- @return {str} Display path text.
- @satisfies REQ-238

### fn `def schema_default_document() -> dict[str, Any]` (L773-781)
- @brief Build the default configuration document from the schema.
- @details Uses `RuntimeConfig` model defaults so bootstrap content matches the canonical schema exactly.
- @return {dict[str, Any]} JSON-compatible default document.
- @satisfies REQ-206

### fn `def load_config_document(*, create_if_missing: bool) -> dict[str, Any]` (L784-824)
- @brief Load and strictly validate the global configuration document.
- @details Creates the configuration directory and file from schema defaults only when the file is absent and `create_if_missing` is true. Unparsable JSON, non-object roots, and schema-invalid documents raise instead of being rewritten.
- @param create_if_missing {bool} Bootstrap the file when it is missing.
- @return {dict[str, Any]} Validated configuration document.
- @throws {ConfigCliError} When the file is missing or not schema-valid.
- @satisfies REQ-206
- @satisfies REQ-207
- @satisfies REQ-208

### fn `def get_config_value(document: dict[str, Any], resolved: ResolvedConfigPath) -> Any` (L827-849)
- @brief Read one value addressed by a resolved canonical path.
- @details Fields absent from the document resolve to schema defaults; a map key absent from the stored map is a path error.
- @param document {dict[str, Any]} Validated configuration document.
- @param resolved {ResolvedConfigPath} Resolved canonical path.
- @return {Any} Addressed value.
- @throws {ConfigCliError} When the map key is not set.
- @satisfies REQ-202
- @satisfies REQ-209

### fn `def _parse_json_text(raw_value: str) -> tuple[bool, Any]` `priv` (L852-862)
- @brief Attempt to decode one CLI value as JSON.
- @param raw_value {str} Raw CLI argument text.
- @return {tuple[bool, Any]} Pair `(is_json, decoded_value)`.
- @satisfies REQ-210

### fn `def parse_cli_value(resolved: ResolvedConfigPath, raw_value: str) -> Any` (L865-930)
- @brief Parse one CLI value into the schema type of its target path.
- @details JSON-parseable input must already match the target type. Non-JSON text is accepted as a literal string only for `String` and `Optional[String]` targets. Whole-map targets require one JSON object.
- @param resolved {ResolvedConfigPath} Resolved canonical path.
- @param raw_value {str} Raw CLI argument text.
- @return {Any} Typed schema value.
- @throws {ConfigCliError} When parsing or type-checking fails.
- @satisfies REQ-210
- @satisfies REQ-211

### fn `def set_config_value(document: dict[str, Any], resolved: ResolvedConfigPath, raw_value: str) -> dict[str, Any]` (L933-959)
- @brief Apply one `--set` mutation to a copy of the configuration document.
- @details Parses the CLI value into the schema type, replaces the addressed field or map entry, and validates the complete candidate document before it is returned for persistence.
- @param document {dict[str, Any]} Validated configuration document.
- @param resolved {ResolvedConfigPath} Resolved canonical path.
- @param raw_value {str} Raw CLI argument text.
- @return {dict[str, Any]} Validated candidate document.
- @throws {ConfigCliError} When parsing or validation fails.
- @satisfies REQ-208
- @satisfies REQ-221

### fn `def unset_config_value(document: dict[str, Any], resolved: ResolvedConfigPath) -> tuple[dict[str, Any], bool]` (L962-994)
- @brief Apply one `--unset` mutation to a copy of the configuration document.
- @details Field resets remove the addressed field so schema defaults apply; map resets delete exactly the addressed map key. Missing fields are a no-op, while missing map keys are rejected.
- @param document {dict[str, Any]} Validated configuration document.
- @param resolved {ResolvedConfigPath} Resolved canonical path.
- @return {tuple[dict[str, Any], bool]} Candidate document plus change flag.
- @throws {ConfigCliError} When the addressed map key is absent.
- @satisfies REQ-219
- @satisfies REQ-220

### fn `def _persist_config_document(document: dict[str, Any]) -> None` `priv` (L997-1012)
- @brief Persist one validated configuration document atomically.
- @param document {dict[str, Any]} Validated configuration document.
- @return {None} Function return value.
- @throws {ConfigCliError} When the atomic write fails.
- @satisfies REQ-212
- @satisfies REQ-214

### fn `def format_print_parameter(document: dict[str, Any], spec: ConfigParamSpec) -> ConfigTreeNode` (L1015-1072)
- @brief Build one `--print` node for a configuration parameter.
- @details Scalars render as JSON literals with a default/custom status suffix. Dynamic maps render an entry-count summary with a `Key | Value` table, or an actionable empty-map hint without any table.
- @param document {dict[str, Any]} Validated configuration document.
- @param spec {ConfigParamSpec} Schema parameter declaration.
- @return {ConfigTreeNode} Parameter node with attached detail lines.
- @satisfies REQ-228
- @satisfies REQ-229
- @satisfies REQ-230

### fn `def build_print_tree(document: dict[str, Any], path_text: str | None = None) -> ConfigTreeNode` (L1075-1116)
- @brief Build the `--print` display tree for a whole document or one path.
- @details With no path the virtual root renders every schema parameter in declaration order. With a path the addressed parameter (or map entry) is the marker-free display root without invented ancestors.
- @param document {dict[str, Any]} Validated configuration document.
- @param path_text {str | None} Optional canonical path selector.
- @return {ConfigTreeNode} Display root node.
- @throws {ConfigCliError} When the selected path is invalid.
- @satisfies REQ-223
- @satisfies REQ-226

### fn `def _selection_rows(spec: ConfigParamSpec) -> tuple[tuple[str, str, str], ...]` `priv` (L1119-1135)
- @brief Build `Allowed Values` rows for one selection domain.
- @param spec {ConfigParamSpec} Map parameter carrying the selection domain.
- @return {tuple[tuple[str, str, str], ...]} Value, default marker, and meaning.
- @satisfies REQ-232

### fn `def format_selection_state_table(spec: ConfigParamSpec, current_value: Any) -> tuple[str, ...]` (L1138-1158)
- @brief Render the `Sel | Value` table for one selection-typed value.
- @details Marks exactly one row with `[*]` for the active selection and every remaining domain member with `[ ]`, using the shared measured table formatter.
- @param spec {ConfigParamSpec} Schema parameter carrying the selection domain.
- @param current_value {Any} Currently stored selection value.
- @return {tuple[str, ...]} Table lines for the attached detail block.
- @satisfies REQ-232

### fn `def build_info_parameter(spec: ConfigParamSpec) -> ConfigTreeNode` (L1161-1217)
- @brief Build one `--info` node documenting a configuration parameter.
- @details Emits the typed heading plus attached `Default`, `Set cmd`, `Reset cmd`/map action, and selection-domain detail lines, all with complete canonical paths and schema-derived valid examples.
- @param spec {ConfigParamSpec} Schema parameter declaration.
- @return {ConfigTreeNode} Documentation node with attached detail lines.
- @satisfies REQ-231
- @satisfies REQ-232
- @satisfies REQ-235

### fn `def build_info_map_key(resolved: ResolvedConfigPath) -> ConfigTreeNode` (L1220-1265)
- @brief Build one `--info` node documenting a dynamic map key.
- @details Documents the resolved map-entry domain, its effective fallback, and the copyable `--set`/`--unset` commands for the concrete key.
- @param resolved {ResolvedConfigPath} Resolved canonical map-entry path.
- @return {ConfigTreeNode} Documentation node with attached detail lines.
- @satisfies REQ-223
- @satisfies REQ-231

### fn `def build_info_tree(path_text: str | None = None) -> ConfigTreeNode` (L1268-1291)
- @brief Build the `--info` display tree for the whole schema or one path.
- @details Uses the same node model as `--print`; only the heading and detail formatters differ. A requested path becomes the marker-free display root.
- @param path_text {str | None} Optional canonical path selector.
- @return {ConfigTreeNode} Documentation root node.
- @throws {ConfigCliError} When the selected path is invalid.
- @satisfies REQ-222
- @satisfies REQ-223

### fn `def render_config_tree(root: ConfigTreeNode) -> tuple[str, ...]` (L1294-1314)
- @brief Render one configuration tree into deterministic output lines.
- @details Implements the normative prefix algorithm: the display root has no marker, every real node has exactly one `├── ` or `└── ` marker preceded by one ancestor segment per ancestor with a later sibling, and every attached detail line uses the owner ancestor segments plus one own continuation segment. Table lines are details and never add a structural depth.
- @param root {ConfigTreeNode} Display root node.
- @return {tuple[str, ...]} Physical output lines in emission order.
- @satisfies REQ-222
- @satisfies REQ-224
- @satisfies REQ-225
- @satisfies REQ-226

### fn `def _emit_config_node(node: ConfigTreeNode, ancestor_has_next: list[bool], is_last: bool, lines: list[str],) -> None` `priv` (L1317-1347)
- @brief Emit one real configuration node and its subtree.
- @param node {ConfigTreeNode} Node to emit.
- @param ancestor_has_next {list[bool]} Later-sibling flags of real ancestors.
- @param is_last {bool} True when the node is the final real sibling.
- @param lines {list[str]} Mutable output accumulator.
- @return {None} Function return value.
- @satisfies REQ-224
- @satisfies REQ-225

### fn `def _resolve_text_stream(stream: TextIO | None, *, error: bool) -> TextIO` `priv` (L1350-1360)
- @brief Resolve one text output stream with late-bound defaults.
- @param stream {TextIO | None} Explicit stream override.
- @param error {bool} True to fall back to stderr instead of stdout.
- @return {TextIO} Resolved text stream.
- @satisfies REQ-217

### fn `def _write_lines(stream: TextIO, lines: Sequence[str]) -> None` `priv` (L1363-1372)
- @brief Write complete output lines to one text stream.
- @param stream {TextIO} Destination text stream.
- @param lines {Sequence[str]} Lines without trailing newlines.
- @return {None} Function return value.
- @satisfies REQ-217

### fn `def _write_diagnostic(stream: TextIO, message: str) -> None` `priv` (L1375-1384)
- @brief Write one error diagnostic line to stderr.
- @param stream {TextIO} Destination error stream.
- @param message {str} Diagnostic text.
- @return {None} Function return value.
- @satisfies REQ-217

### fn `def run_config_print(path_text: str | None = None, *, stdout: TextIO | None = None, stderr: TextIO | None = None,) -> int` (L1387-1412)
- @brief Execute `--print` for the whole configuration or one path.
- @param path_text {str | None} Optional canonical path selector.
- @param stdout {TextIO | None} Optional stdout override.
- @param stderr {TextIO | None} Optional stderr override.
- @return {int} Process exit status.
- @satisfies REQ-217
- @satisfies REQ-223

### fn `def run_config_info(path_text: str | None = None, *, stdout: TextIO | None = None, stderr: TextIO | None = None,) -> int` (L1415-1439)
- @brief Execute `--info` for the whole schema or one path.
- @param path_text {str | None} Optional canonical path selector.
- @param stdout {TextIO | None} Optional stdout override.
- @param stderr {TextIO | None} Optional stderr override.
- @return {int} Process exit status.
- @satisfies REQ-217
- @satisfies REQ-222

### fn `def run_config_print_raw(*, binary_stdout: BinaryIO | None = None, stderr: TextIO | None = None,) -> int` (L1442-1481)
- @brief Execute `--print-raw` byte-preserving output.
- @details Bootstraps a missing configuration file from schema defaults, then emits the selected file bytes exactly as stored without validation, reformatting, headings, or appended text.
- @param binary_stdout {BinaryIO | None} Optional binary stdout override.
- @param stderr {TextIO | None} Optional stderr override.
- @return {int} Process exit status.
- @satisfies REQ-216
- @satisfies REQ-217

### fn `def run_config_get(path_text: str, *, stdout: TextIO | None = None, stderr: TextIO | None = None,) -> int` (L1484-1511)
- @brief Execute `--get` for one canonical path.
- @details Emits exactly one JSON value plus one newline on stdout so the output can be piped into JSON tools.
- @param path_text {str} Canonical path text.
- @param stdout {TextIO | None} Optional stdout override.
- @param stderr {TextIO | None} Optional stderr override.
- @return {int} Process exit status.
- @satisfies REQ-215
- @satisfies REQ-217

### fn `def run_config_set(path_text: str, raw_value: str, *, stderr: TextIO | None = None,) -> int` (L1514-1539)
- @brief Execute `--set` for one canonical path and value.
- @param path_text {str} Canonical path text.
- @param raw_value {str} Raw CLI value text.
- @param stderr {TextIO | None} Optional stderr override.
- @return {int} Process exit status.
- @satisfies REQ-217
- @satisfies REQ-218
- @satisfies REQ-221

### fn `def run_config_unset(path_text: str, *, stderr: TextIO | None = None,) -> int` (L1542-1566)
- @brief Execute `--unset` for one canonical path.
- @param path_text {str} Canonical path text.
- @param stderr {TextIO | None} Optional stderr override.
- @return {int} Process exit status.
- @satisfies REQ-217
- @satisfies REQ-218
- @satisfies REQ-219

## Symbol Index
|Symbol|Kind|Vis|Lines|Sig|
|---|---|---|---|---|
|`TREE_VERTICAL`|var|pub|34||
|`TREE_BRANCH`|var|pub|35||
|`TREE_LAST`|var|pub|36||
|`TREE_INDENT`|var|pub|37||
|`TREE_CONTINUE`|var|pub|38||
|`VIRTUAL_ROOT_LABEL`|var|pub|41||
|`ROOT_PRINT_HEADING`|var|pub|42||
|`ROOT_INFO_HEADING`|var|pub|43||
|`RESERVED_ARRAY_OPERATION_TOKENS`|var|pub|47||
|`ConfigCliError`|class|pub|52-60|class ConfigCliError(Exception)|
|`ConfigParamKind`|class|pub|64-79|class ConfigParamKind(str, Enum)|
|`ConfigParamKind.INTEGER`|var|pub|73||
|`ConfigParamKind.FLOAT`|var|pub|74||
|`ConfigParamKind.BOOLEAN`|var|pub|75||
|`ConfigParamKind.STRING`|var|pub|76||
|`ConfigParamKind.OPTIONAL_STRING`|var|pub|77||
|`ConfigParamKind.SELECTION`|var|pub|78||
|`ConfigParamKind.MAP`|var|pub|79||
|`ConfigNodeKind`|class|pub|82-91|class ConfigNodeKind(str, Enum)|
|`ConfigNodeKind.SECTION`|var|pub|90||
|`ConfigNodeKind.PARAMETER`|var|pub|91||
|`ConfigParamSpec`|class|pub|102-158|class ConfigParamSpec|
|`ConfigParamSpec.type_label`|fn|pub|126-158|def type_label(self) -> str|
|`ResolvedConfigPath`|class|pub|291-311|class ResolvedConfigPath|
|`ResolvedConfigPath.canonical_path`|fn|pub|303-311|def canonical_path(self) -> str|
|`ConfigTreeNode`|class|pub|315-347|class ConfigTreeNode|
|`ConfigTreeNode.__post_init__`|fn|priv|332-347|def __post_init__(self) -> None|
|`field_default`|fn|pub|350-361|def field_default(key: str) -> Any|
|`_verify_schema_alignment`|fn|priv|364-382|def _verify_schema_alignment() -> None|
|`_verify_single_line`|fn|priv|385-399|def _verify_single_line(text: str) -> str|
|`_split_path_tokens`|fn|priv|402-431|def _split_path_tokens(path_text: str) -> list[str]|
|`resolve_config_path`|fn|pub|434-472|def resolve_config_path(path_text: str) -> ResolvedConfig...|
|`render_json_value`|fn|pub|475-485|def render_json_value(value: Any) -> str|
|`format_cli_argument`|fn|pub|488-497|def format_cli_argument(value: Any) -> str|
|`format_set_command`|fn|pub|500-508|def format_set_command(path_text: str, value: Any) -> str|
|`format_unset_command`|fn|pub|511-518|def format_unset_command(path_text: str) -> str|
|`display_width`|fn|pub|521-538|def display_width(text: str) -> int|
|`format_config_table`|fn|pub|541-587|def format_config_table(headers: Sequence[str], rows: Seq...|
|`render_cells`|fn|pub|572-577|def render_cells(cells: Sequence[str]) -> str|
|`render_border`|fn|pub|579-581|def render_border(left: str, junction: str, right: str, f...|
|`validate_schema_value`|fn|pub|590-636|def validate_schema_value(spec: ConfigParamSpec, value: A...|
|`_validate_scalar_value`|fn|priv|639-710|def _validate_scalar_value(spec: ConfigParamSpec, kind: C...|
|`validate_config_document`|fn|pub|713-744|def validate_config_document(document: Any) -> None|
|`configuration_file_path`|fn|pub|747-756|def configuration_file_path() -> Path|
|`display_configuration_path`|fn|pub|759-770|def display_configuration_path(path: Path) -> str|
|`schema_default_document`|fn|pub|773-781|def schema_default_document() -> dict[str, Any]|
|`load_config_document`|fn|pub|784-824|def load_config_document(*, create_if_missing: bool) -> d...|
|`get_config_value`|fn|pub|827-849|def get_config_value(document: dict[str, Any], resolved: ...|
|`_parse_json_text`|fn|priv|852-862|def _parse_json_text(raw_value: str) -> tuple[bool, Any]|
|`parse_cli_value`|fn|pub|865-930|def parse_cli_value(resolved: ResolvedConfigPath, raw_val...|
|`set_config_value`|fn|pub|933-959|def set_config_value(document: dict[str, Any], resolved: ...|
|`unset_config_value`|fn|pub|962-994|def unset_config_value(document: dict[str, Any], resolved...|
|`_persist_config_document`|fn|priv|997-1012|def _persist_config_document(document: dict[str, Any]) ->...|
|`format_print_parameter`|fn|pub|1015-1072|def format_print_parameter(document: dict[str, Any], spec...|
|`build_print_tree`|fn|pub|1075-1116|def build_print_tree(document: dict[str, Any], path_text:...|
|`_selection_rows`|fn|priv|1119-1135|def _selection_rows(spec: ConfigParamSpec) -> tuple[tuple...|
|`format_selection_state_table`|fn|pub|1138-1158|def format_selection_state_table(spec: ConfigParamSpec, c...|
|`build_info_parameter`|fn|pub|1161-1217|def build_info_parameter(spec: ConfigParamSpec) -> Config...|
|`build_info_map_key`|fn|pub|1220-1265|def build_info_map_key(resolved: ResolvedConfigPath) -> C...|
|`build_info_tree`|fn|pub|1268-1291|def build_info_tree(path_text: str | None = None) -> Conf...|
|`render_config_tree`|fn|pub|1294-1314|def render_config_tree(root: ConfigTreeNode) -> tuple[str...|
|`_emit_config_node`|fn|priv|1317-1347|def _emit_config_node(node: ConfigTreeNode, ancestor_has_...|
|`_resolve_text_stream`|fn|priv|1350-1360|def _resolve_text_stream(stream: TextIO | None, *, error:...|
|`_write_lines`|fn|priv|1363-1372|def _write_lines(stream: TextIO, lines: Sequence[str]) ->...|
|`_write_diagnostic`|fn|priv|1375-1384|def _write_diagnostic(stream: TextIO, message: str) -> None|
|`run_config_print`|fn|pub|1387-1412|def run_config_print(path_text: str | None = None, *, std...|
|`run_config_info`|fn|pub|1415-1439|def run_config_info(path_text: str | None = None, *, stdo...|
|`run_config_print_raw`|fn|pub|1442-1481|def run_config_print_raw(*, binary_stdout: BinaryIO | Non...|
|`run_config_get`|fn|pub|1484-1511|def run_config_get(path_text: str, *, stdout: TextIO | No...|
|`run_config_set`|fn|pub|1514-1539|def run_config_set(path_text: str, raw_value: str, *, std...|
|`run_config_unset`|fn|pub|1542-1566|def run_config_unset(path_text: str, *, stderr: TextIO | ...|


---

# extension.js | JavaScript | 3069L | 100 symbols | 9 imports | 70 comments
> Path: `src/aibar/aibar/gnome-extension/aibar@aibar.panel/extension.js`
- @brief GNOME Shell panel extension for aibar metrics.
- @details Collects usage JSON from the aibar CLI and renders provider-specific quota/cost cards in the GNOME panel popup.
- @note Targets GNOME Shell 50.1+ within major 50; later majors require verification.
- @satisfies REQ-183, REQ-184, REQ-187

## Imports
```
import GLib from 'gi://GLib';
import St from 'gi://St';
import Gio from 'gi://Gio';
import Clutter from 'gi://Clutter';
import GObject from 'gi://GObject';
import * as Main from 'resource:///org/gnome/shell/ui/main.js';
import * as PanelMenu from 'resource:///org/gnome/shell/ui/panelMenu.js';
import * as PopupMenu from 'resource:///org/gnome/shell/ui/popupMenu.js';
import { Extension } from 'resource:///org/gnome/shell/extensions/extension.js';
```

## Definitions

- const `const REFRESH_INTERVAL_SECONDS = 60;` (L19)
- const `const IDLE_DELAY_SECONDS = 300;` (L20)
- const `const ENV_FILE_PATH = GLib.get_home_dir() + '/.config/aibar/env';` (L21)
- const `const RESET_PENDING_MESSAGE = 'Starts when the first message is sent';` (L22)
- const `const RATE_LIMIT_ERROR_MESSAGE = 'Rate limited. Try again later.';` (L23)
- const `const AUTH_ERROR_MARKER = 'authentication failed';` (L24)
- const `const PROVIDER_PROGRESS_CLASSES = {` (L25)
- const `const PANEL_ICON_COLORS = {` (L35)
- const `const PROVIDER_DISPLAY_NAMES = {` (L42)
- const `const API_COUNTER_PROVIDERS = new Set(['openai', 'codex', 'geminiai']);` (L46)
- const `const PROGRESS_BAR_PROVIDERS = new Set(['agy', 'openrouter', 'copilot', 'codex', 'zai']);` (L47)
- const `const AGY_QUOTA_LABELS = Object.freeze([` (L48)
- const `const AGY_QUOTA_KEY_ORDER = Object.freeze([` (L55)
- const `const AGY_LEGACY_LABEL_KEYS = Object.freeze({` (L62)
- const `const TEXT_USAGE_PROVIDERS = new Set(['openai', 'geminiai', 'deepseek']);` (L69)
- const `const WINDOW_BAR_30D_PROVIDERS = new Set(['copilot', 'openrouter']);` (L70)
- const `const DEFAULT_WINDOW_LABELS = Object.freeze({` (L71)
- const `const ALL_PROVIDER_NAMES = Object.freeze([` (L80)
- const `const DEFAULT_ENABLED_PROVIDERS = Object.freeze({` (L90)
- const `const PROVIDER_VIEWPORT_MAX_HEIGHT_PX = 260;` (L107)
- @brief Maximum popup viewport height for provider cards in pixels.
- @details Caps popup vertical growth while allowing short provider cards to
collapse the viewport height to content size. Time complexity O(1). Space
complexity O(1).
- @satisfies REQ-120
- const `const DEFAULT_COPILOT_EXTRA_PREMIUM_REQUEST_COST = 0.04;` (L108)
- const `const PROGRESS_SEGMENT_SHAPE_CLASSES = Object.freeze([` (L109)
- const `const PROGRESS_ROUNDED_END_MIN_WIDTH_PX = 3;` (L123)
- @brief Minimum overflow width that can render its own rounded right cap.
- @details Overflow widths below this threshold are absorbed into the fixed
100%-boundary marker so slightly-over-limit bars keep a visible rounded end
without forcing a 1px neutral segment to carry the right-edge radius. Time
complexity O(1). Space complexity O(1).
- @satisfies REQ-121
### fn `function _getProviderDisplayName(providerName)` (L130-134)
- @brief Resolve provider label text for GNOME tab/card rendering.
- @param {string} providerName Provider key from JSON payload.

### fn `function canonicalizeAgyQuotas(quotas)` (L150-176)
- @brief Canonicalize AGY quota records for card bar rendering.
- @details Re-labels each record from `AGY_QUOTA_LABELS` by `quota_key`,
resolving the identifier from the record field first and from the legacy
`G`/`CG` label aliases (`AGY_LEGACY_LABEL_KEYS`) for cached payloads
written before the model-family format, then sorts the known records into
the window-paired REQ-278 render order. Unrecognized records are preserved
unchanged at the end with their stored labels, and missing quota rows are
never fabricated. Idempotent on already-canonical payloads. Time
complexity O(Q log Q). Space complexity O(Q).
- @param {any} quotas Candidate `raw.agy_quotas` array from the CLI JSON payload.
- @satisfies REQ-278

### fn `function _setQuotaResetLabel(label, resetMs, prefix)` (L187-200)
- @brief Show the remaining time below a quota bar or clear its previous label.
- @param {St.Label} label Reset label belonging to the current quota.
- @param {number | undefined} resetMs Absolute reset time in Unix milliseconds.
- @param {string} prefix Provider-specific countdown wording.
- @satisfies REQ-145
- @satisfies REQ-168

### fn `function _isAgyResetMissing(quota)` (L208-213)
- @brief Identify AGY reset fields eligible for paired countdown fallback.
- @param {Object} quota Canonical AGY quota record.
- @satisfies REQ-168

### fn `function _buildAgyResetFallbacks(quotas)` (L224-257)
- @brief Resolve display-only reset fallbacks between present AGY pair records.
- @details A marker explicitly set to false permits borrowing the paired
record's future reset. Legacy records without the marker are ineligible.
Source quota records remain unchanged and absent pair records are ignored.
- @param {Object[]} quotas Canonical AGY quota records.
- @satisfies REQ-168

### fn `function _normalizeEnabledProvidersSection(enabledProviders)` (L268-277)
- @brief Normalize `enabled_providers` JSON section for extension state.
- @details Builds one provider-keyed boolean map for all known providers.
Missing keys normalize to `true` for backward compatibility with CLI JSON
documents emitted before provider-disable support existed.
- @param {Object<string, any> | null} enabledProviders Raw `enabled_providers` JSON section.
- @satisfies REQ-127

### fn `function _filterProviderObjectByEnabledProviders(providerData, enabledProviders)` (L289-299)
- @brief Filter provider-keyed JSON object by normalized enable-state map.
- @details Copies only provider entries whose normalized enabled flag is not
`false`. Non-object inputs normalize to `{}` to keep parser state
deterministic.
- @param {Object<string, any> | null} providerData Provider-keyed JSON section.
- @param {Object<string, boolean>} enabledProviders Normalized provider-enabled mapping.
- @satisfies REQ-127

### fn `function _orderedEnabledProviderNames(providerOrder, enabledProviders, providerData)` (L314-331)
- @brief Order visible provider names by canonical extension surface sequence.
- @details Returns provider keys present in `providerData`, excludes keys whose
normalized enable-state is `false`, preserves canonical order
`agy/openrouter/copilot/codex/openai/geminiai/zai/deepseek`, and appends unknown keys
in lexical order. Time complexity O(P log P). Space complexity O(P).
- @param {string[]} providerOrder Canonical provider order array.
- @param {Object<string, boolean>} enabledProviders Normalized provider-enabled mapping.
- @param {Object<string, any> | null} providerData Provider-keyed data source.
- @satisfies REQ-019
- @satisfies REQ-133

### fn `function _resetMenuItemFocusVisualState(menuItem)` (L342-348)
- @brief Reset popup menu item pseudo-class state to base visual style.
- @details Removes `focus` and `active` pseudo classes from the menu item actor so
focus-loss transitions always return to the original color surface.
Time complexity O(1). Space complexity O(1).
- @param {any} menuItem Popup menu item actor candidate.
- @satisfies DES-006

### fn `function _providerSupportsApiCounters(providerName)` (L358-360)
- @brief Check whether provider cards must render API counter labels.
- @details API-counter providers render `requests` and `tokens` labels on OK states
with null/undefined counters normalized to zero.
- @param {string} providerName Provider key from JSON payload.
- @satisfies REQ-017

### fn `function _resolveCopilotExtraPremiumCost(data, configuredUnitCost)` (L375-415)
- @brief Resolve Copilot premium-request overage monetary value.
- @details Computes overage primarily from `metrics.remaining`: returns `0` when
`remaining >= 0`; returns `-remaining * unit_cost` when `remaining < 0`.
Falls back to raw `premium_requests_extra_cost` or
`max(premium_requests - premium_requests_included, 0) * unit_cost` when
`remaining` is unavailable.
- @param {Object<string, any> | null} data Copilot provider payload.
- @param {number} configuredUnitCost Configured USD unit cost per extra request.
- @satisfies REQ-117
- @satisfies REQ-118

### fn `function _formatLocalDateTime(value)` (L423-434)
- @brief Format one Date object as local datetime for provider freshness labels.
- @details Produces `%Y-%m-%d %H:%M` in runtime local timezone; invalid Date values return null.
- @param {Date} value Date object to format.

### fn `function _coerceRetryAfterSeconds(value)` (L441-451)
- @brief Normalize retry-after value to positive integer seconds.
- @param {any} value Retry-after candidate value.

### fn `function _classifyPanelFailureCategory(statusEntry)` (L460-475)
- @brief Classify panel-failure category from cache status metadata.
- @details Returns one of `oauth`, `rate_limit`, or `other` by inspecting
normalized status error text and optional HTTP status code.
- @param {any} statusEntry Window-specific cache status entry.

### fn `function _panelProviderFailureState(statusData, providerName, windows)` (L486-509)
- @brief Build provider-scoped panel failure state for one provider.
- @details Resolves per-window FAIL entries from status data and computes
`hasFailure` plus failure category for panel collapse logic.
- @param {Object<string, any>} statusData Provider-keyed status section.
- @param {string} providerName Provider key.
- @param {string[]} windows Ordered window keys to inspect.

### fn `function _buildHttpStatusRetryLabel(statusCodeRaw, retryAfterRaw)` (L518-528)
- @brief Build normalized HTTP status/retry metadata label.
- @param {any} statusCodeRaw HTTP status candidate value.
- @param {any} retryAfterRaw Retry-after candidate value.
- @satisfies REQ-037

### fn `function _escapeMarkup(value)` (L535-542)
- @brief Escape text for safe Pango markup insertion.
- @param {string} value Raw text.

### fn `function _boldWhiteMarkup(value)` (L549-551)
- @brief Wrap one value as bright-white bold Pango markup.
- @param {string} value Raw text value.

### fn `function _buildFallbackFreshnessState(statusEntry, idleDelaySeconds)` (L563-584)
- @brief Build provider freshness fallback from cache-status `updated_at` metadata.
- @details Converts `statusEntry.updated_at` to epoch seconds and derives
`idle_until_timestamp` using configured idle-delay seconds when the `freshness`
section is unavailable from CLI JSON output.
- @param {any} statusEntry Window-specific cache status entry.
- @param {number} idleDelaySeconds Active idle delay in seconds.
- @satisfies REQ-017

### fn `const safeIntervalSeconds = (Number.isInteger(idleDelaySeconds) && idleDelaySeconds > 0)` (L574-583)

### fn `function _resolveProviderFreshnessState(freshnessData, providerName, statusEntry, idleDelaySeconds)` (L597-611)
- @brief Resolve provider freshness state from canonical CLI freshness source.
- @details Uses `freshness.<provider>` and falls back to status-derived timestamps only
when freshness state is unavailable in CLI JSON.
- @param {Object<string, any>} freshnessData Provider-keyed freshness object.
- @param {string} providerName Provider key from usage payload.
- @param {any} statusEntry Window-specific cache status entry.
- @param {number} idleDelaySeconds Active idle delay in seconds.
- @satisfies REQ-017

### fn `const providerFreshness = (freshnessData && typeof freshnessData === 'object' && !Array.isArray(freshnessData) && freshnessData[providerName] && typeof freshnessData[providerName] === 'object' && !Array.isArray(freshnessData[providerName]))` (L598-618)
- @brief Resolve aibar executable path.
- @details Prefers PATH discovery and falls back to AIBAR_PATH from the env file. @returns {string} Resolved executable path or fallback command name.

### fn `function _getAiBarPath()` (L618-628)
- @brief Resolve aibar executable path.
- @details Prefers PATH discovery and falls back to AIBAR_PATH from the env file.

### fn `function _loadEnvFromFile()` (L635-687)
- @brief Load key-value environment variables from aibar env file.
- @details Parses export syntax, quoted values, and inline comments.

### fn `function _getProviderProgressClass(providerName)` (L694-696)
- @brief Map percentage usage to CSS progress severity class.
- @param {number} pct Usage percentage.

### fn `function _isDisplayedZeroPercent(pct)` (L705-712)
- @brief Check whether a percentage renders as `0.0%` in one-decimal UI output.
- @details Mirrors display rounding semantics so fallback reset text is shown when
usage is effectively zero from the user's perspective (e.g. internal 0.04 -> 0.0%).
- @param {number} pct Usage percentage candidate.

### fn `function _isDisplayedFullPercent(pct)` (L721-726)
- @brief Check whether a percentage renders as `100.0%` in one-decimal UI output.
- @details Mirrors display rounding semantics so near-full values are treated as
full usage for limit-reached warning rendering.
- @param {number} pct Usage percentage candidate.

### fn `function _attachOverLimitActors(backgroundActor, fillActor)` (L741-755)
- @brief Attach over-limit visualization actors to one progress background.
- @details Appends one bright-neutral 100%-boundary marker actor and one opaque
neutral over-limit fill actor to the same horizontal background container used
by the provider fill.
Stores actor references on `fillActor` so shared geometry updates require only the
existing `_applyProgressFillGeometry(...)` call sites. Time complexity O(1). Space
complexity O(1).
- @param {St.BoxLayout} backgroundActor Progress background container.
- @param {St.Widget} fillActor Primary provider-color fill actor.
- @satisfies REQ-121

### fn `function _applyProgressSegmentRadii(fillActor, markerActor, overLimitActor, fillWidth, markerWidth, overLimitWidth)` (L773-803)
- @brief Apply rounded-edge shape classes to the currently visible progress segments.
- @details Ensures the bar start and end caps are rounded on whichever actors
actually touch the outer edges of the progress bar. This keeps sub-100 bars,
exactly-full bars, and over-limit bars visually correct even when the provider
fill no longer reaches the right edge because neutral overflow segments are
visible. Time complexity O(1). Space complexity O(1).
- @param {St.Widget | null} fillActor Provider-color segment actor.
- @param {St.Widget | null} markerActor Fixed 100%-boundary marker actor.
- @param {St.Widget | null} overLimitActor Neutral overflow segment actor.
- @param {number} fillWidth Computed width of the provider-color segment.
- @param {number} markerWidth Computed width of the 100%-boundary marker.
- @param {number} overLimitWidth Computed width of the neutral overflow segment.
- @satisfies REQ-121

### fn `function _applyProgressFillGeometry(fillActor, backgroundActor, pct)` (L823-871)
- @brief Apply deterministic progress-fill geometry with over-limit segment support.
- @details Computes fixed-width progress geometry from percentage and current
background width. Percentages up to `100` render provider-color fill plus background.
Percentages above `100` render a provider-color base segment, a fixed 2px 100%
boundary marker, and a neutral over-limit segment scaled across the extra `0..100`
range and clamped for larger values. When the neutral overflow segment is too
thin to render a visible rounded end cap, its width is absorbed into the marker
so the right edge stays rounded without widening the bar. The helper preserves
side-label layout by never exceeding the background width. Time complexity O(1).
Space complexity O(1).
- @param {St.Widget} fillActor Progress fill widget receiving width updates.
- @param {St.Widget} backgroundActor Progress background widget providing max width.
- @param {number} pct Usage percentage value.
- @satisfies REQ-119
- @satisfies REQ-121

### class `class AIBarIndicator extends PanelMenu.Button` : PanelMenu.Button (L875-3035)
- @brief Panel indicator widget that manages popup rendering and refresh lifecycle.
- @brief Execute init.
- @details Applies init logic for GNOME extension runtime behavior with deterministic UI and subprocess side effects. @returns {any} Function return value.
- fn `_init()` (L882-905)
  - @brief Execute init.
  - @details Applies init logic for GNOME extension runtime behavior with deterministic UI and subprocess side effects.
- fn `_buildPanelButton()` (L914-1047)
  - @brief Execute build panel button.
  - @details Creates fixed provider labels in horizontal GNOME 50 box layouts;
mutates indicator actor ownership. Time O(P); space O(P) for P providers.
  - @return {void} No return value.
  - @satisfies REQ-187
- fn `_buildPopupMenu()` (L1059-1133)
  - @brief Execute build popup menu.
  - @details Creates oriented GNOME 50 layouts and attaches the provider box
with St.ScrollView.set_child; wires forced refresh and viewport sizing.
Mutates menu actors and signal registrations. Time O(1); space O(1).
  - @return {void} No return value.
  - @satisfies REQ-187
  - @satisfies REQ-119
  - @satisfies REQ-120
- fn `_applyBarWidths()` (L1142-1173)
  - @brief Re-apply progress bar fill widths for all provider cards.
  - @details Scheduled via GLib.idle_add after popup open so widgets have
valid allocation widths. Reads cached _barData written by
_populateProviderCard to avoid redundant data lookup.
  - @satisfies REQ-017
- fn `_syncProviderViewportHeight()` (L1185-1202)
  - @brief Synchronize popup provider viewport height with visible content.
  - @details Measures `_providersContainer` natural height after visibility and
label updates, then clamps the scroll viewport to `PROVIDER_VIEWPORT_MAX_HEIGHT_PX`.
This removes persistent empty bottom space for short cards while preserving
scroll containment for taller cards. Time complexity O(1). Space complexity O(1).
  - @satisfies REQ-119
  - @satisfies REQ-120
- fn `_createTab(providerName)` (L1210-1227)
  - @brief Execute create tab.
  - @details Applies create tab logic for GNOME extension runtime behavior with deterministic UI and subprocess side effects.
  - @param {any} providerName Input parameter `providerName`.
- fn `_switchToProvider(providerName)` (L1237-1282)
  - @brief Execute switch to provider.
  - @details Applies switch to provider logic for GNOME extension runtime behavior with deterministic UI and subprocess side effects, then re-sizes the popup viewport to the visible provider card.
  - @param {any} providerName Input parameter `providerName`.
  - @satisfies REQ-120
  - @satisfies REQ-127
- fn `const statusEntry = (providerStatus && typeof providerStatus === 'object' && !Array.isArray(providerStatus) && windowKey && providerStatus[windowKey] && typeof providerStatus[windowKey] === 'object')` (L1259-1277)
- fn `_updateProviderCard(providerName, data, statusEntry = null, freshnessState = null)` (L1292-1305)
  - @brief Execute update provider card.
  - @details Applies update provider card logic for GNOME extension runtime behavior with deterministic UI and subprocess side effects.
  - @param {any} providerName Input parameter `providerName`.
  - @param {any} data Input parameter `data`.
  - @param {any} statusEntry Window-specific cached status entry from `status` section.
- fn `_createProviderCard(providerName)` (L1315-1507)
  - @brief Execute create provider card.
  - @details Allocates GNOME 50 oriented card, quota and statistics layouts;
attaches actors to the card container. Time O(Q); space O(Q) for Q quotas.
  - @param {string} providerName Canonical provider identifier.
  - @return {Object<string, any>} Card actors and quota-bar references.
  - @satisfies REQ-187
- fn `const createWindowBar = (labelText) =>` (L1362-1408)
  - @brief Allocate one quota bar with a vertical reset-label container.
  - @details Uses Clutter.Orientation; allocates actors without I/O.
Time O(1); space O(1).
  - @param {string} labelText Quota window label.
  - @return {Object<string, any>} Container, row, fill and label actors.
  - @satisfies REQ-187
- fn `_populateProviderCard(card, providerName, data, statusEntry = null, freshnessState = null)` (L1559-2232)
  - @brief Execute populate provider card.
  - @details Projects provider payload and cached status into one card surface.
Failed states render a strict block with `Status: FAIL` and `Reason: ...`
while keeping `Updated: ..., Next: ...` freshness output and suppressing
usage/reset/quota/cost rows. Successful states render metrics using
existing provider-specific card rules, including Copilot
`Cost: <currency_symbol><value>` row. `agy/openrouter/copilot/codex/zai`
keep progress bars, while `openai/geminiai` render
`Usage: <window> <percent>%` text without bar widgets. Future quota
resets appear below each bar as `Reset in:` for Z.ai and `Resets in:`
for AGY. Dual-window
providers preserve fixed left labels `5h` and `7d`; progress-width
geometry recalculation must not blank those labels. OpenRouter cards hide
the `requests`/`tokens` labels (the key API exposes no per-key request/token
counters) and reproduce the CLI monetary block on dedicated labels:
OpenRouter cards render `Key limit (30d)` on `costLabel` from
`metrics.limit`, `Key spent (30d)` on `byokLabel` from `metrics.cost`,
`Key remaining (30d)` on `requestsLabel` from `metrics.remaining`, and
combine `Account remaining credit`, `Account usage (all-time)`, and
`Account spent (all-time)` into one multi-line `tokensLabel` fed by
`raw.openrouter_credits.total_available`, `metrics.total_cost`, and
`raw.openrouter_credits.total_credits`; every row is hidden on FAIL
states or when its value is absent. The generic
`Costs:` row renders only when the provider exposes the cost dimension and
the payload carries a non-null finite `metrics.cost`; providers without a
cost basis (`deepseek`) therefore never render the row, because
`Number(null)` collapses to `0` and would emit an unpopulated
`Costs: <currency>0.0000` value.
  - @param {any} card Input parameter `card`.
  - @param {any} providerName Input parameter `providerName`.
  - @param {any} data Input parameter `data`.
  - @param {any} statusEntry Window-specific cached status entry.
  - @param {any} freshnessState Provider-scoped freshness entry from `freshness` section.
  - @satisfies REQ-017
  - @satisfies REQ-117
  - @satisfies REQ-130
  - @satisfies REQ-155
  - @satisfies REQ-157
  - @satisfies REQ-168
  - @satisfies REQ-278
  - @satisfies REQ-269
  - @satisfies REQ-270
  - @satisfies REQ-274
  - @satisfies REQ-275
  - @satisfies REQ-276
  - @satisfies REQ-277
  - @satisfies REQ-252
- fn `const statusError = (statusEntry && statusEntry.result === 'FAIL' && typeof statusEntry.error === 'string' && statusEntry.error.length > 0)` (L1583-1636)
- fn `const retryAfterSeconds = (statusEntry && typeof statusEntry.retry_after_seconds !== 'undefined')` (L1591-1636)
- fn `const quotaPercentage = (typeof quota.percentage === 'number' && Number.isFinite(quota.percentage)) ? quota.percentage : 0` (L1675-1687)
- fn `const quotaPercentage = (typeof quota.percentage === 'number' && Number.isFinite(quota.percentage)) ? quota.percentage : 0` (L1739-1754)
- fn `const updateWindowBar = (bar, pct, resetTime, useDays, allowResetPendingHint = true) =>` (L1784-1848)
- fn `const setResetLabel = (baseText) =>` (L1790-1796)
- fn `const showResetPendingHint = () =>` (L1803-1805)
- fn `const configuredWindowLabel = (this._windowLabels && typeof this._windowLabels[providerName] === 'string' && this._windowLabels[providerName].length > 0)` (L1871-1920)
- fn `const metricsCost = (supportsCostRow && metrics.cost !== null && metrics.cost !== undefined)` (L1988-2030)
- fn `const deepseekRecord = (Array.isArray(raw.deepseek_balance_infos) && raw.deepseek_balance_infos.length > 0 && raw.deepseek_balance_infos[0] && typeof raw.deepseek_balance_infos[0] === 'object')` (L2063-2070)
- fn `const deepseekValueText = (`${deepseekCurrency}${deepseekRowValue.toFixed(2)}`)` (L2084-2093)
- fn `const requestCount = (metrics.requests !== null && metrics.requests !== undefined)` (L2100-2127)
- fn `const inputTokens = (metrics.input_tokens !== null && metrics.input_tokens !== undefined)` (L2106-2127)
- fn `const outputTokens = (metrics.output_tokens !== null && metrics.output_tokens !== undefined)` (L2112-2127)
- fn `const openrouterCredits = (raw.openrouter_credits && typeof raw.openrouter_credits === 'object')` (L2162-2177)
- fn `_startAutoRefresh()` (L2240-2252)
  - @brief Execute start auto refresh.
  - @details Applies start auto refresh logic for GNOME extension runtime behavior with deterministic UI and subprocess side effects.
  - @satisfies DES-006
- fn `_refreshData(forceRefresh = false)` (L2260-2296)
  - @brief Execute refresh data.
  - @details Applies refresh data logic for GNOME extension runtime behavior with deterministic UI and subprocess side effects; optionally appends `--force` to bypass CLI idle-time gating.
  - @param {boolean} forceRefresh When true, execute `aibar show --json --force`; otherwise execute `aibar show --json`.
- fn `_parseOutput(output)` (L2318-2434)
  - @brief Execute parse output.
  - @details Parses CLI JSON output supporting canonical cache schema sections
(`payload`, `status`, `freshness`, `extension`, `enabled_providers`).
Freshness state is read exclusively from the `freshness` section.
Parses `enabled_providers` before provider data
extraction so disabled providers are removed from all downstream UI
projections. Reads `extension.gnome_refresh_interval_seconds` to update
the auto-refresh interval,
`extension.idle_delay_seconds` for freshness fallback timestamp derivation,
and `extension.copilot_extra_premium_request_cost` for Copilot overage-cost
fallback calculations. Parses `extension.window_labels` for provider bar left
labels.
  - @param {any} output Input parameter `output`.
  - @satisfies DES-006
  - @satisfies REQ-003
  - @satisfies REQ-118
  - @satisfies REQ-127
- fn `const hasFreshnessSection = (json.freshness && typeof json.freshness === 'object' && !Array.isArray(json.freshness))` (L2350-2369)
- fn `const extensionData = (json.extension && typeof json.extension === 'object' && !Array.isArray(json.extension))` (L2355-2369)
- fn `_panelCostText(data)` (L2441-2452)
  - @brief Build short cost label text for panel status row.
  - @param {Object<string, any> | null} data Provider payload object.
- fn `_panelBalanceText(data)` (L2464-2475)
  - @brief Build panel status token for DeepSeek monetary balance rendering.
  - @details DeepSeek exposes no usage percentage; the panel therefore renders
the normalized `metrics.remaining` balance as `<currency_symbol><value>` so
the provider stays visible without entering the icon percentage aggregation.
  - @param {Object<string, any> | null} data DeepSeek provider payload object.
  - @satisfies REQ-248
  - @satisfies REQ-249
- fn `_panelCopilotExtraCostText(data)` (L2485-2501)
  - @brief Build panel status token for Copilot cost label rendering.
  - @details Uses payload `metrics.cost` as primary source and falls back to
computed premium-request overage when metrics cost is unavailable.
  - @param {Object<string, any> | null} data Copilot provider payload object.
  - @satisfies REQ-118
- fn `_updateIconColor(maxPercent)` (L2509-2544)
  - @brief Update panel icon color and blink behavior from max usage percentage.
  - @param {number} maxPercent Maximum percentage rendered in panel status labels.
  - @satisfies REQ-069
- fn `_updateUI()` (L2564-2954)
  - @brief Execute update u i.
  - @details Applies update u i logic for GNOME extension runtime behavior with deterministic UI and subprocess side effects.
Resolves provider-window failure metadata from cache `status` section and forwards it
to card renderers. Panel status row renders fixed-order percentages and per-provider costs.
Icon threshold aggregation derives the maximum panel percentage from AGY, OpenRouter,
Copilot, Codex, and Z.ai inputs so the icon reacts to any rendered percentage,
including OpenRouter over-credit values above 100 (REQ-069, REQ-149, REQ-150).
After card refresh, re-sizes the popup provider viewport to the visible card height.
  - @satisfies REQ-021
  - @satisfies REQ-149
  - @satisfies REQ-053
  - @satisfies REQ-069
  - @satisfies REQ-118
  - @satisfies REQ-120
  - @satisfies REQ-127
- fn `const toPercent = (value) =>` (L2582-2587)
- fn `const getPanelUsageValues = (providerName, data) =>` (L2608-2778)
  - @brief Resolve panel icon threshold percentage inputs for one provider payload.
  - @details Returns `{primary, secondary[, max]}` percentages consumed by the
`_updateUI(...)` panel aggregation. Provider sources: AGY reads
`raw.agy_quotas` (five-hour, weekly, maximum), Z.ai reads `raw.zai_quotas`
(five-hour, weekly, maximum), OpenRouter and Copilot read
`metrics.usage_percent` first with a `metrics.limit`/`metrics.remaining`
fallback computing `(limit - remaining) / limit * 100` (values above 100
are preserved for over-credit/over-quota icon thresholds), Codex reads
Codex rate-limit window utilization fields. Null, undefined, and
non-finite inputs yield `null` percentages. Time complexity O(Q) over
provider quotas Q. Space complexity O(1).
  - @param {string} providerName Provider key from JSON payload.
  - @param {Object<string, any> | null} data Provider payload object.
  - @return {{primary: number | null, secondary: number | null, max?: number | null}} Panel percentage inputs.
  - @satisfies REQ-069
  - @satisfies REQ-139
  - @satisfies REQ-149
  - @satisfies REQ-170
- fn `const statusEntry = (providerStatus && typeof providerStatus === 'object' && !Array.isArray(providerStatus) && windowKey && providerStatus[windowKey] && typeof providerStatus[windowKey] === 'object')` (L2927-2964)
  - @brief Execute handle error.
  - @details Sets panel label to `Err`, hides all percentage labels, clears panel summary label, and caps displayed error text to 40 characters.
  - @param {any} message Input parameter `message`. @returns {any} Function return value.
  - @satisfies REQ-018
- fn `_handleError(message)` (L2964-2999)
  - @brief Execute handle error.
  - @details Sets panel label to `Err`, hides all percentage labels, clears panel
summary label, and caps displayed error text to 40 characters.
  - @param {any} message Input parameter `message`.
  - @satisfies REQ-018
- fn `_openTerminalWithCommand(command)` (L3007-3016)
  - @brief Execute open terminal with command.
  - @details Applies open terminal with command logic for GNOME extension runtime behavior with deterministic UI and subprocess side effects.
  - @param {any} command Input parameter `command`.
- fn `destroy()` (L3023-3034)
  - @brief Execute destroy.
  - @details Applies destroy logic for GNOME extension runtime behavior with deterministic UI and subprocess side effects.

### class `export default class AIBarExtension extends Extension` : Extension (L3043-3069)
- @brief GNOME extension lifecycle adapter for AIBarIndicator registration.
- @brief Execute enable.
- @details Extends Extension (GNOME Shell 45+ API) to integrate with the extension lifecycle.
Uses this.uuid (provided by the Extension base class) as the status-area key.
- @details Instantiates AIBarIndicator and adds it to the GNOME panel status area. @returns {void}
- @satisfies PRJ-004
- fn `enable()` (L3049-3054)
  - @brief Execute enable.
  - @details Instantiates AIBarIndicator and adds it to the GNOME panel status area.
- fn `disable()` (L3061-3068)
  - @brief Execute disable.
  - @details Destroys the AIBarIndicator and releases the panel status area slot.

## Symbol Index
|Symbol|Kind|Vis|Lines|Sig|
|---|---|---|---|---|
|`REFRESH_INTERVAL_SECONDS`|const||19||
|`IDLE_DELAY_SECONDS`|const||20||
|`ENV_FILE_PATH`|const||21||
|`RESET_PENDING_MESSAGE`|const||22||
|`RATE_LIMIT_ERROR_MESSAGE`|const||23||
|`AUTH_ERROR_MARKER`|const||24||
|`PROVIDER_PROGRESS_CLASSES`|const||25||
|`PANEL_ICON_COLORS`|const||35||
|`PROVIDER_DISPLAY_NAMES`|const||42||
|`API_COUNTER_PROVIDERS`|const||46||
|`PROGRESS_BAR_PROVIDERS`|const||47||
|`AGY_QUOTA_LABELS`|const||48||
|`AGY_QUOTA_KEY_ORDER`|const||55||
|`AGY_LEGACY_LABEL_KEYS`|const||62||
|`TEXT_USAGE_PROVIDERS`|const||69||
|`WINDOW_BAR_30D_PROVIDERS`|const||70||
|`DEFAULT_WINDOW_LABELS`|const||71||
|`ALL_PROVIDER_NAMES`|const||80||
|`DEFAULT_ENABLED_PROVIDERS`|const||90||
|`PROVIDER_VIEWPORT_MAX_HEIGHT_PX`|const||107||
|`DEFAULT_COPILOT_EXTRA_PREMIUM_REQUEST_COST`|const||108||
|`PROGRESS_SEGMENT_SHAPE_CLASSES`|const||109||
|`PROGRESS_ROUNDED_END_MIN_WIDTH_PX`|const||123||
|`_getProviderDisplayName`|fn||130-134|function _getProviderDisplayName(providerName)|
|`canonicalizeAgyQuotas`|fn||150-176|function canonicalizeAgyQuotas(quotas)|
|`_setQuotaResetLabel`|fn||187-200|function _setQuotaResetLabel(label, resetMs, prefix)|
|`_isAgyResetMissing`|fn||208-213|function _isAgyResetMissing(quota)|
|`_buildAgyResetFallbacks`|fn||224-257|function _buildAgyResetFallbacks(quotas)|
|`_normalizeEnabledProvidersSection`|fn||268-277|function _normalizeEnabledProvidersSection(enabledProviders)|
|`_filterProviderObjectByEnabledProviders`|fn||289-299|function _filterProviderObjectByEnabledProviders(provider...|
|`_orderedEnabledProviderNames`|fn||314-331|function _orderedEnabledProviderNames(providerOrder, enab...|
|`_resetMenuItemFocusVisualState`|fn||342-348|function _resetMenuItemFocusVisualState(menuItem)|
|`_providerSupportsApiCounters`|fn||358-360|function _providerSupportsApiCounters(providerName)|
|`_resolveCopilotExtraPremiumCost`|fn||375-415|function _resolveCopilotExtraPremiumCost(data, configured...|
|`_formatLocalDateTime`|fn||423-434|function _formatLocalDateTime(value)|
|`_coerceRetryAfterSeconds`|fn||441-451|function _coerceRetryAfterSeconds(value)|
|`_classifyPanelFailureCategory`|fn||460-475|function _classifyPanelFailureCategory(statusEntry)|
|`_panelProviderFailureState`|fn||486-509|function _panelProviderFailureState(statusData, providerN...|
|`_buildHttpStatusRetryLabel`|fn||518-528|function _buildHttpStatusRetryLabel(statusCodeRaw, retryA...|
|`_escapeMarkup`|fn||535-542|function _escapeMarkup(value)|
|`_boldWhiteMarkup`|fn||549-551|function _boldWhiteMarkup(value)|
|`_buildFallbackFreshnessState`|fn||563-584|function _buildFallbackFreshnessState(statusEntry, idleDe...|
|`safeIntervalSeconds`|fn||574-583|const safeIntervalSeconds = (Number.isInteger(idleDelaySe...|
|`_resolveProviderFreshnessState`|fn||597-611|function _resolveProviderFreshnessState(freshnessData, pr...|
|`providerFreshness`|fn||598-618|const providerFreshness = (freshnessData && typeof freshn...|
|`_getAiBarPath`|fn||618-628|function _getAiBarPath()|
|`_loadEnvFromFile`|fn||635-687|function _loadEnvFromFile()|
|`_getProviderProgressClass`|fn||694-696|function _getProviderProgressClass(providerName)|
|`_isDisplayedZeroPercent`|fn||705-712|function _isDisplayedZeroPercent(pct)|
|`_isDisplayedFullPercent`|fn||721-726|function _isDisplayedFullPercent(pct)|
|`_attachOverLimitActors`|fn||741-755|function _attachOverLimitActors(backgroundActor, fillActor)|
|`_applyProgressSegmentRadii`|fn||773-803|function _applyProgressSegmentRadii(fillActor, markerActo...|
|`_applyProgressFillGeometry`|fn||823-871|function _applyProgressFillGeometry(fillActor, background...|
|`AIBarIndicator`|class||875-3035|class AIBarIndicator extends PanelMenu.Button|
|`AIBarIndicator._init`|fn||882-905|_init()|
|`AIBarIndicator._buildPanelButton`|fn||914-1047|_buildPanelButton()|
|`AIBarIndicator._buildPopupMenu`|fn||1059-1133|_buildPopupMenu()|
|`AIBarIndicator._applyBarWidths`|fn||1142-1173|_applyBarWidths()|
|`AIBarIndicator._syncProviderViewportHeight`|fn||1185-1202|_syncProviderViewportHeight()|
|`AIBarIndicator._createTab`|fn||1210-1227|_createTab(providerName)|
|`AIBarIndicator._switchToProvider`|fn||1237-1282|_switchToProvider(providerName)|
|`AIBarIndicator.statusEntry`|fn||1259-1277|const statusEntry = (providerStatus && typeof providerSta...|
|`AIBarIndicator._updateProviderCard`|fn||1292-1305|_updateProviderCard(providerName, data, statusEntry = nul...|
|`AIBarIndicator._createProviderCard`|fn||1315-1507|_createProviderCard(providerName)|
|`AIBarIndicator.createWindowBar`|fn||1362-1408|const createWindowBar = (labelText) =>|
|`AIBarIndicator._populateProviderCard`|fn||1559-2232|_populateProviderCard(card, providerName, data, statusEnt...|
|`AIBarIndicator.statusError`|fn||1583-1636|const statusError = (statusEntry && statusEntry.result ==...|
|`AIBarIndicator.retryAfterSeconds`|fn||1591-1636|const retryAfterSeconds = (statusEntry && typeof statusEn...|
|`AIBarIndicator.quotaPercentage`|fn||1675-1687|const quotaPercentage = (typeof quota.percentage === 'num...|
|`AIBarIndicator.quotaPercentage`|fn||1739-1754|const quotaPercentage = (typeof quota.percentage === 'num...|
|`AIBarIndicator.updateWindowBar`|fn||1784-1848|const updateWindowBar = (bar, pct, resetTime, useDays, al...|
|`AIBarIndicator.setResetLabel`|fn||1790-1796|const setResetLabel = (baseText) =>|
|`AIBarIndicator.showResetPendingHint`|fn||1803-1805|const showResetPendingHint = () =>|
|`AIBarIndicator.configuredWindowLabel`|fn||1871-1920|const configuredWindowLabel = (this._windowLabels && type...|
|`AIBarIndicator.metricsCost`|fn||1988-2030|const metricsCost = (supportsCostRow && metrics.cost !== ...|
|`AIBarIndicator.deepseekRecord`|fn||2063-2070|const deepseekRecord = (Array.isArray(raw.deepseek_balanc...|
|`AIBarIndicator.deepseekValueText`|fn||2084-2093|const deepseekValueText = (`${deepseekCurrency}${deepseek...|
|`AIBarIndicator.requestCount`|fn||2100-2127|const requestCount = (metrics.requests !== null && metric...|
|`AIBarIndicator.inputTokens`|fn||2106-2127|const inputTokens = (metrics.input_tokens !== null && met...|
|`AIBarIndicator.outputTokens`|fn||2112-2127|const outputTokens = (metrics.output_tokens !== null && m...|
|`AIBarIndicator.openrouterCredits`|fn||2162-2177|const openrouterCredits = (raw.openrouter_credits && type...|
|`AIBarIndicator._startAutoRefresh`|fn||2240-2252|_startAutoRefresh()|
|`AIBarIndicator._refreshData`|fn||2260-2296|_refreshData(forceRefresh = false)|
|`AIBarIndicator._parseOutput`|fn||2318-2434|_parseOutput(output)|
|`AIBarIndicator.hasFreshnessSection`|fn||2350-2369|const hasFreshnessSection = (json.freshness && typeof jso...|
|`AIBarIndicator.extensionData`|fn||2355-2369|const extensionData = (json.extension && typeof json.exte...|
|`AIBarIndicator._panelCostText`|fn||2441-2452|_panelCostText(data)|
|`AIBarIndicator._panelBalanceText`|fn||2464-2475|_panelBalanceText(data)|
|`AIBarIndicator._panelCopilotExtraCostText`|fn||2485-2501|_panelCopilotExtraCostText(data)|
|`AIBarIndicator._updateIconColor`|fn||2509-2544|_updateIconColor(maxPercent)|
|`AIBarIndicator._updateUI`|fn||2564-2954|_updateUI()|
|`AIBarIndicator.toPercent`|fn||2582-2587|const toPercent = (value) =>|
|`AIBarIndicator.getPanelUsageValues`|fn||2608-2778|const getPanelUsageValues = (providerName, data) =>|
|`AIBarIndicator.statusEntry`|fn||2927-2964|const statusEntry = (providerStatus && typeof providerSta...|
|`AIBarIndicator._handleError`|fn||2964-2999|_handleError(message)|
|`AIBarIndicator._openTerminalWithCommand`|fn||3007-3016|_openTerminalWithCommand(command)|
|`AIBarIndicator.destroy`|fn||3023-3034|destroy()|
|`AIBarExtension`|class||3043-3069|export default class AIBarExtension extends Extension|
|`AIBarExtension.enable`|fn||3049-3054|enable()|
|`AIBarExtension.disable`|fn||3061-3068|disable()|


---

# __init__.py | Python | 29L | 0 symbols | 9 imports | 1 comments
> Path: `src/aibar/aibar/providers/__init__.py`
- @brief Provider implementation exports.
- @details Re-exports provider contracts and concrete provider classes for centralized CLI/UI provider registration.

## Imports
```
from aibar.providers.agy import AntigravityProvider
from aibar.providers.base import BaseProvider, ProviderResult, UsageMetrics
from aibar.providers.codex import CodexProvider
from aibar.providers.copilot import CopilotProvider
from aibar.providers.deepseek import DeepSeekProvider
from aibar.providers.geminiai import GeminiAIProvider
from aibar.providers.openai_usage import OpenAIUsageProvider
from aibar.providers.openrouter import OpenRouterUsageProvider
from aibar.providers.zai import ZaiProvider
```


---

# agy.py | Python | 432L | 4 symbols | 7 imports | 31 comments
> Path: `src/aibar/aibar/providers/agy.py`
- @brief Antigravity (AGY) quota usage provider.
- @details Extracts Antigravity CLI quota metrics by executing `agy -p /usage`
as one local subprocess, stripping ANSI escape sequences, and parsing
tab-separated rows with optional reset times into normalized per-quota
used-percentage metrics covering `Gemini Models Usage: 5h`,
`Gemini Models Usage: 7d`, `Claude and GPT models: 5h`,
`Claude and GPT models: 7d`, and `A 7d`.

## Imports
```
import asyncio
import re
import shutil
import subprocess  # nosec B404
from datetime import datetime
from typing import ClassVar
from aibar.providers.base import (
```

## Definitions

### class `class AntigravityProvider(BaseProvider)` : BaseProvider (L41-432)
- @brief Define Antigravity (AGY) quota provider component.
- @details Encapsulates Antigravity quota retrieval and normalization for AIBar runtime flows. The provider executes one local `agy -p /usage` subprocess call, strips ANSI escape sequences from the combined output, and parses tab-separated rows into the five canonical quota records carrying remaining percentages normalized to used percentages.
- @satisfies REQ-158
- @satisfies REQ-165
- fn `def canonicalize_quota_records(cls, quotas: object) -> list[dict]` (L115-158)
  - @brief Reconcile AGY quota records to the canonical label set and order.
  - @details Rewrites each record label from `_QUOTA_SPECS` by `quota_key`, resolving the identifier from the record field first and from the legacy `G`/`CG` label aliases for cache payloads written before the model-family format, then sorts the known records into the canonical REQ-278 render order. Records with unrecognized identifiers are preserved unchanged at the end with their stored labels, and missing quota rows are never fabricated. Idempotent on already-canonical payloads; complexity O(Q log Q), space O(Q).
  - @param quotas {object} Candidate `agy_quotas` records from a live fetch or a cached payload.
  - @return {list[dict]} Canonicalized quota records in render order; empty when the input is not a list.
  - @satisfies REQ-159
  - @satisfies REQ-160
  - @satisfies REQ-278
- fn `def is_configured(self) -> bool` (L160-167)
  - @brief Report whether the Antigravity CLI executable is available.
  - @details Resolves the `agy` executable from `PATH` via `shutil.which`.
  - @return {bool} True when the `agy` executable is found in `PATH`.
  - @satisfies REQ-167
- fn `def get_config_help(self) -> str` (L169-179)
  - @brief Render Antigravity configuration guidance.
  - @return {str} Human-readable configuration help text.

## Symbol Index
|Symbol|Kind|Vis|Lines|Sig|
|---|---|---|---|---|
|`AntigravityProvider`|class|pub|41-432|class AntigravityProvider(BaseProvider)|
|`AntigravityProvider.canonicalize_quota_records`|fn|pub|115-158|def canonicalize_quota_records(cls, quotas: object) -> li...|
|`AntigravityProvider.is_configured`|fn|pub|160-167|def is_configured(self) -> bool|
|`AntigravityProvider.get_config_help`|fn|pub|169-179|def get_config_help(self) -> str|


---

# base.py | Python | 189L | 26 symbols | 5 imports | 16 comments
> Path: `src/aibar/aibar/providers/base.py`
- @brief Base provider abstractions and normalized metric models.
- @details Defines provider/window enums, normalized usage/result payloads, provider exception hierarchy, and the abstract provider interface.

## Imports
```
from abc import ABC, abstractmethod
from datetime import datetime
from enum import Enum
from typing import Any
from pydantic import BaseModel, Field
```

## Definitions

### class `class WindowPeriod(str, Enum)` : str, Enum (L15-23)
- @brief Define window period component.
- @details Encapsulates window period state and operations for AIBar runtime flows with deterministic behavior and explicit interfaces.
- var `HOUR_5 = "5h"` (L21)
  - @brief Define window period component.
  - @details Encapsulates window period state and operations for AIBar runtime flows with deterministic behavior and explicit interfaces.
- var `DAY_7 = "7d"` (L22)
- var `DAY_30 = "30d"` (L23)

### class `class ProviderName(str, Enum)` : str, Enum (L26-39)
- @brief Define provider name component.
- @details Encapsulates provider name state and operations for AIBar runtime flows with deterministic behavior and explicit interfaces.
- var `AGY = "agy"` (L32)
  - @brief Define provider name component.
  - @details Encapsulates provider name state and operations for AIBar runtime flows with deterministic behavior and explicit interfaces.
- var `OPENAI = "openai"` (L33)
- var `OPENROUTER = "openrouter"` (L34)
- var `COPILOT = "copilot"` (L35)
- var `CODEX = "codex"` (L36)
- var `GEMINIAI = "geminiai"` (L37)
- var `ZAI = "zai"` (L38)
- var `DEEPSEEK = "deepseek"` (L39)

### class `class UsageMetrics(BaseModel)` : BaseModel (L42-89)
- @brief Define usage metrics component.
- @details Encapsulates normalized provider usage metrics for AIBar runtime flows. Field `currency_symbol` annotates all monetary fields (`cost`, `remaining`, `limit`, `total_cost`) and defaults to `"$"` when not resolved from API response or provider config. `total_cost` carries the provider all-time API usage total (OpenRouter `data.usage`) when exposed.
- @satisfies CTN-002
- @satisfies REQ-050
- @satisfies REQ-051
- @satisfies REQ-052
- @satisfies REQ-053
- @satisfies REQ-156
- fn `def usage_percent(self) -> float | None` (L68-78)
  - @brief Execute usage percent.
  - @details Applies usage percent logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
  - @return {float | None} Function return value.
- fn `def total_tokens(self) -> int | None` (L81-89)
  - @brief Execute total tokens.
  - @details Applies total tokens logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
  - @return {int | None} Function return value.

### class `class ProviderResult(BaseModel)` : BaseModel (L92-112)
- @brief Define provider result component.
- @details Encapsulates provider result state and operations for AIBar runtime flows with deterministic behavior and explicit interfaces.
- fn `def is_error(self) -> bool` (L106-112)
  - @brief Execute is error.
  - @details Applies is error logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
  - @return {bool} Function return value.

### class `class ProviderError(Exception)` : Exception (L115-119)
- @brief Define provider error component.
- @details Encapsulates provider error state and operations for AIBar runtime flows with deterministic behavior and explicit interfaces.

### class `class AuthenticationError(ProviderError)` : ProviderError (L123-127)
- @brief Define provider error component.
- @brief Define authentication error component.
- @details Encapsulates provider error state and operations for AIBar runtime flows with deterministic behavior and explicit interfaces.
- @details Encapsulates authentication error state and operations for AIBar runtime flows with deterministic behavior and explicit interfaces.

### class `class RateLimitError(ProviderError)` : ProviderError (L131-135)
- @brief Define authentication error component.
- @brief Define rate limit error component.
- @details Encapsulates authentication error state and operations for AIBar runtime flows with deterministic behavior and explicit interfaces.
- @details Encapsulates rate limit error state and operations for AIBar runtime flows with deterministic behavior and explicit interfaces.

### class `class BaseProvider(ABC)` : ABC (L139-189)
- @brief Define rate limit error component.
- @brief Define base provider component.
- @details Encapsulates rate limit error state and operations for AIBar runtime flows with deterministic behavior and explicit interfaces.
- @details Encapsulates base provider state and operations for AIBar runtime flows with deterministic behavior and explicit interfaces.
- fn `async def fetch(self, window: WindowPeriod = WindowPeriod.DAY_7) -> ProviderResult` (L148-154)
  - @brief Execute fetch.
  - @details Applies fetch logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
  - @param window {WindowPeriod} Input parameter `window`.
  - @return {ProviderResult} Function return value.
- fn `def is_configured(self) -> bool` (L157-162)
  - @brief Execute is configured.
  - @details Applies is configured logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
  - @return {bool} Function return value.
- fn `def get_config_help(self) -> str` (L165-170)
  - @brief Execute get config help.
  - @details Applies get config help logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
  - @return {str} Function return value.
- fn `def _make_error_result(self, window: WindowPeriod, error: str, raw: dict[str, Any] | None = None) -> ProviderResult` `priv` (L172-189)
  - @brief Execute get config help.
  - @brief Execute make error result.
  - @details Applies get config help logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
  - @details Applies make error result logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
  - @param window {WindowPeriod} Input parameter `window`.
  - @param error {str} Input parameter `error`.
  - @param raw {dict[str, Any] | None} Input parameter `raw`.
  - @return {str} Function return value.
  - @return {ProviderResult} Function return value.

## Symbol Index
|Symbol|Kind|Vis|Lines|Sig|
|---|---|---|---|---|
|`WindowPeriod`|class|pub|15-23|class WindowPeriod(str, Enum)|
|`WindowPeriod.HOUR_5`|var|pub|21||
|`WindowPeriod.DAY_7`|var|pub|22||
|`WindowPeriod.DAY_30`|var|pub|23||
|`ProviderName`|class|pub|26-39|class ProviderName(str, Enum)|
|`ProviderName.AGY`|var|pub|32||
|`ProviderName.OPENAI`|var|pub|33||
|`ProviderName.OPENROUTER`|var|pub|34||
|`ProviderName.COPILOT`|var|pub|35||
|`ProviderName.CODEX`|var|pub|36||
|`ProviderName.GEMINIAI`|var|pub|37||
|`ProviderName.ZAI`|var|pub|38||
|`ProviderName.DEEPSEEK`|var|pub|39||
|`UsageMetrics`|class|pub|42-89|class UsageMetrics(BaseModel)|
|`UsageMetrics.usage_percent`|fn|pub|68-78|def usage_percent(self) -> float | None|
|`UsageMetrics.total_tokens`|fn|pub|81-89|def total_tokens(self) -> int | None|
|`ProviderResult`|class|pub|92-112|class ProviderResult(BaseModel)|
|`ProviderResult.is_error`|fn|pub|106-112|def is_error(self) -> bool|
|`ProviderError`|class|pub|115-119|class ProviderError(Exception)|
|`AuthenticationError`|class|pub|123-127|class AuthenticationError(ProviderError)|
|`RateLimitError`|class|pub|131-135|class RateLimitError(ProviderError)|
|`BaseProvider`|class|pub|139-189|class BaseProvider(ABC)|
|`BaseProvider.fetch`|fn|pub|148-154|async def fetch(self, window: WindowPeriod = WindowPeriod...|
|`BaseProvider.is_configured`|fn|pub|157-162|def is_configured(self) -> bool|
|`BaseProvider.get_config_help`|fn|pub|165-170|def get_config_help(self) -> str|
|`BaseProvider._make_error_result`|fn|priv|172-189|def _make_error_result(self, window: WindowPeriod, error:...|


---

# codex.py | Python | 451L | 22 symbols | 10 imports | 35 comments
> Path: `src/aibar/aibar/providers/codex.py`
- @brief OpenAI Codex usage provider and credential helpers.
- @details Resolves Codex credentials, refreshes OAuth tokens when required, queries usage endpoints, and normalizes quota metrics.

## Imports
```
import json
import os
from contextlib import suppress
from datetime import UTC, datetime
from pathlib import Path
import httpx
from aibar.providers.base import (
from aibar.config import resolve_currency_symbol
from aibar.config import get_api_call_timeout_seconds
from aibar.config import get_api_call_timeout_seconds
```

## Definitions

### fn `def _resolve_provider_currency(raw: dict, provider_name: str) -> str` `priv` (L26-36)
- @brief Resolve currency symbol from raw API response or configured provider default.
- @details Delegates to `resolve_currency_symbol` in `aibar.config` (lazy import).
- @param raw {dict} Raw API response dict.
- @param provider_name {str} Provider name key.
- @return {str} Resolved currency symbol.
- @satisfies REQ-050

### class `class CodexCredentials` (L39-102)
- @brief Define codex credentials component.
- @details Encapsulates codex credentials state and operations for AIBar runtime flows with deterministic behavior and explicit interfaces.
- fn `def __init__(# nosec B107 self, access_token: str, refresh_token: str = "", id_token: str = "", account_id: str | None = None, last_refresh: datetime | None = None,) -> None` `priv` (L45-67)
  - @brief Define codex credentials component.
  - @brief Execute init.
  - @details Encapsulates codex credentials state and operations for AIBar runtime flows with deterministic behavior and explicit interfaces.
  - @details Applies init logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
  - @param access_token {str} Input parameter `access_token`.
  - @param refresh_token {str} Input parameter `refresh_token`.
  - @param id_token {str} Input parameter `id_token`.
  - @param account_id {str | None} Input parameter `account_id`.
  - @param last_refresh {datetime | None} Input parameter `last_refresh`.
  - @return {None} Function return value.
- fn `def needs_refresh(self) -> bool` (L69-78)
  - @brief Execute needs refresh.
  - @details Applies needs refresh logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
  - @return {bool} Function return value.
- fn `def from_auth_json(cls, data: dict) -> "CodexCredentials"` (L81-102)
  - @brief Execute from auth json.
  - @details Applies from auth json logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
  - @param data {dict} Input parameter `data`.
  - @return {'CodexCredentials'} Function return value.

### class `class CodexCredentialStore` (L105-192)
- @brief Define codex credential store component.
- @details Encapsulates codex credential store state and operations for AIBar runtime flows with deterministic behavior and explicit interfaces.
- fn `def codex_home(self) -> Path` (L112-120)
  - @brief Execute codex home.
  - @details Applies codex home logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
  - @return {Path} Function return value.
- fn `def auth_file(self) -> Path` (L123-129)
  - @brief Execute auth file.
  - @details Applies auth file logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
  - @return {Path} Function return value.
- fn `def load(self) -> CodexCredentials | None` (L131-168)
  - @brief Execute load.
  - @details Applies load logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
  - @return {CodexCredentials | None} Function return value.
- fn `def save(self, credentials: CodexCredentials) -> None` (L170-192)
  - @brief Execute save.
  - @details Applies save logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
  - @param credentials {CodexCredentials} Input parameter `credentials`.
  - @return {None} Function return value.

### class `class CodexTokenRefresher` (L195-258)
- @brief Define codex token refresher component.
- @details Encapsulates codex token refresher state and operations for AIBar runtime flows with deterministic behavior and explicit interfaces.
- var `REFRESH_URL = "https://auth.openai.com/oauth/token"` (L201)
  - @brief Define codex token refresher component.
  - @details Encapsulates codex token refresher state and operations for AIBar runtime flows with deterministic behavior and explicit interfaces.
- var `CLIENT_ID = "app_EMoamEEZ73f0CkXaXp7hrann"` (L202)
- fn `async def refresh(self, credentials: CodexCredentials) -> CodexCredentials` (L204-258)
  - @brief Execute refresh.
  - @details Applies refresh logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
  - @param credentials {CodexCredentials} Input parameter `credentials`.
  - @return {CodexCredentials} Function return value.
  - @throws {Exception} Propagates explicit raised error states from internal validation or provider operations.

### class `class CodexProvider(BaseProvider)` : BaseProvider (L261-451)
- @brief Define codex provider component.
- @details Encapsulates codex provider state and operations for AIBar runtime flows with deterministic behavior and explicit interfaces.
- var `BASE_URL = "https://chatgpt.com/backend-api"` (L270)
- var `USAGE_PATH = "/wham/usage"` (L271)
- fn `def __init__(self, credentials: CodexCredentials | None = None) -> None` `priv` (L273-282)
  - @brief Execute init.
  - @details Applies init logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
  - @param credentials {CodexCredentials | None} Input parameter `credentials`.
  - @return {None} Function return value.
- fn `def is_configured(self) -> bool` (L284-290)
  - @brief Execute is configured.
  - @details Applies is configured logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
  - @return {bool} Function return value.
- fn `def get_config_help(self) -> str` (L292-309)
  - @brief Execute get config help.
  - @details Applies get config help logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
  - @return {str} Function return value.
- fn `async def fetch(self, window: WindowPeriod = WindowPeriod.DAY_7) -> ProviderResult` (L311-398)
  - @brief Execute fetch.
  - @details Applies fetch logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
  - @param window {WindowPeriod} Input parameter `window`.
  - @return {ProviderResult} Function return value.
  - @throws {Exception} Propagates explicit raised error states from internal validation or provider operations.
- fn `def _parse_response(self, data: dict, window: WindowPeriod) -> ProviderResult` `priv` (L400-451)
  - @brief Execute parse response.
  - @details Applies parse response logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
  - @param data {dict} Input parameter `data`.
  - @param window {WindowPeriod} Input parameter `window`.
  - @return {ProviderResult} Function return value.

## Symbol Index
|Symbol|Kind|Vis|Lines|Sig|
|---|---|---|---|---|
|`_resolve_provider_currency`|fn|priv|26-36|def _resolve_provider_currency(raw: dict, provider_name: ...|
|`CodexCredentials`|class|pub|39-102|class CodexCredentials|
|`CodexCredentials.__init__`|fn|priv|45-67|def __init__(# nosec B107 self, access_token: str, refres...|
|`CodexCredentials.needs_refresh`|fn|pub|69-78|def needs_refresh(self) -> bool|
|`CodexCredentials.from_auth_json`|fn|pub|81-102|def from_auth_json(cls, data: dict) -> "CodexCredentials"|
|`CodexCredentialStore`|class|pub|105-192|class CodexCredentialStore|
|`CodexCredentialStore.codex_home`|fn|pub|112-120|def codex_home(self) -> Path|
|`CodexCredentialStore.auth_file`|fn|pub|123-129|def auth_file(self) -> Path|
|`CodexCredentialStore.load`|fn|pub|131-168|def load(self) -> CodexCredentials | None|
|`CodexCredentialStore.save`|fn|pub|170-192|def save(self, credentials: CodexCredentials) -> None|
|`CodexTokenRefresher`|class|pub|195-258|class CodexTokenRefresher|
|`CodexTokenRefresher.REFRESH_URL`|var|pub|201||
|`CodexTokenRefresher.CLIENT_ID`|var|pub|202||
|`CodexTokenRefresher.refresh`|fn|pub|204-258|async def refresh(self, credentials: CodexCredentials) ->...|
|`CodexProvider`|class|pub|261-451|class CodexProvider(BaseProvider)|
|`CodexProvider.BASE_URL`|var|pub|270||
|`CodexProvider.USAGE_PATH`|var|pub|271||
|`CodexProvider.__init__`|fn|priv|273-282|def __init__(self, credentials: CodexCredentials | None =...|
|`CodexProvider.is_configured`|fn|pub|284-290|def is_configured(self) -> bool|
|`CodexProvider.get_config_help`|fn|pub|292-309|def get_config_help(self) -> str|
|`CodexProvider.fetch`|fn|pub|311-398|async def fetch(self, window: WindowPeriod = WindowPeriod...|
|`CodexProvider._parse_response`|fn|priv|400-451|def _parse_response(self, data: dict, window: WindowPerio...|


---

# copilot.py | Python | 602L | 30 symbols | 15 imports | 31 comments
> Path: `src/aibar/aibar/providers/copilot.py`
- @brief GitHub Copilot usage provider and device-flow authentication.
- @details Handles device-code authorization, token storage resolution, Copilot quota retrieval, and normalization to provider result schema.

## Imports
```
import json
import math
import os
from contextlib import suppress
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
import httpx
from aibar.providers.base import (
from aibar.config import resolve_currency_symbol
from aibar.config import get_api_call_timeout_seconds
import asyncio
from aibar.config import get_api_call_timeout_seconds
from aibar.config import get_api_call_timeout_seconds
from aibar.config import (
```

## Definitions

### fn `def _resolve_provider_currency(raw: dict, provider_name: str) -> str` `priv` (L28-38)
- @brief Resolve currency symbol from raw API response or configured provider default.
- @details Delegates to `resolve_currency_symbol` in `aibar.config` (lazy import).
- @param raw {dict} Raw API response dict.
- @param provider_name {str} Provider name key.
- @return {str} Resolved currency symbol.
- @satisfies REQ-050

### class `class CopilotDeviceFlow` (L41-131)
- @brief Define copilot device flow component.
- @details Encapsulates copilot device flow state and operations for AIBar runtime flows with deterministic behavior and explicit interfaces.
- var `CLIENT_ID = "Iv1.b507a08c87ecfe98"` (L48)
- var `SCOPES = "read:user"` (L49)
- var `DEVICE_CODE_URL = "https://github.com/login/device/code"` (L51)
- var `TOKEN_URL = "https://github.com/login/oauth/access_token"  # nosec B105` (L52)
- fn `async def request_device_code(self) -> dict[str, Any]` (L54-79)
  - @brief Execute request device code.
  - @details Applies request device code logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
  - @return {dict[str, Any]} Function return value.
  - @throws {Exception} Propagates explicit raised error states from internal validation or provider operations.
- fn `async def poll_for_token(self, device_code: str, interval: int = 5) -> str` (L81-131)
  - @brief Execute poll for token.
  - @details Applies poll for token logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
  - @param device_code {str} Input parameter `device_code`.
  - @param interval {int} Input parameter `interval`.
  - @return {str} Function return value.
  - @throws {Exception} Propagates explicit raised error states from internal validation or provider operations.

### class `class CopilotCredentialStore` (L134-177)
- @brief Define copilot credential store component.
- @details Encapsulates copilot credential store state and operations for AIBar runtime flows with deterministic behavior and explicit interfaces.
- var `CONFIG_DIR = Path.home() / ".config" / "aibar"` (L140)
  - @brief Define copilot credential store component.
  - @details Encapsulates copilot credential store state and operations for AIBar runtime flows with deterministic behavior and explicit interfaces.
- var `CREDS_FILE = CONFIG_DIR / "copilot.json"` (L141)
- fn `def load_token(self) -> str | None` (L143-163)
  - @brief Resolve the stored Copilot API token.
  - @details Applies two-step precedence with O(1) filesystem access per step: (1) `GITHUB_TOKEN` environment variable, (2) `access_token` field in `~/.config/aibar/copilot.json`. Unreadable or malformed JSON files normalize to no token. Time complexity O(1); space complexity O(1).
  - @return {str | None} Resolved token or None when unavailable.
- fn `def save_token(self, token: str) -> None` (L165-177)
  - @brief Execute save token.
  - @details Applies save token logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
  - @param token {str} Input parameter `token`.
  - @return {None} Function return value.

### class `class CopilotProvider(BaseProvider)` : BaseProvider (L180-602)
- @brief Define copilot provider component.
- @details Encapsulates copilot provider state and operations for AIBar runtime flows with deterministic behavior and explicit interfaces.
- var `USAGE_URL = "https://api.github.com/copilot_internal/user"` (L187)
  - @brief Define copilot provider component.
  - @details Encapsulates copilot provider state and operations for AIBar runtime flows with deterministic behavior and explicit interfaces.
- var `EDITOR_VERSION = "vscode/1.96.2"` (L190)
- var `PLUGIN_VERSION = "copilot-chat/0.26.7"` (L191)
- var `USER_AGENT = "GitHubCopilotChat/0.26.7"` (L192)
- var `API_VERSION = "2025-04-01"` (L193)
- fn `def __init__(self, token: str | None = None) -> None` `priv` (L195-203)
  - @brief Execute init.
  - @details Applies init logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
  - @param token {str | None} Input parameter `token`.
  - @return {None} Function return value.
- fn `def is_configured(self) -> bool` (L205-211)
  - @brief Execute is configured.
  - @details Applies is configured logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
  - @return {bool} Function return value.
- fn `def get_config_help(self) -> str` (L213-228)
  - @brief Execute get config help.
  - @details Applies get config help logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
  - @return {str} Function return value.
- fn `async def fetch(self, window: WindowPeriod = WindowPeriod.DAY_7) -> ProviderResult` (L230-307)
  - @brief Execute fetch.
  - @details Applies fetch logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
  - @param window {WindowPeriod} Input parameter `window`.
  - @return {ProviderResult} Function return value.
  - @throws {Exception} Propagates explicit raised error states from internal validation or provider operations.
- fn `def _parse_response(self, data: dict, window: WindowPeriod) -> ProviderResult` `priv` (L309-570)
  - @brief Normalize Copilot quota payload to ProviderResult.
  - @details Resolves quota snapshot fields and computes Copilot premium-request overage from normalized `remaining` semantics: when `remaining >= 0`, overage is `0`; when `remaining < 0`, overage is `-remaining`. Computes `premium_requests_extra_cost = premium_requests_extra * copilot_extra_premium_request_cost`, sets `metrics.cost` to the computed overage monetary value (fallback `0.0`), and persists normalized premium-overage fields in `raw` for CLI and GNOME rendering.
  - @param data {dict} Raw Copilot API JSON payload.
  - @param window {WindowPeriod} Effective window (`30d` for Copilot).
  - @return {ProviderResult} Normalized provider result payload.
  - @satisfies REQ-012
  - @satisfies REQ-116
  - @satisfies REQ-117
  - @satisfies REQ-118
- fn `def _coerce_float(value: Any) -> float | None` `priv` (L328-341)
  - @brief Normalize Copilot quota payload to ProviderResult.
  - @brief Parse one finite numeric value to float.
  - @details Resolves quota snapshot fields and computes Copilot premium-request
overage from normalized `remaining` semantics: when `remaining >= 0`,
overage is `0`; when `remaining < 0`, overage is `-remaining`. Computes
`premium_requests_extra_cost = premium_requests_extra * copilot_extra_premium_request_cost`,
sets `metrics.cost` to the computed overage monetary value (fallback `0.0`),
and persists normalized premium-overage fields in `raw` for CLI and GNOME rendering.
  - @details Returns None for non-numeric values and non-finite floats.
  - @param data {dict} Raw Copilot API JSON payload.
  - @param window {WindowPeriod} Effective window (`30d` for Copilot).
  - @param value {object} Candidate numeric value.
  - @return {ProviderResult} Normalized provider result payload.
  - @return {float | None} Parsed finite float or None.
  - @satisfies REQ-012
  - @satisfies REQ-116
  - @satisfies REQ-117
  - @satisfies REQ-118
- fn `def _first_numeric(snapshot: dict[str, Any], keys: tuple[str, ...]) -> float | None` `priv` (L343-357)
  - @brief Resolve first available numeric field from snapshot keys.
  - @details Scans keys in order and returns the first finite numeric value.
  - @param snapshot {dict[str, Any]} Snapshot payload mapping.
  - @param keys {tuple[str, ...]} Candidate key sequence.
  - @return {float | None} First parsed float value or None.
- fn `def _get_snapshot(key_camel: str, key_snake: str) -> dict` `priv` (L359-366)
  - @brief Resolve one quota snapshot object by camel/snake aliases.
  - @param key_camel {str} CamelCase snapshot key.
  - @param key_snake {str} snake_case snapshot key.
  - @return {dict} Snapshot mapping or empty dict.
- fn `def _extract_quota_data(snapshot: dict) -> tuple[float | None, float | None]` `priv` (L368-391)
  - @brief Extract remaining and limit values from one quota snapshot.
  - @details Prefers entitlement/remaining numeric values and falls back to percentage-normalized `(remaining_percent, 100.0)` representation.
  - @param snapshot {dict} Snapshot payload mapping.
  - @return {tuple[float | None, float | None]} Tuple `(remaining, limit)`.
- fn `def _extract_premium_request_dimensions(snapshot: dict[str, Any],) -> tuple[float | None, float | None, float | None]` `priv` (L393-472)
  - @brief Extract premium request usage dimensions from Copilot quota snapshot.
  - @details Normalizes current-period premium-request count, included-plan premium-request quota, and computed extra-request count. When direct `premium_requests_extra` is absent, derives value from usage vs quota.
  - @param snapshot {dict[str, Any]} Premium snapshot payload.
  - @return {tuple[float | None, float | None, float | None]} Tuple `(premium_requests, premium_requests_included, premium_requests_extra)`.
- fn `async def login(self) -> str` (L572-602)
  - @brief Execute login.
  - @details Applies login logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
  - @return {str} Function return value.

## Symbol Index
|Symbol|Kind|Vis|Lines|Sig|
|---|---|---|---|---|
|`_resolve_provider_currency`|fn|priv|28-38|def _resolve_provider_currency(raw: dict, provider_name: ...|
|`CopilotDeviceFlow`|class|pub|41-131|class CopilotDeviceFlow|
|`CopilotDeviceFlow.CLIENT_ID`|var|pub|48||
|`CopilotDeviceFlow.SCOPES`|var|pub|49||
|`CopilotDeviceFlow.DEVICE_CODE_URL`|var|pub|51||
|`CopilotDeviceFlow.TOKEN_URL`|var|pub|52||
|`CopilotDeviceFlow.request_device_code`|fn|pub|54-79|async def request_device_code(self) -> dict[str, Any]|
|`CopilotDeviceFlow.poll_for_token`|fn|pub|81-131|async def poll_for_token(self, device_code: str, interval...|
|`CopilotCredentialStore`|class|pub|134-177|class CopilotCredentialStore|
|`CopilotCredentialStore.CONFIG_DIR`|var|pub|140||
|`CopilotCredentialStore.CREDS_FILE`|var|pub|141||
|`CopilotCredentialStore.load_token`|fn|pub|143-163|def load_token(self) -> str | None|
|`CopilotCredentialStore.save_token`|fn|pub|165-177|def save_token(self, token: str) -> None|
|`CopilotProvider`|class|pub|180-602|class CopilotProvider(BaseProvider)|
|`CopilotProvider.USAGE_URL`|var|pub|187||
|`CopilotProvider.EDITOR_VERSION`|var|pub|190||
|`CopilotProvider.PLUGIN_VERSION`|var|pub|191||
|`CopilotProvider.USER_AGENT`|var|pub|192||
|`CopilotProvider.API_VERSION`|var|pub|193||
|`CopilotProvider.__init__`|fn|priv|195-203|def __init__(self, token: str | None = None) -> None|
|`CopilotProvider.is_configured`|fn|pub|205-211|def is_configured(self) -> bool|
|`CopilotProvider.get_config_help`|fn|pub|213-228|def get_config_help(self) -> str|
|`CopilotProvider.fetch`|fn|pub|230-307|async def fetch(self, window: WindowPeriod = WindowPeriod...|
|`CopilotProvider._parse_response`|fn|priv|309-570|def _parse_response(self, data: dict, window: WindowPerio...|
|`CopilotProvider._coerce_float`|fn|priv|328-341|def _coerce_float(value: Any) -> float | None|
|`CopilotProvider._first_numeric`|fn|priv|343-357|def _first_numeric(snapshot: dict[str, Any], keys: tuple[...|
|`CopilotProvider._get_snapshot`|fn|priv|359-366|def _get_snapshot(key_camel: str, key_snake: str) -> dict|
|`CopilotProvider._extract_quota_data`|fn|priv|368-391|def _extract_quota_data(snapshot: dict) -> tuple[float | ...|
|`CopilotProvider._extract_premium_request_dimensions`|fn|priv|393-472|def _extract_premium_request_dimensions(snapshot: dict[st...|
|`CopilotProvider.login`|fn|pub|572-602|async def login(self) -> str|


---

# deepseek.py | Python | 280L | 6 symbols | 4 imports | 9 comments
> Path: `src/aibar/aibar/providers/deepseek.py`
- @brief DeepSeek account balance provider.
- @details Fetches the DeepSeek account balance document
(`GET https://api.deepseek.com/user/balance`) authenticated with the inference
API key and projects the `is_available` flag plus the `balance_infos[]` records
into normalized provider metrics. The DeepSeek API key authorizes balance
retrieval only: no public aggregated per-key usage, request, or token report is
exposed, so this provider MUST NOT fabricate usage counters.

## Imports
```
import math
import httpx
from aibar.providers.base import (
from aibar.config import config
```

## Definitions

### class `class DeepSeekProvider(BaseProvider)` : BaseProvider (L27-280)
- @brief Define DeepSeek balance provider component.
- @details Encapsulates DeepSeek balance retrieval and normalization for AIBar runtime flows. One HTTP request returns the availability flag and the per-currency balance buckets (`currency`, `total_balance`, `granted_balance`, `topped_up_balance`); the provider normalizes them into `raw.deepseek_balance_infos` records and one aggregate `UsageMetrics` monetary value while leaving every usage counter unset.
- @satisfies REQ-239
- @satisfies REQ-243
- @satisfies REQ-250
- var `BALANCE_URL = "https://api.deepseek.com/user/balance"` (L42)
  - @brief Define DeepSeek balance provider component.
  - @details Encapsulates DeepSeek balance retrieval and normalization for AIBar
runtime flows. One HTTP request returns the availability flag and the
per-currency balance buckets (`currency`, `total_balance`,
`granted_balance`, `topped_up_balance`); the provider normalizes them into
`raw.deepseek_balance_infos` records and one aggregate `UsageMetrics`
monetary value while leaving every usage counter unset.
  - @satisfies REQ-239
  - @satisfies REQ-243
  - @satisfies REQ-250
- var `TOKEN_ENV_VAR = "DEEPSEEK_API_KEY"  # nosec B105` (L43)
- fn `def __init__(self, api_key: str | None = None) -> None` `priv` (L45-61)
  - @brief Initialize DeepSeek provider with optional explicit API key.
  - @details When `api_key` is provided it takes precedence; otherwise the key is resolved from `Config.get_token(ProviderName.DEEPSEEK)` using the `DEEPSEEK_API_KEY` environment variable -> `~/.config/aibar/env` precedence chain.
  - @param api_key {str | None} Optional explicit DeepSeek API key.
  - @return {None} Function return value.
  - @satisfies REQ-240
- fn `def is_configured(self) -> bool` (L63-69)
  - @brief Report whether the DeepSeek API key is available.
  - @return {bool} True when a non-empty API key is resolved.
  - @satisfies REQ-240
- fn `def get_config_help(self) -> str` (L71-88)
  - @brief Render DeepSeek configuration guidance.
  - @details Documents that the inference API key authorizes the balance endpoint only, so no aggregated per-key usage report is available.
  - @return {str} Human-readable configuration help text.
  - @satisfies REQ-250

## Symbol Index
|Symbol|Kind|Vis|Lines|Sig|
|---|---|---|---|---|
|`DeepSeekProvider`|class|pub|27-280|class DeepSeekProvider(BaseProvider)|
|`DeepSeekProvider.BALANCE_URL`|var|pub|42||
|`DeepSeekProvider.TOKEN_ENV_VAR`|var|pub|43||
|`DeepSeekProvider.__init__`|fn|priv|45-61|def __init__(self, api_key: str | None = None) -> None|
|`DeepSeekProvider.is_configured`|fn|pub|63-69|def is_configured(self) -> bool|
|`DeepSeekProvider.get_config_help`|fn|pub|71-88|def get_config_help(self) -> str|


---

# geminiai.py | Python | 957L | 4 symbols | 16 imports | 45 comments
> Path: `src/aibar/aibar/providers/geminiai.py`
- @brief GeminiAI provider with Google service-account authentication, Cloud Monitoring, and BigQuery billing integration.
- @details Implements service-account key credential persistence and validation,
usage retrieval from Cloud Monitoring and latest-available billing-period retrieval
from BigQuery, then normalizes results into AIBar provider result contracts.

## Imports
```
from __future__ import annotations
import asyncio
import json
import os
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from google.api_core.exceptions import GoogleAPICallError  # pyright: ignore[reportMissingImports]
from google.auth.credentials import Credentials as AuthCredentials
from google.auth.exceptions import GoogleAuthError
from google.cloud import bigquery  # pyright: ignore[reportAttributeAccessIssue]
from google.oauth2.service_account import Credentials as ServiceAccountCredentials
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from aibar.providers.base import (
```

## Definitions

- var `GEMINIAI_SERVICE_ACCOUNT_PATH = Path.home() / ".config" / "aibar" / "geminiai_service_account.json"` (L42)
- var `GEMINIAI_PROJECT_ID_ENV_VAR = "GEMINIAI_PROJECT_ID"` (L43)
- var `DEFAULT_BILLING_DATASET_ID = "billing_data"` (L44)
- var `BILLING_TABLE_PREFIX = "gcp_billing_export_v1_"` (L45)
## Symbol Index
|Symbol|Kind|Vis|Lines|Sig|
|---|---|---|---|---|
|`GEMINIAI_SERVICE_ACCOUNT_PATH`|var|pub|42||
|`GEMINIAI_PROJECT_ID_ENV_VAR`|var|pub|43||
|`DEFAULT_BILLING_DATASET_ID`|var|pub|44||
|`BILLING_TABLE_PREFIX`|var|pub|45||


---

# openai_usage.py | Python | 246L | 12 symbols | 8 imports | 15 comments
> Path: `src/aibar/aibar/providers/openai_usage.py`
- @brief OpenAI organization usage provider.
- @details Retrieves organization completion usage and cost buckets, aggregates counters, and maps response data to normalized provider metrics.

## Imports
```
import asyncio
from datetime import UTC, datetime, timedelta
import httpx
from aibar.providers.base import (
from aibar.config import config
from aibar.config import get_api_call_timeout_seconds
from aibar.config import load_runtime_config
from aibar.config import resolve_currency_symbol
```

## Definitions

### class `class OpenAIUsageProvider(BaseProvider)` : BaseProvider (L23-246)
- @brief Define open a i usage provider component.
- @details Encapsulates open a i usage provider state and operations for AIBar runtime flows with deterministic behavior and explicit interfaces.
- var `BASE_URL = "https://api.openai.com/v1/organization"` (L30)
  - @brief Define open a i usage provider component.
  - @details Encapsulates open a i usage provider state and operations for AIBar runtime flows with deterministic behavior and explicit interfaces.
- var `TOKEN_ENV_VAR = "OPENAI_ADMIN_KEY"  # nosec B105` (L31)
- fn `def __init__(self, api_key: str | None = None) -> None` `priv` (L33-44)
  - @brief Execute init.
  - @details Applies init logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
  - @param api_key {str | None} Input parameter `api_key`.
  - @return {None} Function return value.
- fn `def is_configured(self) -> bool` (L46-52)
  - @brief Execute is configured.
  - @details Applies is configured logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
  - @return {bool} Function return value.
- fn `def get_config_help(self) -> str` (L54-66)
  - @brief Execute get config help.
  - @details Applies get config help logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
  - @return {str} Function return value.
- fn `def _get_time_range(self, window: WindowPeriod) -> tuple[int, int]` `priv` (L68-78)
  - @brief Execute get time range.
  - @details Applies get time range logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
  - @param window {WindowPeriod} Input parameter `window`.
  - @return {tuple[int, int]} Function return value.
- fn `async def fetch(self, window: WindowPeriod = WindowPeriod.DAY_7) -> ProviderResult` (L80-118)
  - @brief Execute fetch.
  - @details Applies fetch logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
  - @param window {WindowPeriod} Input parameter `window`.
  - @return {ProviderResult} Function return value.
  - @throws {Exception} Propagates explicit raised error states from internal validation or provider operations.
- fn `async def _fetch_usage(self, client: httpx.AsyncClient, headers: dict, start_time: int, end_time: int,) -> dict` `priv` (L120-146)
  - @brief Execute fetch usage.
  - @details Applies fetch usage logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
  - @param client {httpx.AsyncClient} Input parameter `client`.
  - @param headers {dict} Input parameter `headers`.
  - @param start_time {int} Input parameter `start_time`.
  - @param end_time {int} Input parameter `end_time`.
  - @return {dict} Function return value.
- fn `async def _fetch_costs(self, client: httpx.AsyncClient, headers: dict, start_time: int, end_time: int,) -> dict` `priv` (L148-174)
  - @brief Execute fetch costs.
  - @details Applies fetch costs logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
  - @param client {httpx.AsyncClient} Input parameter `client`.
  - @param headers {dict} Input parameter `headers`.
  - @param start_time {int} Input parameter `start_time`.
  - @param end_time {int} Input parameter `end_time`.
  - @return {dict} Function return value.
- fn `def _check_response(self, response: httpx.Response) -> None` `priv` (L176-191)
  - @brief Execute check response.
  - @details Applies check response logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
  - @param response {httpx.Response} Input parameter `response`.
  - @return {None} Function return value.
  - @throws {Exception} Propagates explicit raised error states from internal validation or provider operations.
- fn `def _build_result(self, window: WindowPeriod, usage_data: dict, costs_data: dict) -> ProviderResult` `priv` (L193-246)
  - @brief Execute build result.
  - @details Applies build result logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
  - @param window {WindowPeriod} Input parameter `window`.
  - @param usage_data {dict} Input parameter `usage_data`.
  - @param costs_data {dict} Input parameter `costs_data`.
  - @return {ProviderResult} Function return value.
  - @satisfies REQ-050

## Symbol Index
|Symbol|Kind|Vis|Lines|Sig|
|---|---|---|---|---|
|`OpenAIUsageProvider`|class|pub|23-246|class OpenAIUsageProvider(BaseProvider)|
|`OpenAIUsageProvider.BASE_URL`|var|pub|30||
|`OpenAIUsageProvider.TOKEN_ENV_VAR`|var|pub|31||
|`OpenAIUsageProvider.__init__`|fn|priv|33-44|def __init__(self, api_key: str | None = None) -> None|
|`OpenAIUsageProvider.is_configured`|fn|pub|46-52|def is_configured(self) -> bool|
|`OpenAIUsageProvider.get_config_help`|fn|pub|54-66|def get_config_help(self) -> str|
|`OpenAIUsageProvider._get_time_range`|fn|priv|68-78|def _get_time_range(self, window: WindowPeriod) -> tuple[...|
|`OpenAIUsageProvider.fetch`|fn|pub|80-118|async def fetch(self, window: WindowPeriod = WindowPeriod...|
|`OpenAIUsageProvider._fetch_usage`|fn|priv|120-146|async def _fetch_usage(self, client: httpx.AsyncClient, h...|
|`OpenAIUsageProvider._fetch_costs`|fn|priv|148-174|async def _fetch_costs(self, client: httpx.AsyncClient, h...|
|`OpenAIUsageProvider._check_response`|fn|priv|176-191|def _check_response(self, response: httpx.Response) -> None|
|`OpenAIUsageProvider._build_result`|fn|priv|193-246|def _build_result(self, window: WindowPeriod, usage_data:...|


---

# openrouter.py | Python | 310L | 7 symbols | 4 imports | 12 comments
> Path: `src/aibar/aibar/providers/openrouter.py`
- @brief OpenRouter key usage and credit provider.
- @details Fetches key usage snapshots and credit limits, then transforms provider payloads into normalized cost and credit quota metrics. Exposes the all-time API usage total (`data.usage`) as `UsageMetrics.total_cost`; the key API exposes no per-key request/token counters so those metrics stay `None`.

## Imports
```
import math
import httpx
from aibar.providers.base import (
from aibar.config import config
```

## Definitions

### class `class OpenRouterUsageProvider(BaseProvider)` : BaseProvider (L22-310)
- @brief Define open router usage provider component.
- @details Encapsulates open router usage provider state and operations for AIBar runtime flows with deterministic behavior and explicit interfaces. The provider issues one key-usage GET to `USAGE_URL` plus one non-fatal account-credits GET to `CREDITS_URL` whose `total_credits`/`total_usage`/`total_available` fields are normalized into `raw.openrouter_credits`.
- var `USAGE_URL = "https://openrouter.ai/api/v1/key"` (L29)
  - @brief Define open router usage provider component.
  - @details Encapsulates open router usage provider state and operations for AIBar runtime flows with deterministic behavior and explicit interfaces. The provider issues one key-usage GET to `USAGE_URL` plus one non-fatal account-credits GET to `CREDITS_URL` whose `total_credits`/`total_usage`/`total_available` fields are normalized into `raw.openrouter_credits`.
- var `CREDITS_URL = "https://openrouter.ai/api/v1/credits"` (L30)
- var `TOKEN_ENV_VAR = "OPENROUTER_API_KEY"  # nosec B105` (L31)
- fn `def __init__(self, api_key: str | None = None) -> None` `priv` (L33-44)
  - @brief Execute init.
  - @details Applies init logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
  - @param api_key {str | None} Input parameter `api_key`.
  - @return {None} Function return value.
- fn `def is_configured(self) -> bool` (L46-52)
  - @brief Execute is configured.
  - @details Applies is configured logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
  - @return {bool} Function return value.
- fn `def get_config_help(self) -> str` (L54-65)
  - @brief Execute get config help.
  - @details Applies get config help logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
  - @return {str} Function return value.

## Symbol Index
|Symbol|Kind|Vis|Lines|Sig|
|---|---|---|---|---|
|`OpenRouterUsageProvider`|class|pub|22-310|class OpenRouterUsageProvider(BaseProvider)|
|`OpenRouterUsageProvider.USAGE_URL`|var|pub|29||
|`OpenRouterUsageProvider.CREDITS_URL`|var|pub|30||
|`OpenRouterUsageProvider.TOKEN_ENV_VAR`|var|pub|31||
|`OpenRouterUsageProvider.__init__`|fn|priv|33-44|def __init__(self, api_key: str | None = None) -> None|
|`OpenRouterUsageProvider.is_configured`|fn|pub|46-52|def is_configured(self) -> bool|
|`OpenRouterUsageProvider.get_config_help`|fn|pub|54-65|def get_config_help(self) -> str|


---

# zai.py | Python | 400L | 6 symbols | 4 imports | 14 comments
> Path: `src/aibar/aibar/providers/zai.py`
- @brief Z.ai quota usage provider.
- @details Fetches the Z.ai account quota-limit document from the Z.ai monitor API
and projects the returned limit entries into normalized per-quota usage metrics
covering the `5h` Quota, the `1w` Quota, and the `1m` Quota.

## Imports
```
from datetime import UTC, datetime, timedelta
import httpx
from aibar.providers.base import (
from aibar.config import config
```

## Definitions

### class `class ZaiProvider(BaseProvider)` : BaseProvider (L27-400)
- @brief Define Z.ai quota provider component.
- @details Encapsulates Z.ai quota retrieval and normalization for AIBar runtime flows. The provider issues one API call to the Z.ai monitor quota-limit endpoint and parses the three canonical limit entries into one normalized result carrying per-quota percentages, reset times, and (for the monthly web-search quota) usage/limit/remaining counters.
- @satisfies REQ-134
- @satisfies REQ-136
- @satisfies REQ-141
- var `QUOTA_URL = "https://api.z.ai/api/monitor/usage/quota/limit"` (L41)
  - @brief Define Z.ai quota provider component.
  - @details Encapsulates Z.ai quota retrieval and normalization for AIBar
runtime flows. The provider issues one API call to the Z.ai monitor
quota-limit endpoint and parses the three canonical limit entries into one
normalized result carrying per-quota percentages, reset times, and (for the
monthly web-search quota) usage/limit/remaining counters.
  - @satisfies REQ-134
  - @satisfies REQ-136
  - @satisfies REQ-141
- var `TOKEN_ENV_VAR = "ZAI_API_KEY"  # nosec B105` (L42)
- fn `def __init__(self, api_key: str | None = None) -> None` `priv` (L47-62)
  - @brief Initialize Z.ai provider with optional explicit API key.
  - @details When `api_key` is provided it takes precedence; otherwise the key is resolved from `Config.get_token(ProviderName.ZAI)` using the `ZAI_API_KEY` env var -> `~/.config/aibar/env` precedence chain.
  - @param api_key {str | None} Optional explicit Z.ai API key.
  - @return {None} Function return value.
  - @satisfies REQ-135
- fn `def is_configured(self) -> bool` (L64-70)
  - @brief Report whether the Z.ai API key is available.
  - @return {bool} True when a non-empty API key is resolved.
  - @satisfies REQ-135
- fn `def get_config_help(self) -> str` (L72-82)
  - @brief Render Z.ai configuration guidance.
  - @return {str} Human-readable configuration help text.

## Symbol Index
|Symbol|Kind|Vis|Lines|Sig|
|---|---|---|---|---|
|`ZaiProvider`|class|pub|27-400|class ZaiProvider(BaseProvider)|
|`ZaiProvider.QUOTA_URL`|var|pub|41||
|`ZaiProvider.TOKEN_ENV_VAR`|var|pub|42||
|`ZaiProvider.__init__`|fn|priv|47-62|def __init__(self, api_key: str | None = None) -> None|
|`ZaiProvider.is_configured`|fn|pub|64-70|def is_configured(self) -> bool|
|`ZaiProvider.get_config_help`|fn|pub|72-82|def get_config_help(self) -> str|


---

## Traceability Index (SRS -> Symbols)

| Requirement ID | Symbols |
|---|---|
| **CTN-002** | `src/aibar/aibar/providers/base.py:UsageMetrics (L42)` |
| **CTN-003** | `src/aibar/aibar/config.py:get_api_call_timeout_seconds (L661)` |
| **CTN-004** | `src/aibar/aibar/cli.py:_serialize_results_payload (L1974)`, `src/aibar/aibar/cli.py:_empty_cache_document (L1992)`, `src/aibar/aibar/cli.py:_normalize_cache_document (L2007)`, `src/aibar/aibar/cli.py:_fetch_result (L2771)`, `src/aibar/aibar/cli.py:_refresh_and_persist_cache_payload (L2824)`, `src/aibar/aibar/config.py:load_cli_cache (L457)`, `src/aibar/aibar/config.py:save_cli_cache (L516)` |
| **CTN-008** | `src/aibar/aibar/config.py:RuntimeConfig (L50)`, `src/aibar/aibar/config.py:load_runtime_config (L329)`, `src/aibar/aibar/config.py:save_runtime_config (L415)` |
| **CTN-009** | `src/aibar/aibar/cli.py:_serialize_idle_time_state (L2310)`, `src/aibar/aibar/config.py:IdleTimeState (L114)`, `src/aibar/aibar/config.py:build_idle_time_state (L543)`, `src/aibar/aibar/config.py:load_idle_time (L578)`, `src/aibar/aibar/config.py:save_idle_time (L609)` |
| **CTN-011** | `src/aibar/aibar/cli.py:_fetch_startup_latest_release (L566)`, `src/aibar/aibar/cli.py:_emit_version_option_release_report (L1267)` |
| **CTN-012** | `src/aibar/aibar/cli.py:_fetch_startup_latest_release (L566)` |
| **CTN-013** | `src/aibar/aibar/cli.py:_startup_idle_state_path (L349)`, `src/aibar/aibar/cli.py:_startup_human_timestamp (L359)`, `src/aibar/aibar/cli.py:_load_startup_idle_state (L390)`, `src/aibar/aibar/cli.py:_startup_idle_epochs (L410)`, `src/aibar/aibar/cli.py:_save_startup_idle_state (L432)`, `src/aibar/aibar/cli.py:_run_startup_update_preflight (L737)` |
| **CTN-014** | `src/aibar/aibar/cli.py:_run_startup_update_preflight (L737)` |
| **CTN-015** | `src/aibar/aibar/cli.py:_resolve_github_upgrade_lifecycle_command (L907)`, `src/aibar/aibar/cli.py:_resolve_upgrade_lifecycle_command (L945)`, `src/aibar/aibar/cli.py:_resolve_lifecycle_subprocess_env (L981)`, `src/aibar/aibar/cli.py:_execute_lifecycle_subprocess (L1010)`, `src/aibar/aibar/cli.py:_emit_non_linux_lifecycle_guidance (L1107)`, `src/aibar/aibar/cli.py:_handle_upgrade_option (L1134)`, `src/aibar/aibar/cli.py:_handle_uninstall_option (L1185)` |
| **CTN-017** | `src/aibar/aibar/cli.py:_enabled_provider_keys (L2273)`, `src/aibar/aibar/cli.py:_serialize_enabled_providers (L2293)`, `src/aibar/aibar/config.py:RuntimeConfig (L50)`, `src/aibar/aibar/config.py:save_runtime_config (L415)`, `src/aibar/aibar/config.py:resolve_enabled_providers (L433)` |
| **CTN-020** | `src/aibar/aibar/__init__.py:PROGRAM_NAME (L16)`, `src/aibar/aibar/cli.py:_normalize_github_release_tag (L548)`, `src/aibar/aibar/cli.py:_fetch_github_latest_release (L630)`, `src/aibar/aibar/cli.py:_emit_version_option_release_report (L1267)` |
| **DES-004** | `src/aibar/aibar/config.py:_sanitize_cache_payload (L294)`, `src/aibar/aibar/config.py:clean (L306)`, `src/aibar/aibar/config.py:save_cli_cache (L516)` |
| **DES-006** | `src/aibar/aibar/gnome-extension/aibar@aibar.panel/extension.js:_resetMenuItemFocusVisualState (L342)`, `src/aibar/aibar/gnome-extension/aibar@aibar.panel/extension.js:_startAutoRefresh (L2240)`, `src/aibar/aibar/gnome-extension/aibar@aibar.panel/extension.js:_parseOutput (L2318)` |
| **PRJ-004** | `src/aibar/aibar/gnome-extension/aibar@aibar.panel/extension.js:AIBarExtension (L3043)` |
| **PRJ-008** | `src/aibar/aibar/cli.py:gnome_install (L5662)` |
| **REQ-002** | `src/aibar/aibar/cli.py:_project_next_reset (L2575)`, `src/aibar/aibar/cli.py:_apply_reset_projection (L2607)`, `src/aibar/aibar/cli.py:_build_cached_dual_window_results (L3100)`, `src/aibar/aibar/cli.py:show (L3344)`, `src/aibar/aibar/cli.py:_build_dual_window_section (L4627)`, `src/aibar/aibar/cli.py:_build_dual_window_panel (L4645)` |
| **REQ-003** | `src/aibar/aibar/cli.py:_serialize_results_payload (L1974)`, `src/aibar/aibar/cli.py:_empty_cache_document (L1992)`, `src/aibar/aibar/cli.py:_normalize_cache_document (L2007)`, `src/aibar/aibar/cli.py:_filter_idle_time_by_provider (L2237)`, `src/aibar/aibar/cli.py:_serialize_idle_time_state (L2310)`, `src/aibar/aibar/cli.py:_serialize_freshness_state (L2326)`, `src/aibar/aibar/cli.py:_serialize_extension_window_labels (L2366)`, `src/aibar/aibar/cli.py:show (L3344)`, `src/aibar/aibar/gnome-extension/aibar@aibar.panel/extension.js:_parseOutput (L2318)` |
| **REQ-005** | `src/aibar/aibar/cli.py:setup (L4944)`, `src/aibar/aibar/config.py:RuntimeConfig (L50)` |
| **REQ-009** | `src/aibar/aibar/cli.py:RetrievalPipelineOutput (L285)`, `src/aibar/aibar/cli.py:_project_cached_window (L2390)`, `src/aibar/aibar/cli.py:_load_cached_results (L2446)`, `src/aibar/aibar/cli.py:_refresh_and_persist_cache_payload (L2824)`, `src/aibar/aibar/cli.py:retrieve_results_via_cache_pipeline (L2906)`, `src/aibar/aibar/cli.py:show (L3344)` |
| **REQ-010** | `src/aibar/aibar/cli.py:_fixed_effective_window (L2351)`, `src/aibar/aibar/cli.py:_project_cached_window (L2390)` |
| **REQ-011** | `src/aibar/aibar/cli.py:_next_utc_month_boundary (L1734)`, `src/aibar/aibar/cli.py:_fixed_effective_window (L2351)`, `src/aibar/aibar/cli.py:_project_cached_window (L2390)` |
| **REQ-012** | `src/aibar/aibar/cli.py:_fixed_effective_window (L2351)`, `src/aibar/aibar/cli.py:_project_cached_window (L2390)`, `src/aibar/aibar/cli.py:_extract_copilot_extra_premium_cost (L3926)`, `src/aibar/aibar/cli.py:_build_result_panel (L4292)`, `src/aibar/aibar/providers/copilot.py:_parse_response (L309)`, `src/aibar/aibar/providers/copilot.py:_coerce_float (L328)` |
| **REQ-017** | `src/aibar/aibar/cli.py:_serialize_extension_window_labels (L2366)`, `src/aibar/aibar/gnome-extension/aibar@aibar.panel/extension.js:_providerSupportsApiCounters (L358)`, `src/aibar/aibar/gnome-extension/aibar@aibar.panel/extension.js:_buildFallbackFreshnessState (L563)`, `src/aibar/aibar/gnome-extension/aibar@aibar.panel/extension.js:_resolveProviderFreshnessState (L597)`, `src/aibar/aibar/gnome-extension/aibar@aibar.panel/extension.js:_applyBarWidths (L1142)`, `src/aibar/aibar/gnome-extension/aibar@aibar.panel/extension.js:_populateProviderCard (L1559)` |
| **REQ-018** | `src/aibar/aibar/gnome-extension/aibar@aibar.panel/extension.js:statusEntry (L2927)`, `src/aibar/aibar/gnome-extension/aibar@aibar.panel/extension.js:_handleError (L2964)` |
| **REQ-019** | `src/aibar/aibar/gnome-extension/aibar@aibar.panel/extension.js:_orderedEnabledProviderNames (L314)` |
| **REQ-021** | `src/aibar/aibar/gnome-extension/aibar@aibar.panel/extension.js:_updateUI (L2564)` |
| **REQ-024** | `src/aibar/aibar/__main__.py (file)` |
| **REQ-025** | `src/aibar/aibar/cli.py:_resolve_extension_source_dir (L5570)`, `src/aibar/aibar/cli.py:gnome_install (L5662)` |
| **REQ-026** | `src/aibar/aibar/cli.py:_resolve_extension_target_dir (L5507)`, `src/aibar/aibar/cli.py:gnome_install (L5662)` |
| **REQ-027** | `src/aibar/aibar/cli.py:_validate_extension_metadata (L5529)`, `src/aibar/aibar/cli.py:gnome_install (L5662)` |
| **REQ-028** | `src/aibar/aibar/cli.py:gnome_install (L5662)`, `src/aibar/aibar/cli.py:gnome_uninstall (L5820)` |
| **REQ-029** | `src/aibar/aibar/cli.py:gnome_install (L5662)` |
| **REQ-030** | `src/aibar/aibar/cli.py:_validate_extension_metadata (L5529)`, `src/aibar/aibar/cli.py:gnome_install (L5662)` |
| **REQ-032** | `src/aibar/aibar/cli.py:_read_extension_state_token (L5583)`, `src/aibar/aibar/cli.py:_wait_for_extension_state_inactive (L5602)`, `src/aibar/aibar/cli.py:gnome_install (L5662)` |
| **REQ-034** | `src/aibar/aibar/cli.py:_next_utc_month_boundary (L1734)`, `src/aibar/aibar/cli.py:_build_result_panel (L4292)`, `src/aibar/aibar/cli.py:_print_result (L4755)` |
| **REQ-035** | `src/aibar/aibar/cli.py:_format_bright_white_bold (L3747)`, `src/aibar/aibar/cli.py:_build_result_panel (L4292)`, `src/aibar/aibar/cli.py:_build_dual_window_panel (L4645)`, `src/aibar/aibar/cli.py:_print_result (L4755)` |
| **REQ-036** | `src/aibar/aibar/cli.py:_build_cached_dual_window_results (L3100)`, `src/aibar/aibar/cli.py:_provider_supports_api_counters (L3618)`, `src/aibar/aibar/cli.py:_build_fail_panel_lines (L3902)`, `src/aibar/aibar/cli.py:_build_result_panel (L4292)` |
| **REQ-037** | `src/aibar/aibar/cli.py:_coerce_retry_after_seconds (L1794)`, `src/aibar/aibar/cli.py:_format_http_status_retry_line (L3878)`, `src/aibar/aibar/gnome-extension/aibar@aibar.panel/extension.js:_buildHttpStatusRetryLabel (L518)` |
| **REQ-038** | `src/aibar/aibar/cli.py:_update_idle_time_after_refresh (L2494)`, `src/aibar/aibar/cli.py:_refresh_and_persist_cache_payload (L2824)`, `src/aibar/aibar/cli.py:show (L3344)` |
| **REQ-039** | `src/aibar/aibar/cli.py:RetrievalPipelineOutput (L285)`, `src/aibar/aibar/cli.py:retrieve_results_via_cache_pipeline (L2906)`, `src/aibar/aibar/cli.py:show (L3344)`, `src/aibar/aibar/config.py:remove_idle_time_file (L645)` |
| **REQ-040** | `src/aibar/aibar/cli.py:_apply_api_call_delay (L1764)`, `src/aibar/aibar/cli.py:_fetch_result (L2771)`, `src/aibar/aibar/cli.py:show (L3344)` |
| **REQ-041** | `src/aibar/aibar/cli.py:_coerce_retry_after_seconds (L1794)`, `src/aibar/aibar/cli.py:_extract_retry_after_seconds (L1826)`, `src/aibar/aibar/cli.py:_is_http_429_result (L1963)`, `src/aibar/aibar/cli.py:_update_idle_time_after_refresh (L2494)`, `src/aibar/aibar/cli.py:_refresh_and_persist_cache_payload (L2824)`, `src/aibar/aibar/cli.py:show (L3344)`, `src/aibar/aibar/config.py:RuntimeConfig (L50)` |
| **REQ-042** | `src/aibar/aibar/cli.py:RetrievalPipelineOutput (L285)`, `src/aibar/aibar/cli.py:_project_cached_window (L2390)`, `src/aibar/aibar/cli.py:_load_cached_results (L2446)`, `src/aibar/aibar/cli.py:retrieve_results_via_cache_pipeline (L2906)`, `src/aibar/aibar/cli.py:show (L3344)` |
| **REQ-043** | `src/aibar/aibar/cli.py:RetrievalPipelineOutput (L285)`, `src/aibar/aibar/cli.py:_fetch_result (L2771)`, `src/aibar/aibar/cli.py:_refresh_and_persist_cache_payload (L2824)`, `src/aibar/aibar/cli.py:retrieve_results_via_cache_pipeline (L2906)`, `src/aibar/aibar/cli.py:_build_cached_dual_window_results (L3100)`, `src/aibar/aibar/cli.py:show (L3344)` |
| **REQ-044** | `src/aibar/aibar/cli.py:RetrievalPipelineOutput (L285)`, `src/aibar/aibar/cli.py:_serialize_attempt_status (L2057)`, `src/aibar/aibar/cli.py:_record_attempt_status (L2078)`, `src/aibar/aibar/cli.py:_load_cached_results (L2446)`, `src/aibar/aibar/cli.py:_refresh_and_persist_cache_payload (L2824)`, `src/aibar/aibar/cli.py:retrieve_results_via_cache_pipeline (L2906)`, `src/aibar/aibar/config.py:save_cli_cache (L516)` |
| **REQ-045** | `src/aibar/aibar/cli.py:RetrievalPipelineOutput (L285)`, `src/aibar/aibar/cli.py:_refresh_and_persist_cache_payload (L2824)`, `src/aibar/aibar/cli.py:retrieve_results_via_cache_pipeline (L2906)`, `src/aibar/aibar/config.py:save_cli_cache (L516)` |
| **REQ-046** | `src/aibar/aibar/cli.py:RetrievalPipelineOutput (L285)`, `src/aibar/aibar/cli.py:_record_attempt_status (L2078)`, `src/aibar/aibar/cli.py:_load_cached_results (L2446)`, `src/aibar/aibar/cli.py:_refresh_and_persist_cache_payload (L2824)`, `src/aibar/aibar/cli.py:retrieve_results_via_cache_pipeline (L2906)`, `src/aibar/aibar/config.py:save_cli_cache (L516)` |
| **REQ-047** | `src/aibar/aibar/cli.py:RetrievalPipelineOutput (L285)`, `src/aibar/aibar/cli.py:_refresh_and_persist_cache_payload (L2824)`, `src/aibar/aibar/cli.py:retrieve_results_via_cache_pipeline (L2906)`, `src/aibar/aibar/config.py:load_cli_cache (L457)`, `src/aibar/aibar/config.py:save_cli_cache (L516)` |
| **REQ-049** | `src/aibar/aibar/cli.py:setup (L4944)`, `src/aibar/aibar/config.py:RuntimeConfig (L50)` |
| **REQ-050** | `src/aibar/aibar/config.py:resolve_currency_symbol (L484)`, `src/aibar/aibar/providers/base.py:UsageMetrics (L42)`, `src/aibar/aibar/providers/codex.py:_resolve_provider_currency (L26)`, `src/aibar/aibar/providers/copilot.py:_resolve_provider_currency (L28)`, `src/aibar/aibar/providers/openai_usage.py:_build_result (L193)` |
| **REQ-051** | `src/aibar/aibar/cli.py:_format_bright_white_bold (L3747)`, `src/aibar/aibar/cli.py:_build_result_panel (L4292)`, `src/aibar/aibar/cli.py:_print_result (L4755)`, `src/aibar/aibar/providers/base.py:UsageMetrics (L42)` |
| **REQ-052** | `src/aibar/aibar/providers/base.py:UsageMetrics (L42)` |
| **REQ-053** | `src/aibar/aibar/gnome-extension/aibar@aibar.panel/extension.js:_updateUI (L2564)`, `src/aibar/aibar/providers/base.py:UsageMetrics (L42)` |
| **REQ-055** | `src/aibar/aibar/cli.py:setup (L4944)` |
| **REQ-056** | `src/aibar/aibar/cli.py:setup (L4944)` |
| **REQ-059** | `src/aibar/aibar/cli.py:setup (L4944)` |
| **REQ-060** | `src/aibar/aibar/cli.py:_overlay_cached_failure_status (L2123)`, `src/aibar/aibar/cli.py:_load_cached_results (L2446)`, `src/aibar/aibar/cli.py:_build_result_panel (L4292)` |
| **REQ-061** | `src/aibar/aibar/cli.py:_overlay_cached_failure_status (L2123)` |
| **REQ-062** | `src/aibar/aibar/cli.py:_provider_display_name (L3558)` |
| **REQ-066** | `src/aibar/aibar/cli.py:_refresh_and_persist_cache_payload (L2824)`, `src/aibar/aibar/cli.py:retrieve_results_via_cache_pipeline (L2906)`, `src/aibar/aibar/config.py:LockAcquisitionTimeoutError (L129)`, `src/aibar/aibar/config.py:_ensure_app_config_dir (L139)`, `src/aibar/aibar/config.py:_lock_file_path (L232)`, `src/aibar/aibar/config.py:_blocking_file_lock (L245)`, `src/aibar/aibar/config.py:load_cli_cache (L457)`, `src/aibar/aibar/config.py:save_cli_cache (L516)`, `src/aibar/aibar/config.py:load_idle_time (L578)`, `src/aibar/aibar/config.py:save_idle_time (L609)`, `src/aibar/aibar/config.py:remove_idle_time_file (L645)` |
| **REQ-067** | `src/aibar/aibar/cli.py:show (L3344)`, `src/aibar/aibar/cli.py:_provider_panel_sort_key (L3575)`, `src/aibar/aibar/cli.py:_ordered_rendered_panels (L3591)`, `src/aibar/aibar/cli.py:_provider_panel_color_code (L3608)`, `src/aibar/aibar/cli.py:_strip_ansi_sequences (L3684)`, `src/aibar/aibar/cli.py:_visible_text_length (L3696)`, `src/aibar/aibar/cli.py:_ansi_ljust (L3708)`, `src/aibar/aibar/cli.py:_ansi_rjust (L3721)`, `src/aibar/aibar/cli.py:_is_right_aligned_panel_line (L3734)`, `src/aibar/aibar/cli.py:_wrap_panel_lines (L3760)`, `src/aibar/aibar/cli.py:_panel_content_width (L3785)`, `src/aibar/aibar/cli.py:_resolve_shared_panel_content_width (L3805)`, `src/aibar/aibar/cli.py:_emit_provider_panel (L3824)`, `src/aibar/aibar/cli.py:_build_result_panel (L4292)`, `src/aibar/aibar/cli.py:_build_dual_window_panel (L4645)`, `src/aibar/aibar/cli.py:_print_result (L4755)` |
| **REQ-068** | `src/aibar/aibar/cli.py:StartupPreflightGroup (L1576)`, `src/aibar/aibar/cli.py:format_epilog (L1586)`, `src/aibar/aibar/cli.py:main (L3301)` |
| **REQ-069** | `src/aibar/aibar/gnome-extension/aibar@aibar.panel/extension.js:_updateIconColor (L2509)`, `src/aibar/aibar/gnome-extension/aibar@aibar.panel/extension.js:_updateUI (L2564)`, `src/aibar/aibar/gnome-extension/aibar@aibar.panel/extension.js:getPanelUsageValues (L2608)` |
| **REQ-070** | `src/aibar/aibar/cli.py:StartupReleaseCheckResponse (L316)`, `src/aibar/aibar/cli.py:_run_startup_update_preflight (L737)`, `src/aibar/aibar/cli.py:StartupPreflightGroup (L1576)`, `src/aibar/aibar/cli.py:format_epilog (L1586)`, `src/aibar/aibar/cli.py:main (L1606)` |
| **REQ-071** | `src/aibar/aibar/cli.py:_run_startup_update_preflight (L737)`, `src/aibar/aibar/cli.py:_startup_force_ignore_idle_from_args (L824)` |
| **REQ-072** | `src/aibar/aibar/cli.py:_save_startup_idle_state (L432)`, `src/aibar/aibar/cli.py:_run_startup_update_preflight (L737)` |
| **REQ-073** | `src/aibar/aibar/cli.py:StartupReleaseCheckResponse (L316)`, `src/aibar/aibar/cli.py:_emit_startup_preflight_message (L489)`, `src/aibar/aibar/cli.py:_normalize_release_version (L531)`, `src/aibar/aibar/cli.py:_fetch_startup_latest_release (L566)`, `src/aibar/aibar/cli.py:_parse_version_triplet (L701)`, `src/aibar/aibar/cli.py:_is_newer_release (L720)`, `src/aibar/aibar/cli.py:_run_startup_update_preflight (L737)` |
| **REQ-074** | `src/aibar/aibar/cli.py:StartupReleaseCheckResponse (L316)`, `src/aibar/aibar/cli.py:_emit_startup_preflight_message (L489)`, `src/aibar/aibar/cli.py:_fetch_startup_latest_release (L566)`, `src/aibar/aibar/cli.py:_run_startup_update_preflight (L737)` |
| **REQ-075** | `src/aibar/aibar/cli.py:StartupReleaseCheckResponse (L316)`, `src/aibar/aibar/cli.py:_parse_retry_after_header (L506)`, `src/aibar/aibar/cli.py:_fetch_startup_latest_release (L566)`, `src/aibar/aibar/cli.py:_run_startup_update_preflight (L737)` |
| **REQ-076** | `src/aibar/aibar/cli.py:_resolve_upgrade_lifecycle_command (L945)`, `src/aibar/aibar/cli.py:_resolve_lifecycle_subprocess_env (L981)`, `src/aibar/aibar/cli.py:_execute_lifecycle_subprocess (L1010)`, `src/aibar/aibar/cli.py:_is_linux_runtime (L1094)`, `src/aibar/aibar/cli.py:_handle_upgrade_option (L1134)` |
| **REQ-077** | `src/aibar/aibar/cli.py:_cleanup_startup_idle_state_artifacts (L463)`, `src/aibar/aibar/cli.py:_resolve_lifecycle_subprocess_env (L981)`, `src/aibar/aibar/cli.py:_execute_lifecycle_subprocess (L1010)`, `src/aibar/aibar/cli.py:_is_linux_runtime (L1094)`, `src/aibar/aibar/cli.py:_handle_uninstall_option (L1185)` |
| **REQ-078** | `src/aibar/aibar/cli.py:_startup_idle_state_path (L349)`, `src/aibar/aibar/cli.py:_fetch_github_latest_release (L630)`, `src/aibar/aibar/cli.py:_run_startup_update_preflight (L737)`, `src/aibar/aibar/cli.py:_startup_force_ignore_idle_from_args (L824)`, `src/aibar/aibar/cli.py:_format_release_report_value (L1219)`, `src/aibar/aibar/cli.py:_emit_version_option_release_report (L1267)`, `src/aibar/aibar/cli.py:_handle_version_option (L1316)` |
| **REQ-080** | `src/aibar/aibar/cli.py:gnome_uninstall (L5820)` |
| **REQ-081** | `src/aibar/aibar/cli.py:_resolve_extension_target_dir (L5507)`, `src/aibar/aibar/cli.py:gnome_uninstall (L5820)` |
| **REQ-082** | `src/aibar/aibar/cli.py:gnome_uninstall (L5820)` |
| **REQ-083** | `src/aibar/aibar/cli.py:_resolve_extension_source_dir (L5570)` |
| **REQ-084** | `src/aibar/aibar/cli.py:_format_local_datetime (L1685)`, `src/aibar/aibar/cli.py:_build_freshness_line (L1707)`, `src/aibar/aibar/cli.py:_filter_idle_time_by_provider (L2237)`, `src/aibar/aibar/cli.py:_serialize_freshness_state (L2326)`, `src/aibar/aibar/cli.py:show (L3344)`, `src/aibar/aibar/cli.py:_is_right_aligned_panel_line (L3734)`, `src/aibar/aibar/cli.py:_build_fail_panel_lines (L3902)`, `src/aibar/aibar/cli.py:_build_result_panel (L4292)`, `src/aibar/aibar/cli.py:_build_dual_window_panel (L4645)` |
| **REQ-085** | `src/aibar/aibar/cli.py:_overlay_cached_failure_status (L2123)`, `src/aibar/aibar/cli.py:show (L3344)` |
| **REQ-088** | `src/aibar/aibar/cli.py:_is_linux_runtime (L1094)`, `src/aibar/aibar/cli.py:_emit_non_linux_lifecycle_guidance (L1107)`, `src/aibar/aibar/cli.py:_handle_upgrade_option (L1134)`, `src/aibar/aibar/cli.py:_handle_uninstall_option (L1185)` |
| **REQ-089** | `src/aibar/aibar/cli.py:_emit_non_linux_lifecycle_guidance (L1107)`, `src/aibar/aibar/cli.py:_handle_upgrade_option (L1134)`, `src/aibar/aibar/cli.py:_handle_uninstall_option (L1185)` |
| **REQ-091** | `src/aibar/aibar/cli.py:_refresh_and_persist_cache_payload (L2824)`, `src/aibar/aibar/cli.py:retrieve_results_via_cache_pipeline (L2906)` |
| **REQ-092** | `src/aibar/aibar/cli.py:_refresh_and_persist_cache_payload (L2824)`, `src/aibar/aibar/cli.py:retrieve_results_via_cache_pipeline (L2906)` |
| **REQ-093** | `src/aibar/aibar/cli.py:retrieve_results_via_cache_pipeline (L2906)` |
| **REQ-094** | `src/aibar/aibar/cli.py:_refresh_and_persist_cache_payload (L2824)`, `src/aibar/aibar/cli.py:retrieve_results_via_cache_pipeline (L2906)` |
| **REQ-095** | `src/aibar/aibar/config.py:RuntimeConfig (L50)`, `src/aibar/aibar/config.py:get_api_call_timeout_seconds (L661)` |
| **REQ-096** | `src/aibar/aibar/config.py:RuntimeConfig (L50)` |
| **REQ-097** | `src/aibar/aibar/cli.py:_fixed_effective_window (L2351)`, `src/aibar/aibar/cli.py:_project_cached_window (L2390)`, `src/aibar/aibar/cli.py:show (L3344)` |
| **REQ-099** | `src/aibar/aibar/cli.py:_wait_for_extension_state_inactive (L5602)`, `src/aibar/aibar/cli.py:gnome_install (L5662)` |
| **REQ-106** | `src/aibar/aibar/cli.py:_format_billing_service_descriptions (L4599)` |
| **REQ-107** | `src/aibar/aibar/cli.py:_update_runtime_logging_flags (L1338)`, `src/aibar/aibar/cli.py:_handle_enable_log_option (L1371)`, `src/aibar/aibar/cli.py:_handle_disable_log_option (L1392)`, `src/aibar/aibar/cli.py:_handle_enable_debug_option (L1413)`, `src/aibar/aibar/cli.py:_handle_disable_debug_option (L1434)`, `src/aibar/aibar/config.py:RuntimeConfig (L50)`, `src/aibar/aibar/config.py:_runtime_log_flags (L170)` |
| **REQ-108** | `src/aibar/aibar/cli.py:setup (L4944)` |
| **REQ-109** | `src/aibar/aibar/cli.py:_update_runtime_logging_flags (L1338)`, `src/aibar/aibar/cli.py:_handle_enable_log_option (L1371)`, `src/aibar/aibar/cli.py:_handle_disable_log_option (L1392)`, `src/aibar/aibar/config.py:RuntimeConfig (L50)`, `src/aibar/aibar/config.py:_runtime_log_flags (L170)` |
| **REQ-110** | `src/aibar/aibar/cli.py:_update_runtime_logging_flags (L1338)`, `src/aibar/aibar/cli.py:_handle_enable_debug_option (L1413)`, `src/aibar/aibar/cli.py:_handle_disable_debug_option (L1434)`, `src/aibar/aibar/config.py:RuntimeConfig (L50)`, `src/aibar/aibar/config.py:_runtime_log_flags (L170)` |
| **REQ-111** | `src/aibar/aibar/cli.py:main (L1606)`, `src/aibar/aibar/config.py:_runtime_log_path (L159)`, `src/aibar/aibar/config.py:append_runtime_log_line (L187)` |
| **REQ-112** | `src/aibar/aibar/cli.py:_run_startup_update_preflight (L737)`, `src/aibar/aibar/cli.py:_fetch_result (L2771)`, `src/aibar/aibar/config.py:_blocking_file_lock (L245)`, `src/aibar/aibar/config.py:load_cli_cache (L457)`, `src/aibar/aibar/config.py:save_cli_cache (L516)` |
| **REQ-113** | `src/aibar/aibar/cli.py:main (L1606)`, `src/aibar/aibar/config.py:append_runtime_log_separator (L213)` |
| **REQ-114** | `src/aibar/aibar/cli.py:_provider_result_debug_summary (L2697)`, `src/aibar/aibar/cli.py:_extract_error_json_payload_for_debug_log (L2723)`, `src/aibar/aibar/cli.py:_append_provider_debug_runtime_log (L2745)`, `src/aibar/aibar/cli.py:_fetch_result (L2771)`, `src/aibar/aibar/config.py:append_runtime_log_line (L187)` |
| **REQ-115** | `src/aibar/aibar/cli.py:_classify_provider_failure_log_category (L1847)`, `src/aibar/aibar/cli.py:_append_provider_failure_runtime_log (L1869)`, `src/aibar/aibar/cli.py:_extract_retry_after_for_failure_log (L1907)`, `src/aibar/aibar/cli.py:_retry_after_probe_payload (L1939)`, `src/aibar/aibar/cli.py:_fetch_result (L2771)` |
| **REQ-116** | `src/aibar/aibar/cli.py:setup (L4944)`, `src/aibar/aibar/config.py:RuntimeConfig (L50)`, `src/aibar/aibar/providers/copilot.py:_parse_response (L309)`, `src/aibar/aibar/providers/copilot.py:_coerce_float (L328)` |
| **REQ-117** | `src/aibar/aibar/gnome-extension/aibar@aibar.panel/extension.js:_resolveCopilotExtraPremiumCost (L375)`, `src/aibar/aibar/gnome-extension/aibar@aibar.panel/extension.js:_populateProviderCard (L1559)`, `src/aibar/aibar/providers/copilot.py:_parse_response (L309)`, `src/aibar/aibar/providers/copilot.py:_coerce_float (L328)` |
| **REQ-118** | `src/aibar/aibar/gnome-extension/aibar@aibar.panel/extension.js:_resolveCopilotExtraPremiumCost (L375)`, `src/aibar/aibar/gnome-extension/aibar@aibar.panel/extension.js:_parseOutput (L2318)`, `src/aibar/aibar/gnome-extension/aibar@aibar.panel/extension.js:_panelCopilotExtraCostText (L2485)`, `src/aibar/aibar/gnome-extension/aibar@aibar.panel/extension.js:_updateUI (L2564)`, `src/aibar/aibar/providers/copilot.py:_parse_response (L309)`, `src/aibar/aibar/providers/copilot.py:_coerce_float (L328)` |
| **REQ-119** | `src/aibar/aibar/gnome-extension/aibar@aibar.panel/extension.js:_applyProgressFillGeometry (L823)`, `src/aibar/aibar/gnome-extension/aibar@aibar.panel/extension.js:_buildPopupMenu (L1059)`, `src/aibar/aibar/gnome-extension/aibar@aibar.panel/extension.js:_syncProviderViewportHeight (L1185)` |
| **REQ-120** | `src/aibar/aibar/gnome-extension/aibar@aibar.panel/extension.js:PROVIDER_VIEWPORT_MAX_HEIGHT_PX (L107)`, `src/aibar/aibar/gnome-extension/aibar@aibar.panel/extension.js:_buildPopupMenu (L1059)`, `src/aibar/aibar/gnome-extension/aibar@aibar.panel/extension.js:_syncProviderViewportHeight (L1185)`, `src/aibar/aibar/gnome-extension/aibar@aibar.panel/extension.js:_switchToProvider (L1237)`, `src/aibar/aibar/gnome-extension/aibar@aibar.panel/extension.js:_updateUI (L2564)` |
| **REQ-121** | `src/aibar/aibar/gnome-extension/aibar@aibar.panel/extension.js:PROGRESS_ROUNDED_END_MIN_WIDTH_PX (L123)`, `src/aibar/aibar/gnome-extension/aibar@aibar.panel/extension.js:_attachOverLimitActors (L741)`, `src/aibar/aibar/gnome-extension/aibar@aibar.panel/extension.js:_applyProgressSegmentRadii (L773)`, `src/aibar/aibar/gnome-extension/aibar@aibar.panel/extension.js:_applyProgressFillGeometry (L823)` |
| **REQ-122** | `src/aibar/aibar/cli.py:_should_render_cli_progress_bar (L3634)`, `src/aibar/aibar/cli.py:_progress_bar_layout (L4796)`, `src/aibar/aibar/cli.py:_progress_bar (L4829)` |
| **REQ-123** | `src/aibar/aibar/cli.py:_enabled_provider_keys (L2273)`, `src/aibar/aibar/cli.py:show (L3344)`, `src/aibar/aibar/cli.py:setup (L4944)`, `src/aibar/aibar/config.py:RuntimeConfig (L50)`, `src/aibar/aibar/config.py:resolve_enabled_providers (L433)` |
| **REQ-124** | `src/aibar/aibar/cli.py:_filter_idle_time_by_provider (L2237)`, `src/aibar/aibar/cli.py:_enabled_provider_keys (L2273)`, `src/aibar/aibar/cli.py:retrieve_results_via_cache_pipeline (L2906)`, `src/aibar/aibar/cli.py:show (L3344)`, `src/aibar/aibar/config.py:RuntimeConfig (L50)`, `src/aibar/aibar/config.py:resolve_enabled_providers (L433)` |
| **REQ-125** | `src/aibar/aibar/cli.py:show (L3344)` |
| **REQ-126** | `src/aibar/aibar/cli.py:_filter_cached_payload (L2178)`, `src/aibar/aibar/cli.py:_filter_idle_time_by_provider (L2237)`, `src/aibar/aibar/cli.py:_enabled_provider_keys (L2273)`, `src/aibar/aibar/cli.py:_serialize_enabled_providers (L2293)`, `src/aibar/aibar/cli.py:_serialize_extension_window_labels (L2366)`, `src/aibar/aibar/cli.py:retrieve_results_via_cache_pipeline (L2906)`, `src/aibar/aibar/cli.py:show (L3344)`, `src/aibar/aibar/config.py:RuntimeConfig (L50)`, `src/aibar/aibar/config.py:resolve_enabled_providers (L433)` |
| **REQ-127** | `src/aibar/aibar/cli.py:_serialize_enabled_providers (L2293)`, `src/aibar/aibar/gnome-extension/aibar@aibar.panel/extension.js:_normalizeEnabledProvidersSection (L268)`, `src/aibar/aibar/gnome-extension/aibar@aibar.panel/extension.js:_filterProviderObjectByEnabledProviders (L289)`, `src/aibar/aibar/gnome-extension/aibar@aibar.panel/extension.js:_switchToProvider (L1237)`, `src/aibar/aibar/gnome-extension/aibar@aibar.panel/extension.js:_parseOutput (L2318)`, `src/aibar/aibar/gnome-extension/aibar@aibar.panel/extension.js:_updateUI (L2564)` |
| **REQ-128** | `src/aibar/aibar/cli.py:_should_render_cli_progress_bar (L3634)`, `src/aibar/aibar/cli.py:_build_cli_usage_line (L3659)`, `src/aibar/aibar/cli.py:_build_result_panel (L4292)`, `src/aibar/aibar/cli.py:_build_dual_window_panel (L4645)`, `src/aibar/aibar/cli.py:_print_result (L4755)`, `src/aibar/aibar/cli.py:_progress_bar (L4829)` |
| **REQ-129** | `src/aibar/aibar/cli.py:_extract_copilot_extra_premium_cost (L3926)`, `src/aibar/aibar/cli.py:_build_copilot_extra_premium_cost_line (L3987)`, `src/aibar/aibar/cli.py:_build_result_panel (L4292)`, `src/aibar/aibar/cli.py:_build_dual_window_panel (L4645)`, `src/aibar/aibar/cli.py:_print_result (L4755)` |
| **REQ-130** | `src/aibar/aibar/gnome-extension/aibar@aibar.panel/extension.js:_populateProviderCard (L1559)` |
| **REQ-131** | `src/aibar/aibar/cli.py:_should_render_cli_progress_bar (L3634)`, `src/aibar/aibar/cli.py:_build_cli_usage_line (L3659)`, `src/aibar/aibar/cli.py:_build_result_panel (L4292)`, `src/aibar/aibar/cli.py:_print_result (L4755)` |
| **REQ-132** | `src/aibar/aibar/cli.py:_should_render_cli_progress_bar (L3634)`, `src/aibar/aibar/cli.py:_build_cli_usage_line (L3659)`, `src/aibar/aibar/cli.py:_build_result_panel (L4292)`, `src/aibar/aibar/cli.py:_print_result (L4755)` |
| **REQ-133** | `src/aibar/aibar/cli.py:_ordered_rendered_panels (L3591)`, `src/aibar/aibar/gnome-extension/aibar@aibar.panel/extension.js:_orderedEnabledProviderNames (L314)` |
| **REQ-134** | `src/aibar/aibar/providers/zai.py:ZaiProvider (L27)`, `src/aibar/aibar/providers/zai.py:QUOTA_URL (L41)` |
| **REQ-135** | `src/aibar/aibar/providers/zai.py:__init__ (L47)`, `src/aibar/aibar/providers/zai.py:is_configured (L64)` |
| **REQ-136** | `src/aibar/aibar/providers/zai.py:ZaiProvider (L27)`, `src/aibar/aibar/providers/zai.py:QUOTA_URL (L41)` |
| **REQ-137** | `src/aibar/aibar/cli.py:_coerce_zai_quota_reset_at (L4019)`, `src/aibar/aibar/cli.py:_build_zai_quota_lines (L4052)` |
| **REQ-139** | `src/aibar/aibar/gnome-extension/aibar@aibar.panel/extension.js:getPanelUsageValues (L2608)` |
| **REQ-140** | `src/aibar/aibar/cli.py:_should_render_cli_progress_bar (L3634)`, `src/aibar/aibar/cli.py:_build_zai_quota_lines (L4052)` |
| **REQ-141** | `src/aibar/aibar/providers/zai.py:ZaiProvider (L27)`, `src/aibar/aibar/providers/zai.py:QUOTA_URL (L41)` |
| **REQ-145** | `src/aibar/aibar/cli.py:_quota_reset_from_epoch_ms (L4003)`, `src/aibar/aibar/gnome-extension/aibar@aibar.panel/extension.js:_setQuotaResetLabel (L187)` |
| **REQ-148** | `src/aibar/aibar/config.py:RuntimeConfig (L50)` |
| **REQ-149** | `src/aibar/aibar/gnome-extension/aibar@aibar.panel/extension.js:_updateUI (L2564)`, `src/aibar/aibar/gnome-extension/aibar@aibar.panel/extension.js:getPanelUsageValues (L2608)` |
| **REQ-155** | `src/aibar/aibar/cli.py:_provider_supports_api_counters (L3618)`, `src/aibar/aibar/cli.py:_build_result_panel (L4292)`, `src/aibar/aibar/gnome-extension/aibar@aibar.panel/extension.js:_populateProviderCard (L1559)` |
| **REQ-156** | `src/aibar/aibar/providers/base.py:UsageMetrics (L42)` |
| **REQ-157** | `src/aibar/aibar/cli.py:_build_result_panel (L4292)`, `src/aibar/aibar/gnome-extension/aibar@aibar.panel/extension.js:_populateProviderCard (L1559)` |
| **REQ-158** | `src/aibar/aibar/providers/agy.py:AntigravityProvider (L41)` |
| **REQ-159** | `src/aibar/aibar/providers/agy.py:canonicalize_quota_records (L115)` |
| **REQ-160** | `src/aibar/aibar/providers/agy.py:canonicalize_quota_records (L115)` |
| **REQ-165** | `src/aibar/aibar/providers/agy.py:AntigravityProvider (L41)` |
| **REQ-167** | `src/aibar/aibar/providers/agy.py:is_configured (L160)` |
| **REQ-168** | `src/aibar/aibar/cli.py:_should_render_cli_progress_bar (L3634)`, `src/aibar/aibar/cli.py:_quota_reset_from_epoch_ms (L4003)`, `src/aibar/aibar/cli.py:_build_agy_quota_lines (L4100)`, `src/aibar/aibar/gnome-extension/aibar@aibar.panel/extension.js:_setQuotaResetLabel (L187)`, `src/aibar/aibar/gnome-extension/aibar@aibar.panel/extension.js:_isAgyResetMissing (L208)`, `src/aibar/aibar/gnome-extension/aibar@aibar.panel/extension.js:_buildAgyResetFallbacks (L224)`, `src/aibar/aibar/gnome-extension/aibar@aibar.panel/extension.js:_populateProviderCard (L1559)` |
| **REQ-170** | `src/aibar/aibar/gnome-extension/aibar@aibar.panel/extension.js:getPanelUsageValues (L2608)` |
| **REQ-172** | `src/aibar/aibar/cli.py:login (L5343)`, `src/aibar/aibar/cli.py:_select_login_error_providers (L5431)`, `src/aibar/aibar/cli.py:_login_error_state_providers (L5461)` |
| **REQ-173** | `src/aibar/aibar/cli.py:login (L5343)`, `src/aibar/aibar/cli.py:_select_login_error_providers (L5431)` |
| **REQ-174** | `src/aibar/aibar/cli.py:login (L5343)`, `src/aibar/aibar/cli.py:_login_error_state_providers (L5461)` |
| **REQ-175** | `src/aibar/aibar/cli.py:login (L5343)`, `src/aibar/aibar/cli.py:_login_error_state_providers (L5461)` |
| **REQ-176** | `src/aibar/aibar/cli.py:_github_upgrade_requested_from_args (L845)`, `src/aibar/aibar/cli.py:_resolve_upgrade_lifecycle_command (L945)` |
| **REQ-177** | `src/aibar/aibar/cli.py:_resolve_github_upgrade_lifecycle_command (L907)`, `src/aibar/aibar/cli.py:_resolve_upgrade_lifecycle_command (L945)`, `src/aibar/aibar/cli.py:_handle_upgrade_option (L1134)` |
| **REQ-183** | `src/aibar/aibar/gnome-extension/aibar@aibar.panel/extension.js (file)` |
| **REQ-184** | `src/aibar/aibar/gnome-extension/aibar@aibar.panel/extension.js (file)` |
| **REQ-187** | `src/aibar/aibar/gnome-extension/aibar@aibar.panel/extension.js (file)`, `src/aibar/aibar/gnome-extension/aibar@aibar.panel/extension.js:_buildPanelButton (L914)`, `src/aibar/aibar/gnome-extension/aibar@aibar.panel/extension.js:_buildPopupMenu (L1059)`, `src/aibar/aibar/gnome-extension/aibar@aibar.panel/extension.js:_createProviderCard (L1315)`, `src/aibar/aibar/gnome-extension/aibar@aibar.panel/extension.js:createWindowBar (L1362)` |
| **REQ-188** | `src/aibar/aibar/cli.py:_startup_force_ignore_idle_from_args (L824)`, `src/aibar/aibar/cli.py:_handle_version_option (L1316)` |
| **REQ-189** | `src/aibar/aibar/cli.py:StartupReleaseCheckResponse (L316)`, `src/aibar/aibar/cli.py:_fetch_github_latest_release (L630)`, `src/aibar/aibar/cli.py:_resolve_github_upgrade_lifecycle_command (L907)`, `src/aibar/aibar/cli.py:_resolve_upgrade_lifecycle_command (L945)`, `src/aibar/aibar/cli.py:_handle_upgrade_option (L1134)` |
| **REQ-190** | `src/aibar/aibar/cli.py:_resolve_github_upgrade_lifecycle_command (L907)`, `src/aibar/aibar/cli.py:_resolve_upgrade_lifecycle_command (L945)`, `src/aibar/aibar/cli.py:_handle_upgrade_option (L1134)` |
| **REQ-191** | `src/aibar/aibar/__init__.py:PROGRAM_NAME (L16)` |
| **REQ-192** | `src/aibar/aibar/cli.py:_fetch_github_latest_release (L630)`, `src/aibar/aibar/cli.py:_emit_version_option_release_report (L1267)` |
| **REQ-193** | `src/aibar/aibar/cli.py:_format_release_report_value (L1219)`, `src/aibar/aibar/cli.py:_emit_version_option_release_report (L1267)` |
| **REQ-195** | `src/aibar/aibar/cli.py:_format_release_report_value (L1219)`, `src/aibar/aibar/cli.py:_emit_version_option_release_report (L1267)` |
| **REQ-196** | `src/aibar/aibar/cli.py:_upgrade_force_requested_from_args (L864)`, `src/aibar/aibar/cli.py:_insert_upgrade_force_options (L883)`, `src/aibar/aibar/cli.py:_resolve_upgrade_lifecycle_command (L945)` |
| **REQ-197** | `src/aibar/aibar/cli.py:_insert_upgrade_force_options (L883)`, `src/aibar/aibar/cli.py:_resolve_upgrade_lifecycle_command (L945)` |
| **REQ-198** | `src/aibar/aibar/cli.py:_insert_upgrade_force_options (L883)`, `src/aibar/aibar/cli.py:_resolve_upgrade_lifecycle_command (L945)` |
| **REQ-199** | `src/aibar/aibar/cli.py:_format_version_report_line (L1251)`, `src/aibar/aibar/cli.py:_emit_version_option_release_report (L1267)` |
| **REQ-200** | `src/aibar/aibar/cli.py:_handle_configuration_print_option (L1455)`, `src/aibar/aibar/cli.py:_handle_configuration_info_option (L1476)`, `src/aibar/aibar/cli.py:_handle_configuration_print_raw_option (L1497)`, `src/aibar/aibar/cli.py:_handle_configuration_get_option (L1517)`, `src/aibar/aibar/cli.py:_handle_configuration_set_option (L1535)`, `src/aibar/aibar/cli.py:_handle_configuration_unset_option (L1557)`, `src/aibar/aibar/config_cli.py (file)` |
| **REQ-201** | `src/aibar/aibar/config_cli.py:ConfigParamKind (L64)`, `src/aibar/aibar/config_cli.py:INTEGER (L73)`, `src/aibar/aibar/config_cli.py:ResolvedConfigPath (L291)`, `src/aibar/aibar/config_cli.py:canonical_path (L303)`, `src/aibar/aibar/config_cli.py:resolve_config_path (L434)` |
| **REQ-202** | `src/aibar/aibar/config_cli.py:ConfigCliError (L52)`, `src/aibar/aibar/config_cli.py:ConfigParamKind (L64)`, `src/aibar/aibar/config_cli.py:_split_path_tokens (L402)`, `src/aibar/aibar/config_cli.py:resolve_config_path (L434)`, `src/aibar/aibar/config_cli.py:get_config_value (L827)` |
| **REQ-203** | `src/aibar/aibar/config_cli.py:_split_path_tokens (L402)` |
| **REQ-204** | `src/aibar/aibar/config_cli.py:_split_path_tokens (L402)` |
| **REQ-205** | `src/aibar/aibar/config_cli.py:configuration_file_path (L747)` |
| **REQ-206** | `src/aibar/aibar/config_cli.py:schema_default_document (L773)`, `src/aibar/aibar/config_cli.py:load_config_document (L784)` |
| **REQ-207** | `src/aibar/aibar/config_cli.py:load_config_document (L784)` |
| **REQ-208** | `src/aibar/aibar/config_cli.py:validate_schema_value (L590)`, `src/aibar/aibar/config_cli.py:validate_config_document (L713)`, `src/aibar/aibar/config_cli.py:load_config_document (L784)`, `src/aibar/aibar/config_cli.py:set_config_value (L933)` |
| **REQ-209** | `src/aibar/aibar/config_cli.py:field_default (L350)`, `src/aibar/aibar/config_cli.py:validate_config_document (L713)`, `src/aibar/aibar/config_cli.py:get_config_value (L827)` |
| **REQ-210** | `src/aibar/aibar/config_cli.py:_parse_json_text (L852)`, `src/aibar/aibar/config_cli.py:parse_cli_value (L865)` |
| **REQ-211** | `src/aibar/aibar/config_cli.py:parse_cli_value (L865)` |
| **REQ-212** | `src/aibar/aibar/config.py:_fsync_directory (L346)`, `src/aibar/aibar/config.py:write_json_document_atomic (L370)`, `src/aibar/aibar/config.py:save_runtime_config (L415)`, `src/aibar/aibar/config_cli.py:validate_schema_value (L590)`, `src/aibar/aibar/config_cli.py:_validate_scalar_value (L639)`, `src/aibar/aibar/config_cli.py:_persist_config_document (L997)` |
| **REQ-213** | `src/aibar/aibar/config.py:write_json_document_atomic (L370)` |
| **REQ-214** | `src/aibar/aibar/config.py:write_json_document_atomic (L370)`, `src/aibar/aibar/config_cli.py:_persist_config_document (L997)` |
| **REQ-215** | `src/aibar/aibar/cli.py:_handle_configuration_get_option (L1517)`, `src/aibar/aibar/config_cli.py:run_config_get (L1484)` |
| **REQ-216** | `src/aibar/aibar/cli.py:_handle_configuration_print_raw_option (L1497)`, `src/aibar/aibar/config_cli.py:run_config_print_raw (L1442)` |
| **REQ-217** | `src/aibar/aibar/cli.py:_handle_configuration_print_option (L1455)`, `src/aibar/aibar/config_cli.py:ConfigCliError (L52)`, `src/aibar/aibar/config_cli.py:ConfigParamKind (L64)`, `src/aibar/aibar/config_cli.py:_resolve_text_stream (L1350)`, `src/aibar/aibar/config_cli.py:_write_lines (L1363)`, `src/aibar/aibar/config_cli.py:_write_diagnostic (L1375)`, `src/aibar/aibar/config_cli.py:run_config_print (L1387)`, `src/aibar/aibar/config_cli.py:run_config_info (L1415)`, `src/aibar/aibar/config_cli.py:run_config_print_raw (L1442)`, `src/aibar/aibar/config_cli.py:run_config_get (L1484)`, `src/aibar/aibar/config_cli.py:run_config_set (L1514)`, `src/aibar/aibar/config_cli.py:run_config_unset (L1542)` |
| **REQ-218** | `src/aibar/aibar/cli.py:_handle_configuration_set_option (L1535)`, `src/aibar/aibar/config_cli.py:run_config_set (L1514)`, `src/aibar/aibar/config_cli.py:run_config_unset (L1542)` |
| **REQ-219** | `src/aibar/aibar/cli.py:_handle_configuration_unset_option (L1557)`, `src/aibar/aibar/config_cli.py:unset_config_value (L962)`, `src/aibar/aibar/config_cli.py:run_config_unset (L1542)` |
| **REQ-220** | `src/aibar/aibar/cli.py:_handle_configuration_unset_option (L1557)`, `src/aibar/aibar/config_cli.py:unset_config_value (L962)` |
| **REQ-221** | `src/aibar/aibar/cli.py:_handle_configuration_set_option (L1535)`, `src/aibar/aibar/config_cli.py:set_config_value (L933)`, `src/aibar/aibar/config_cli.py:run_config_set (L1514)` |
| **REQ-222** | `src/aibar/aibar/cli.py:_handle_configuration_info_option (L1476)`, `src/aibar/aibar/config_cli.py (file)`, `src/aibar/aibar/config_cli.py:ConfigNodeKind (L82)`, `src/aibar/aibar/config_cli.py:SECTION (L90)`, `src/aibar/aibar/config_cli.py:ConfigTreeNode (L315)`, `src/aibar/aibar/config_cli.py:__post_init__ (L332)`, `src/aibar/aibar/config_cli.py:build_info_tree (L1268)`, `src/aibar/aibar/config_cli.py:render_config_tree (L1294)`, `src/aibar/aibar/config_cli.py:run_config_info (L1415)` |
| **REQ-223** | `src/aibar/aibar/cli.py:_handle_configuration_print_option (L1455)`, `src/aibar/aibar/cli.py:_handle_configuration_info_option (L1476)`, `src/aibar/aibar/config_cli.py:build_print_tree (L1075)`, `src/aibar/aibar/config_cli.py:build_info_map_key (L1220)`, `src/aibar/aibar/config_cli.py:build_info_tree (L1268)`, `src/aibar/aibar/config_cli.py:run_config_print (L1387)` |
| **REQ-224** | `src/aibar/aibar/config_cli.py:render_config_tree (L1294)`, `src/aibar/aibar/config_cli.py:_emit_config_node (L1317)` |
| **REQ-225** | `src/aibar/aibar/config_cli.py:render_config_tree (L1294)`, `src/aibar/aibar/config_cli.py:_emit_config_node (L1317)` |
| **REQ-226** | `src/aibar/aibar/config_cli.py:build_print_tree (L1075)`, `src/aibar/aibar/config_cli.py:render_config_tree (L1294)` |
| **REQ-227** | `src/aibar/aibar/config_cli.py:ConfigTreeNode (L315)`, `src/aibar/aibar/config_cli.py:__post_init__ (L332)`, `src/aibar/aibar/config_cli.py:_verify_single_line (L385)` |
| **REQ-228** | `src/aibar/aibar/config_cli.py:render_json_value (L475)`, `src/aibar/aibar/config_cli.py:format_print_parameter (L1015)` |
| **REQ-229** | `src/aibar/aibar/config_cli.py:format_print_parameter (L1015)` |
| **REQ-230** | `src/aibar/aibar/config_cli.py:format_print_parameter (L1015)` |
| **REQ-231** | `src/aibar/aibar/config_cli.py:type_label (L126)`, `src/aibar/aibar/config_cli.py:build_info_parameter (L1161)`, `src/aibar/aibar/config_cli.py:build_info_map_key (L1220)` |
| **REQ-232** | `src/aibar/aibar/config_cli.py:_selection_rows (L1119)`, `src/aibar/aibar/config_cli.py:format_selection_state_table (L1138)`, `src/aibar/aibar/config_cli.py:build_info_parameter (L1161)` |
| **REQ-233** | `src/aibar/aibar/config_cli.py:format_config_table (L541)`, `src/aibar/aibar/config_cli.py:render_cells (L572)` |
| **REQ-234** | `src/aibar/aibar/config_cli.py:display_width (L521)`, `src/aibar/aibar/config_cli.py:format_config_table (L541)`, `src/aibar/aibar/config_cli.py:render_cells (L572)` |
| **REQ-235** | `src/aibar/aibar/config_cli.py (file)`, `src/aibar/aibar/config_cli.py:ConfigParamSpec (L102)`, `src/aibar/aibar/config_cli.py:type_label (L126)`, `src/aibar/aibar/config_cli.py:field_default (L350)`, `src/aibar/aibar/config_cli.py:format_cli_argument (L488)`, `src/aibar/aibar/config_cli.py:format_set_command (L500)`, `src/aibar/aibar/config_cli.py:format_unset_command (L511)`, `src/aibar/aibar/config_cli.py:build_info_parameter (L1161)` |
| **REQ-236** | `src/aibar/aibar/config_cli.py:_verify_schema_alignment (L364)` |
| **REQ-238** | `src/aibar/aibar/config_cli.py (file)`, `src/aibar/aibar/config_cli.py:display_configuration_path (L759)` |
| **REQ-239** | `src/aibar/aibar/providers/deepseek.py:DeepSeekProvider (L27)`, `src/aibar/aibar/providers/deepseek.py:BALANCE_URL (L42)` |
| **REQ-240** | `src/aibar/aibar/providers/deepseek.py:__init__ (L45)`, `src/aibar/aibar/providers/deepseek.py:is_configured (L63)` |
| **REQ-243** | `src/aibar/aibar/providers/deepseek.py:DeepSeekProvider (L27)`, `src/aibar/aibar/providers/deepseek.py:BALANCE_URL (L42)` |
| **REQ-245** | `src/aibar/aibar/cli.py:_build_deepseek_balance_lines (L4215)`, `src/aibar/aibar/cli.py:_build_result_panel (L4292)` |
| **REQ-246** | `src/aibar/aibar/cli.py:_build_deepseek_balance_lines (L4215)`, `src/aibar/aibar/cli.py:_build_result_panel (L4292)` |
| **REQ-248** | `src/aibar/aibar/gnome-extension/aibar@aibar.panel/extension.js:_panelBalanceText (L2464)` |
| **REQ-249** | `src/aibar/aibar/gnome-extension/aibar@aibar.panel/extension.js:_panelBalanceText (L2464)` |
| **REQ-250** | `src/aibar/aibar/providers/deepseek.py:DeepSeekProvider (L27)`, `src/aibar/aibar/providers/deepseek.py:BALANCE_URL (L42)`, `src/aibar/aibar/providers/deepseek.py:get_config_help (L71)` |
| **REQ-251** | `src/aibar/aibar/cli.py:_build_deepseek_balance_lines (L4215)` |
| **REQ-252** | `src/aibar/aibar/cli.py:_build_deepseek_balance_lines (L4215)`, `src/aibar/aibar/gnome-extension/aibar@aibar.panel/extension.js:_populateProviderCard (L1559)` |
| **REQ-254** | `src/aibar/aibar/cli.py:_run_post_upgrade_gnome_install (L1065)`, `src/aibar/aibar/cli.py:_handle_upgrade_option (L1134)` |
| **REQ-255** | `src/aibar/aibar/cli.py:_resolve_installed_aibar_executable (L1043)`, `src/aibar/aibar/cli.py:_run_post_upgrade_gnome_install (L1065)`, `src/aibar/aibar/cli.py:_handle_upgrade_option (L1134)` |
| **REQ-256** | `src/aibar/aibar/cli.py:_resolve_installed_aibar_executable (L1043)`, `src/aibar/aibar/cli.py:_run_post_upgrade_gnome_install (L1065)`, `src/aibar/aibar/cli.py:_handle_upgrade_option (L1134)` |
| **REQ-257** | `src/aibar/aibar/cli.py:setup (L4944)` |
| **REQ-261** | `src/aibar/aibar/cli.py:_login_geminiai (L5400)` |
| **REQ-265** | `src/aibar/aibar/cli.py:_expand_user_home_path (L4927)` |
| **REQ-267** | `src/aibar/aibar/cli.py:_emit_provider_panel (L3824)`, `src/aibar/aibar/config_cli.py:format_config_table (L541)`, `src/aibar/aibar/config_cli.py:render_cells (L572)` |
| **REQ-268** | `src/aibar/aibar/cli.py:_emit_provider_panel (L3824)`, `src/aibar/aibar/config_cli.py:format_config_table (L541)`, `src/aibar/aibar/config_cli.py:render_cells (L572)` |
| **REQ-269** | `src/aibar/aibar/cli.py:_build_result_panel (L4292)`, `src/aibar/aibar/gnome-extension/aibar@aibar.panel/extension.js:_populateProviderCard (L1559)` |
| **REQ-270** | `src/aibar/aibar/gnome-extension/aibar@aibar.panel/extension.js:_populateProviderCard (L1559)` |
| **REQ-273** | `src/aibar/aibar/cli.py:_build_result_panel (L4292)` |
| **REQ-274** | `src/aibar/aibar/gnome-extension/aibar@aibar.panel/extension.js:_populateProviderCard (L1559)` |
| **REQ-275** | `src/aibar/aibar/cli.py:_build_result_panel (L4292)`, `src/aibar/aibar/gnome-extension/aibar@aibar.panel/extension.js:_populateProviderCard (L1559)` |
| **REQ-276** | `src/aibar/aibar/gnome-extension/aibar@aibar.panel/extension.js:_populateProviderCard (L1559)` |
| **REQ-277** | `src/aibar/aibar/cli.py:_build_result_panel (L4292)`, `src/aibar/aibar/gnome-extension/aibar@aibar.panel/extension.js:_populateProviderCard (L1559)` |
| **REQ-278** | `src/aibar/aibar/cli.py:_build_agy_quota_lines (L4100)`, `src/aibar/aibar/gnome-extension/aibar@aibar.panel/extension.js:canonicalizeAgyQuotas (L150)`, `src/aibar/aibar/gnome-extension/aibar@aibar.panel/extension.js:_populateProviderCard (L1559)`, `src/aibar/aibar/providers/agy.py:canonicalize_quota_records (L115)` |
| **REQ-279** | `src/aibar/aibar/cli.py:_build_agy_quota_lines (L4100)` |
| **TST-030** | `src/aibar/aibar/cli.py:_provider_panel_sort_key (L3575)` |
