# Files Structure
```
.
└── src
    └── aibar
        └── aibar
            ├── __init__.py
            ├── __main__.py
            ├── cli.py
            ├── config_cli.py
            ├── config.py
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

# cli.py | Python | 5813L | 146 symbols | 31 imports | 269 comments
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

### class `class RetrievalPipelineOutput` `@dataclass(frozen=True)` (L285-314)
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

### class `class StartupReleaseCheckResponse` `@dataclass(frozen=True)` (L316-340)
- @brief Represent one startup PyPI release-check execution result.
- @details Encodes normalized response state for startup preflight control-flow. `latest_version` is populated only on successful metadata retrieval. `status_code`, `error_message`, and `retry_after_seconds` carry normalized failure metadata used by 429 idle-time expansion and bright-red diagnostics.
- @note Immutable dataclass to keep preflight decisions deterministic.
- @note `raw_tag` carries the unmodified GitHub `tag_name` (leading `v` preserved) so `--upgrade --develop` can pin the uv install ref to the exact release tag; None for PyPI checks and failed GitHub checks.
- @satisfies REQ-070
- @satisfies REQ-073
- @satisfies REQ-074
- @satisfies REQ-075
- @satisfies REQ-189

### fn `def _startup_idle_state_path() -> Path` `priv` (L349-358)
- @brief Cache of the most recent startup PyPI release-check response.
- @brief Resolve startup update idle-state JSON path.
- @details Module-level mutable state written by `_run_startup_update_preflight`
after each online fetch so `_handle_version_option` reuses the forced
preflight result without issuing a duplicate PyPI HTTP request.
- @details Builds `~/.cache/aibar/check_version_idle-time.json` in user scope.
- @return {Path} Absolute path for startup idle-state persistence.
- @satisfies REQ-078
- @satisfies CTN-013

### fn `def _startup_human_timestamp(epoch_seconds: int) -> str` `priv` (L359-371)
- @brief Convert epoch seconds to UTC ISO-8601 timestamp text.
- @details Normalizes negative input to zero and emits timezone-aware UTC values so startup idle-state JSON remains machine-parseable and stable.
- @param epoch_seconds {int} Epoch timestamp in seconds.
- @return {str} UTC ISO-8601 timestamp string.
- @satisfies CTN-013

### fn `def _startup_parse_int(value: object, default: int = 0) -> int` `priv` (L372-389)
- @brief Parse integer-like values for startup idle-state normalization.
- @details Supports int, float, and numeric strings; invalid values return provided default. Parsed values are clamped to non-negative integers.
- @param value {object} Raw decoded value from JSON or headers.
- @param default {int} Fallback integer when parsing fails.
- @return {int} Non-negative parsed integer or fallback default.

### fn `def _load_startup_idle_state() -> dict[str, object] | None` `priv` (L390-409)
- @brief Load startup update idle-state JSON from disk.
- @details Reads `~/.cache/aibar/check_version_idle-time.json` and returns decoded JSON object when valid. Corrupt, missing, or unreadable files normalize to None.
- @return {dict[str, object] | None} Parsed idle-state mapping or None.
- @satisfies CTN-013

### fn `def _startup_idle_epochs(state: dict[str, object] | None) -> tuple[int, int]` `priv` (L410-431)
- @brief Extract normalized startup idle-state epoch timestamps.
- @details Reads `last_success_at_epoch` and `idle_until_epoch` from decoded state object and normalizes missing/invalid values to zero.
- @param state {dict[str, object] | None} Decoded startup idle-state mapping.
- @return {tuple[int, int]} Tuple `(last_success_epoch, idle_until_epoch)`.
- @satisfies CTN-013

### fn `def _save_startup_idle_state(last_success_epoch: int, idle_until_epoch: int) -> None` `priv` (L432-462)
- @brief Persist startup update idle-state JSON.
- @details Writes epoch and UTC human-readable values for last successful startup release check and idle-disable-until timestamp to `~/.cache/aibar/check_version_idle-time.json`.
- @param last_success_epoch {int} Last successful startup check epoch.
- @param idle_until_epoch {int} Startup idle gate expiry epoch.
- @return {None} Function return value.
- @throws {OSError} Propagates filesystem write failures.
- @satisfies CTN-013
- @satisfies REQ-072

### fn `def _cleanup_startup_idle_state_artifacts() -> int` `priv` (L463-488)
- @brief Remove startup update idle-state artifacts for Linux uninstall.
- @details Deletes `~/.cache/aibar/check_version_idle-time.json` when present, then removes `~/.cache/aibar/` recursively when present. Emits bright-red diagnostics and returns non-zero on filesystem failures.
- @return {int} Zero on success; one when cleanup fails.
- @satisfies REQ-077

### fn `def _emit_startup_preflight_message(` `priv` (L489-490)

### fn `def _parse_retry_after_header(retry_after_raw: str | None) -> int` `priv` (L506-530)
- @brief Emit colorized startup preflight diagnostics.
- @brief Parse HTTP Retry-After header to delay seconds.
- @details Wraps message text with ANSI bright color escape sequences so update
availability notices and failures are visually distinct in terminal output.
- @details Supports integer-second values and HTTP-date formats. Date values are converted to seconds relative to current UTC time and clamped to zero.
- @param message {str} Rendered diagnostic message text.
- @param color_code {str} ANSI SGR color escape prefix.
- @param err {bool} When true, write to stderr stream.
- @param retry_after_raw {str | None} Retry-After header value.
- @return {None} Function return value.
- @return {int} Non-negative delay seconds.
- @satisfies REQ-073
- @satisfies REQ-074
- @satisfies REQ-075

### fn `def _normalize_release_version(raw_version: object) -> str | None` `priv` (L531-547)
- @brief Normalize release version text extracted from PyPI JSON API payload.
- @details Accepts string-like values, trims whitespace, and returns None for empty/invalid payload values.
- @param raw_version {object} Decoded `info.version` value from PyPI project JSON.
- @return {str | None} Normalized release version string.
- @satisfies REQ-073

### fn `def _normalize_github_release_tag(raw_tag: object) -> str | None` `priv` (L548-565)
- @brief Normalize GitHub release tag text for version reporting.
- @details Trims whitespace, strips one optional leading `v` prefix so tags such as `v0.54.0` normalize to `0.54.0`, and returns None for empty or non-string payload values. Complexity O(1); space O(1).
- @param raw_tag {object} Decoded `tag_name` value from GitHub release JSON.
- @return {str | None} Normalized release version string.
- @satisfies CTN-020

### fn `def _fetch_startup_latest_release() -> StartupReleaseCheckResponse` `priv` (L566-629)
- @brief Fetch latest PyPI release metadata for startup preflight.
- @details Executes one HTTP request to the canonical PyPI JSON API endpoint `https://pypi.org/pypi/aibar/json` with hardcoded timeout. Success returns the normalized latest version parsed from the `info.version` field. Failures return status/error metadata and parsed retry-after delay.
- @return {StartupReleaseCheckResponse} Normalized startup release-check result.
- @satisfies CTN-011
- @satisfies CTN-012
- @satisfies REQ-073
- @satisfies REQ-074
- @satisfies REQ-075

### fn `def _fetch_github_latest_release() -> StartupReleaseCheckResponse` `priv` (L630-700)
- @brief Fetch latest GitHub release metadata for version reporting.
- @details Executes one HTTP request to the GitHub releases API endpoint `https://api.github.com/repos/Ogekuri/{PROGRAM_NAME}/releases/latest` (program-name composed, REQ-191) with the hardcoded startup timeout. Success returns the normalized latest release tag parsed from the `tag_name` field plus the unmodified `tag_name` in `raw_tag` so `--upgrade --develop` can pin the uv install ref (REQ-189). Failures return status/error metadata with `raw_tag=None` so callers render an explicit unavailable label and skip tag-pinned upgrades (REQ-190).
- @return {StartupReleaseCheckResponse} Normalized GitHub release-check result.
- @satisfies CTN-020
- @satisfies REQ-078
- @satisfies REQ-189
- @satisfies REQ-192

### fn `def _parse_version_triplet(version_text: str) -> tuple[int, int, int] | None` `priv` (L701-719)
- @brief Parse semantic version tuple from version text.
- @details Accepts optional `v` prefix and optional suffix metadata. Returns first `major.minor.patch` triplet or None when parsing fails.
- @param version_text {str} Raw version string.
- @return {tuple[int, int, int] | None} Parsed semantic version tuple.
- @satisfies REQ-073

### fn `def _is_newer_release(installed_version: str, latest_version: str) -> bool` `priv` (L720-736)
- @brief Compare installed and latest release semantic versions.
- @details Uses normalized `major.minor.patch` tuples. Invalid version formats disable upgrade notice emission to avoid false positives.
- @param installed_version {str} Installed program version text.
- @param latest_version {str} Latest release version text.
- @return {bool} True when latest release is newer than installed version.
- @satisfies REQ-073

### fn `def _run_startup_update_preflight() -> None` `priv` (L737-823)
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

### fn `def _startup_force_ignore_idle_from_args(args: Sequence[str] | None) -> bool` `priv` (L824-844)
- @brief Detect whether startup preflight must bypass idle gating from argv.
- @details Returns true when invocation arguments contain `--version` or `--ver`, forcing one online startup release check regardless of persisted startup idle-time file state.
- @param args {Sequence[str] | None} CLI argv sequence excluding executable name when provided by Click group main.
- @return {bool} True when startup preflight must bypass idle-time gating.
- @satisfies REQ-071
- @satisfies REQ-078
- @satisfies REQ-188

### fn `def _github_upgrade_requested_from_args(args: Sequence[str] | None) -> bool` `priv` (L845-863)
- @brief Detect whether `--upgrade` must use the GitHub package source.
- @details Returns true when invocation arguments contain the literal token `--develop` or its equivalent alias `--dev`, independent of ordering relative to the eager `--upgrade` callback execution. Complexity O(A) over argv tokens A; space O(A).
- @param args {Sequence[str] | None} CLI argv sequence; `None` uses `sys.argv[1:]`.
- @return {bool} True when the GitHub package source is requested.
- @satisfies REQ-176

### fn `def _upgrade_force_requested_from_args(args: Sequence[str] | None) -> bool` `priv` (L864-882)
- @brief Detect whether `--upgrade` must force full download and reinstallation.
- @details Returns true when invocation arguments contain the literal token `--force`, independent of ordering relative to the eager `--upgrade` callback execution. Consumed only by `_resolve_upgrade_lifecycle_command` during `--upgrade` handling, so the token has no effect on invocations without `--upgrade` (REQ-196). Complexity O(A) over argv tokens A; space O(A).
- @param args {Sequence[str] | None} CLI argv sequence; `None` uses `sys.argv[1:]`.
- @return {bool} True when the forced upgrade mode is requested.
- @satisfies REQ-196

### fn `def _insert_upgrade_force_options(command: list[str]) -> list[str]` `priv` (L883-906)
- @brief Insert forcing options into one upgrade lifecycle argv.
- @details Locates the uv `--force` token and inserts `_UPGRADE_FORCE_OPTIONS` (`--reinstall`, `--refresh`) immediately after it, yielding `uv tool install aibar --force --reinstall --refresh` for the PyPI source (REQ-197) and `uv tool install --force --reinstall --refresh git+<repo>@<tag_name>` for the GitHub source (REQ-198). Returns a new list; commands without a `--force` token are copied unchanged. Complexity O(C) over argv tokens C; space O(C).
- @param command {list[str]} Resolved upgrade lifecycle argv.
- @return {list[str]} Forced upgrade argv when the `--force` token exists; otherwise an unchanged copy.
- @satisfies REQ-196
- @satisfies REQ-197
- @satisfies REQ-198

### fn `def _resolve_github_upgrade_lifecycle_command() -> list[str] | None` `priv` (L907-944)
- @brief Build the GitHub upgrade argv pinned to the latest GitHub release tag.
- @details Fetches the latest GitHub release metadata from `https://api.github.com/repos/Ogekuri/{PROGRAM_NAME}/releases/latest` (program-name composed, REQ-191), reads the raw `tag_name`, and returns the base `uv tool install --force` argv completed with `git+https://github.com/Ogekuri/{PROGRAM_NAME}@<tag_name>` so `--upgrade --develop`/`--dev` always installs the most recently tagged release regardless of the branch carrying the tag (REQ-189). When `tag_name` is unavailable or unparsable, emits one bright-red diagnostic on stderr and returns None so the caller exits without executing any install command (REQ-190). Complexity O(1) beyond one HTTP request; space O(1).
- @return {list[str] | None} Tag-pinned GitHub upgrade argv, or None when the latest release tag is unresolved.
- @satisfies CTN-015
- @satisfies REQ-177
- @satisfies REQ-189
- @satisfies REQ-190

### fn `def _resolve_upgrade_lifecycle_command() -> list[str] | None` `priv` (L945-980)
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

### fn `def _resolve_lifecycle_subprocess_env() -> dict[str, str]` `priv` (L981-1009)
- @brief Build the lifecycle subprocess environment with uv cache bypass.
- @details Copies the current process environment and forces `UV_NO_CACHE=1` via `_LIFECYCLE_SUBPROCESS_FRESH_RESOLUTION_ENV` so the spawned uv lifecycle process never reads cached registry metadata or cached resolution data. The CTN-015 lifecycle argv `uv tool install aibar --force` carries only `--force`, which uv documents as "Force installation of the tool" without any cached-data refresh (`--refresh` is the documented refresh directive), so without this override a uv cache-hit built before the latest release publication resolves the stale release and reinstalls it, leaving `--upgrade` to finish with exit status 0 without upgrading. The argv stays unchanged so the standard-process lifecycle command strings of CTN-015 are preserved. Complexity O(E) over environment entries E; space O(E).
- @return {dict[str, str]} Subprocess environment copy carrying the `UV_NO_CACHE=1` override plus every inherited parent-process entry.
- @see _execute_lifecycle_subprocess
- @satisfies CTN-015
- @satisfies REQ-076
- @satisfies REQ-077

### fn `def _execute_lifecycle_subprocess(command: list[str]) -> int` `priv` (L1010-1042)
- @brief Execute lifecycle subprocess command for upgrade/uninstall options.
- @details Runs provided command via `subprocess.run` with the fresh-resolution environment from `_resolve_lifecycle_subprocess_env` (`UV_NO_CACHE=1`) and returns the subprocess exit code, so every lifecycle execution resolves against live registry metadata instead of cached resolution data while keeping the argv byte-identical to the CTN-015 lifecycle command strings. Command execution failures return non-zero status with red error.
- @param command {list[str]} Lifecycle command argv.
- @return {int} Subprocess exit code.
- @see _resolve_lifecycle_subprocess_env
- @satisfies CTN-015
- @satisfies REQ-076
- @satisfies REQ-077

### fn `def _resolve_installed_aibar_executable() -> str | None` `priv` (L1043-1064)
- @brief Resolve the freshly installed `aibar` console script from `PATH`.
- @details Executes `shutil.which(PROGRAM_NAME)` after the upgrade subprocess completes so the lookup observes the console script written by `uv tool install` (the same `PATH` entry that started the current process). An absent or blank resolution yields None so the caller can abort with a deterministic diagnostic instead of spawning an unknown executable.
- @return {str | None} Absolute console-script path, or None when unresolved.
- @note Complexity O(P) over `PATH` entries P; space O(1).
- @satisfies REQ-255
- @satisfies REQ-256

### fn `def _run_post_upgrade_gnome_install() -> int` `priv` (L1065-1093)
- @brief Execute `gnome-install` of the newly installed version.
- @details Resolves the freshly installed `aibar` console script through `_resolve_installed_aibar_executable` and spawns `[<aibar>, gnome-install]` through `_execute_lifecycle_subprocess` so the extension synchronize step runs the upgraded package. When the console script cannot be resolved, emits one bright-red stderr diagnostic and returns a non-zero status without spawning any subprocess.
- @return {int} Post-upgrade subprocess exit status, or `1` when the console script is unresolved.
- @satisfies REQ-254
- @satisfies REQ-255
- @satisfies REQ-256

### fn `def _is_linux_runtime() -> bool` `priv` (L1094-1106)
- @brief Determine whether lifecycle subprocess execution is allowed.
- @details Returns true only for Linux runtimes. Lifecycle subprocesses for `--upgrade` and `--uninstall` are Linux-only and must be skipped elsewhere.
- @return {bool} True when current runtime platform is Linux.
- @satisfies REQ-076
- @satisfies REQ-077
- @satisfies REQ-088

### fn `def _emit_non_linux_lifecycle_guidance(option_name: str, command: Sequence[str]) -> int` `priv` (L1107-1133)
- @brief Emit manual lifecycle command guidance for non-Linux platforms.
- @details Builds one deterministic warning message containing detected operating-system label and exact manual command text, then emits it through startup preflight styled diagnostics with stderr routing.
- @param option_name {str} Lifecycle option token (`--upgrade` or `--uninstall`).
- @param command {Sequence[str]} Lifecycle command argv to present as manual guidance.
- @return {int} Deterministic non-zero exit code indicating command was not executed.
- @satisfies CTN-015
- @satisfies REQ-088
- @satisfies REQ-089

### fn `def _handle_upgrade_option(` `priv` (L1134-1135)

### fn `def _handle_uninstall_option(` `priv` (L1185-1186)
- @brief Handle eager `--upgrade` lifecycle option callback.
- @details Resolves the upgrade command source (PyPI by default; tag-pinned
GitHub when argv contains `--develop`/`--dev`; the resolved argv carries
the `--reinstall --refresh` forcing options when argv also contains
`--force`, REQ-197/REQ-198), executes the lifecycle
subprocess on Linux, and exits with propagated subprocess code; on
non-Linux emits manual command guidance for the resolved command and
exits without subprocess execution. When the latest GitHub release tag
cannot be resolved, exits non-zero with the bright-red diagnostic emitted
by the resolver and without executing any install command (REQ-190).
On Linux, a zero install exit status is followed by `gnome-install` of the
newly installed version through `_run_post_upgrade_gnome_install`, whose
exit status becomes the command exit status; a non-zero install status
skips that step (REQ-254, REQ-255, REQ-256).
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

### fn `def _format_release_report_value(` `priv` (L1219-1221)
- @brief Handle eager `--uninstall` lifecycle option callback.
- @details Executes required lifecycle subprocess on Linux, cleans startup
idle-state artifacts under `~/.cache/aibar/`, and exits with propagated
subprocess code unless cleanup fails after successful subprocess execution.
On non-Linux emits manual command guidance and exits without subprocess execution.
- @param ctx {click.Context} Active Click context.
- @param param {click.Parameter} Option metadata (unused).
- @param value {bool} Parsed `--uninstall` flag value.
- @return {None} Function return value.
- @satisfies CTN-015
- @satisfies REQ-077
- @satisfies REQ-088
- @satisfies REQ-089

### fn `def _format_version_report_line(label: str, value: str) -> str` `priv` (L1251-1266)
- @brief Render one release-check response as version-report value text.
- @brief Render one aligned label line of the `--version`/`--ver` report.
- @details Returns the normalized latest version on success; returns
`<failure_prefix> (<reason>)` text when the check failed or metadata was
absent, where `<reason>` is the fetch error message or the
`release metadata unavailable` fallback. The default prefix preserves the
PyPI report wording; the GitHub call site passes the
`_GITHUB_REPORT_UNKNOWN_PREFIX` prefix so a failed releases/latest check
(any HTTP error, including 404) renders the failure value
`unknown (<reason>)` inside the aligned `Latest @ GitHub` report line
(REQ-195). For GitHub
responses the success value equals the raw tag minus its leading `v`
prefix (`_normalize_github_release_tag`), so the reported version is
exactly the release pinned by `--upgrade --develop`/`--dev` (REQ-193).
Complexity O(1); space O(1).
- @details Left-justifies the label inside the shared `_VERSION_REPORT_LABEL_WIDTH` field and appends `: <value>` so the three report lines (`Current Installed`, `Latest @ PyPI`, `Latest @ GitHub`) align their colon separator vertically. Complexity O(W) over rendered width W; space O(W).
- @param response {StartupReleaseCheckResponse} Release-check result to render.
- @param failure_prefix {str} Text prepended to the parenthesized failure reason.
- @param label {str} Report label text (`Current Installed`, `Latest @ PyPI`, or `Latest @ GitHub`).
- @param value {str} Version value rendered after the aligned colon separator.
- @return {str} Human-readable version-report value.
- @return {str} One aligned report line `<label padded to 18> : <value>`.
- @satisfies REQ-078
- @satisfies REQ-193
- @satisfies REQ-195
- @satisfies REQ-199

### fn `def _emit_version_option_release_report() -> None` `priv` (L1267-1315)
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

### fn `def _handle_version_option(` `priv` (L1316-1317)

### fn `def _update_runtime_logging_flags(` `priv` (L1338-1341)
- @brief Handle eager `--version` and `--ver` option callback.
- @details Prints the aligned three-line release report (installed version,
latest PyPI release, latest GitHub release) to stdout and exits before
command dispatch when either version flag is present.
- @param ctx {click.Context} Active Click context.
- @param param {click.Parameter} Option metadata (unused).
- @param value {bool} Parsed version-option flag value.
- @return {None} Function return value.
- @satisfies REQ-078
- @satisfies REQ-188

### fn `def _handle_enable_log_option(` `priv` (L1371-1372)
- @brief Persist runtime logging-flag updates into runtime config.
- @details Loads current `RuntimeConfig`, applies provided logging-flag
overrides, writes updated config to disk, and emits one configuration log
entry when execution logging is enabled after update.
- @param log_enabled {bool | None} Optional replacement for `log_enabled`.
- @param debug_enabled {bool | None} Optional replacement for `debug_enabled`.
- @return {None} Function return value.
- @satisfies REQ-107
- @satisfies REQ-109
- @satisfies REQ-110

### fn `def _handle_disable_log_option(` `priv` (L1392-1393)
- @brief Enable runtime execution logging via eager CLI option.
- @details Sets `RuntimeConfig.log_enabled` to true without mutating
`RuntimeConfig.debug_enabled`, then exits before command dispatch.
- @param ctx {click.Context} Active Click context.
- @param param {click.Parameter} Option metadata (unused).
- @param value {bool} Parsed `--enable-log` flag value.
- @return {None} Function return value.
- @satisfies REQ-107
- @satisfies REQ-109

### fn `def _handle_enable_debug_option(` `priv` (L1413-1414)
- @brief Disable runtime execution logging via eager CLI option.
- @details Sets `RuntimeConfig.log_enabled` to false without mutating
`RuntimeConfig.debug_enabled`, then exits before command dispatch.
- @param ctx {click.Context} Active Click context.
- @param param {click.Parameter} Option metadata (unused).
- @param value {bool} Parsed `--disable-log` flag value.
- @return {None} Function return value.
- @satisfies REQ-107
- @satisfies REQ-109

### fn `def _handle_disable_debug_option(` `priv` (L1434-1435)
- @brief Enable runtime API debug logging via eager CLI option.
- @details Sets `RuntimeConfig.debug_enabled` to true without mutating
`RuntimeConfig.log_enabled`, then exits before command dispatch.
- @param ctx {click.Context} Active Click context.
- @param param {click.Parameter} Option metadata (unused).
- @param value {bool} Parsed `--enable-debug` flag value.
- @return {None} Function return value.
- @satisfies REQ-107
- @satisfies REQ-110

### fn `def _handle_configuration_print_option(` `priv` (L1455-1456)
- @brief Disable runtime API debug logging via eager CLI option.
- @details Sets `RuntimeConfig.debug_enabled` to false without mutating
`RuntimeConfig.log_enabled`, then exits before command dispatch.
- @param ctx {click.Context} Active Click context.
- @param param {click.Parameter} Option metadata (unused).
- @param value {bool} Parsed `--disable-debug` flag value.
- @return {None} Function return value.
- @satisfies REQ-107
- @satisfies REQ-110

### fn `def _handle_configuration_info_option(` `priv` (L1476-1477)
- @brief Render the configuration tree through `--print` and exit.
- @details Delegates to the shared configuration CLI subsystem for the whole
tree when no path follows the option, or for one canonical path subtree.
- @param ctx {click.Context} Active Click context.
- @param param {click.Parameter} Option metadata (unused).
- @param value {str | None} Optional canonical path selector.
- @return {None} Function return value.
- @satisfies REQ-200
- @satisfies REQ-217
- @satisfies REQ-223

### fn `def _handle_configuration_print_raw_option(` `priv` (L1497-1498)
- @brief Render configuration schema documentation through `--info` and exit.
- @details Uses the same renderer as `--print` with the documentation detail
formatter, for the whole schema or one canonical path.
- @param ctx {click.Context} Active Click context.
- @param param {click.Parameter} Option metadata (unused).
- @param value {str | None} Optional canonical path selector.
- @return {None} Function return value.
- @satisfies REQ-200
- @satisfies REQ-222
- @satisfies REQ-223

### fn `def _handle_configuration_get_option(` `priv` (L1517-1518)
- @brief Emit the raw configuration file bytes through `--print-raw` and exit.
- @param ctx {click.Context} Active Click context.
- @param param {click.Parameter} Option metadata (unused).
- @param value {bool} Parsed `--print-raw` flag value.
- @return {None} Function return value.
- @satisfies REQ-200
- @satisfies REQ-216

### fn `def _handle_configuration_set_option(` `priv` (L1535-1538)
- @brief Emit one configuration value as JSON through `--get` and exit.
- @param ctx {click.Context} Active Click context.
- @param param {click.Parameter} Option metadata (unused).
- @param value {str | None} Canonical path text.
- @return {None} Function return value.
- @satisfies REQ-200
- @satisfies REQ-215

### fn `def _handle_configuration_unset_option(` `priv` (L1557-1558)
- @brief Apply one configuration mutation through `--set` and exit.
- @param ctx {click.Context} Active Click context.
- @param param {click.Parameter} Option metadata (unused).
- @param value {tuple[str, str] | None} Canonical path and raw value pair.
- @return {None} Function return value.
- @satisfies REQ-200
- @satisfies REQ-218
- @satisfies REQ-221

### class `class StartupPreflightGroup(click.Group)` : click.Group (L1576-1671)
- @brief Reset one configuration target through `--unset` and exit.
- @brief Click group subclass that enforces startup preflight ordering and preserves epilog formatting.
- @details Executes startup update-check preflight before Click argument parsing and command dispatch. This guarantees preflight execution even when invocation later fails due to invalid arguments. Overrides epilog rendering to preserve multi-line example formatting without text wrapping.
- @param ctx {click.Context} Active Click context.
- @param param {click.Parameter} Option metadata (unused).
- @param value {str | None} Canonical path text.
- @return {None} Function return value.
- @satisfies REQ-200
- @satisfies REQ-219
- @satisfies REQ-220
- @satisfies REQ-070, REQ-068
- fn `def format_epilog(` (L1586-1589)
  - @brief Click group subclass that enforces startup preflight ordering and preserves epilog formatting.
  - @details Executes startup update-check preflight before Click argument
parsing and command dispatch. This guarantees preflight execution even when
invocation later fails due to invalid arguments. Overrides epilog rendering
to preserve multi-line example formatting without text wrapping.
  - @satisfies REQ-070, REQ-068
- fn `def main(` (L1606-1613)
  - @brief Render epilog text preserving explicit line breaks.
  - @details Writes each epilog line verbatim to the help formatter,
bypassing Click's default text-wrapping behavior that collapses
multi-line examples into a single paragraph.
  - @param ctx {click.Context} Click invocation context.
  - @param formatter {click.HelpFormatter} Help output formatter instance.
  - @return {None} Function return value.
  - @satisfies REQ-068

### fn `def _normalize_utc(value: datetime) -> datetime` `priv` (L1672-1684)
- @brief Normalize datetime values to timezone-aware UTC instances.
- @details Ensures consistent timestamp arithmetic for idle-time persistence and refresh-delay computations when source datetimes are naive or non-UTC.
- @param value {datetime} Source datetime to normalize.
- @return {datetime} Timezone-aware UTC datetime.

### fn `def _format_local_datetime(value: datetime) -> str` `priv` (L1685-1697)
- @brief Format one datetime in local timezone with `%Y-%m-%d %H:%M`.
- @details Normalizes source datetime to UTC, projects it to runtime local timezone, and emits minute-precision text for CLI freshness labels.
- @param value {datetime} Source datetime to format.
- @return {str} Local timezone datetime string.
- @satisfies REQ-084

### fn `def _epoch_to_utc_datetime(epoch_seconds: int) -> datetime` `priv` (L1698-1706)
- @brief Convert epoch-seconds to timezone-aware UTC datetime.
- @param epoch_seconds {int} Epoch timestamp in seconds.
- @return {datetime} UTC datetime from epoch.

### fn `def _build_freshness_line(` `priv` (L1707-1709)

### fn `def _next_utc_month_boundary(reference_time: datetime | None = None) -> datetime` `priv` (L1734-1763)
- @brief Build `Updated/Next` freshness line for CLI panel rendering.
- @brief Resolve the first UTC instant of the next calendar month.
- @details Uses provider idle-time state when available (`last_success_timestamp`,
`idle_until_timestamp`) and falls back to payload `updated_at` plus runtime
interval fallback (`60s`) when idle-time state is unavailable.
- @details Normalizes an optional reference time to UTC, truncates it to the current month boundary, and returns the next month boundary. CLI OpenRouter rendering uses this helper to restore `Resets in:` output when the provider payload omits `metrics.reset_at` for its monthly quota surface. Time complexity O(1). Space complexity O(1).
- @param result {ProviderResult} Provider result carrying fallback `updated_at`.
- @param freshness_state {IdleTimeState | None} Provider idle-time state.
- @param reference_time {datetime | None} Optional source datetime. `None` uses current UTC time.
- @return {str} Deterministic `Updated: ..., Next: ...` label.
- @return {datetime} First UTC instant of the next calendar month.
- @satisfies REQ-084
- @satisfies REQ-011
- @satisfies REQ-034

### fn `def _apply_api_call_delay(throttle_state: dict[str, float | int] | None) -> None` `priv` (L1764-1793)
- @brief Enforce minimum spacing between consecutive provider API calls.
- @details Uses monotonic clock values in `throttle_state` to sleep before a live API request when elapsed time is below configured delay.
- @param throttle_state {dict[str, float | int] | None} Mutable state containing `delay_milliseconds` and `last_call_started`.
- @return {None} Function return value.
- @satisfies REQ-040

### fn `def _coerce_retry_after_seconds(value: object) -> int | None` `priv` (L1794-1825)
- @brief Normalize retry-after metadata to positive integer seconds.
- @details Accepts integer/float/string payload values and converts them to normalized relative-delay seconds. When numeric values represent absolute epoch timestamps (seconds or milliseconds), converts them to `max(0, epoch-now)`. Non-numeric, invalid, and non-positive values return None.
- @param value {object} Retry-after candidate value.
- @return {int | None} Positive retry-after seconds or None when unavailable.
- @satisfies REQ-037
- @satisfies REQ-041

### fn `def _extract_retry_after_seconds(result: ProviderResult) -> int` `priv` (L1826-1846)
- @brief Extract normalized retry-after seconds from provider error payload.
- @details Reads `raw.retry_after_seconds` and clamps to non-negative integer seconds. When unavailable and payload marks `raw.retry_after_unavailable=true`, returns `RuntimeConfig.default_retry_after_seconds`. Invalid or missing values without fallback marker normalize to zero.
- @param result {ProviderResult} Provider result to inspect.
- @return {int} Non-negative retry-after delay in seconds.
- @satisfies REQ-041

### fn `def _classify_provider_failure_log_category(result: ProviderResult) -> str | None` `priv` (L1847-1868)
- @brief Classify provider failure category for runtime logging.
- @details Maps failed provider results to runtime-log categories used by logging requirement checks. Returns `rate_limit` when `raw.status_code` is `429`; returns `oauth` when error text contains OAuth-authentication markers.
- @param result {ProviderResult} Provider result candidate.
- @return {str | None} Failure category token or None when not log-targeted.
- @satisfies REQ-115

### fn `def _append_provider_failure_runtime_log(result: ProviderResult) -> None` `priv` (L1869-1906)
- @brief Append runtime-log row for OAuth and rate-limit provider failures.
- @details Emits non-debug runtime-log entries for provider failure categories `oauth` and `rate_limit` when logging is enabled. Includes `retry_after_seconds` plus extraction source when available; when unavailable, appends explicit `retry_after_unavailable=true` evidence payload.
- @param result {ProviderResult} Provider result to log.
- @return {None} Function return value.
- @satisfies REQ-115

### fn `def _extract_retry_after_for_failure_log(result: ProviderResult) -> tuple[int | None, str]` `priv` (L1907-1938)
- @brief Extract retry-after seconds and source path for failure runtime logs.
- @details Probes normalized and fallback raw payload fields in deterministic order: `raw.retry_after_seconds`, `raw.retry_after`, `raw.error.retry_after_seconds`, and `raw.error.retry_after`. Returns first positive parsed value.
- @param result {ProviderResult} Provider result to inspect.
- @return {tuple[int | None, str]} Tuple `(retry_after_seconds_or_none, source_key)`.
- @satisfies REQ-115

### fn `def _retry_after_probe_payload(raw_payload: dict[str, object]) -> dict[str, object]` `priv` (L1939-1962)
- @brief Build compact retry-after probe evidence for failure runtime logs.
- @details Serializes inspected retry-after fields and top-level key inventory so logs provide explicit evidence when retry-after extraction fails.
- @param raw_payload {dict[str, object]} Provider raw payload dictionary.
- @return {dict[str, object]} JSON-safe probe payload.
- @satisfies REQ-115

### fn `def _is_http_429_result(result: ProviderResult) -> bool` `priv` (L1963-1973)
- @brief Check whether result payload represents HTTP 429 rate limiting.
- @details Uses normalized raw payload marker `status_code == 429`.
- @param result {ProviderResult} Provider result to classify.
- @return {bool} True when result indicates HTTP 429.
- @satisfies REQ-041

### fn `def _serialize_results_payload(` `priv` (L1974-1975)

### fn `def _empty_cache_document() -> dict[str, object]` `priv` (L1992-2006)
- @brief Serialize ProviderResult mapping to `show --json` payload schema.
- @brief Build empty cache document in canonical sectioned schema.
- @details Converts each provider result to JSON-safe dict using Pydantic
serialization with stable key structure.
- @details Returns deterministic cache shape with top-level `payload` and `status` objects so downstream consumers can parse stable keys without null checks.
- @param results {dict[str, ProviderResult]} Provider results keyed by provider id.
- @return {dict[str, dict[str, object]]} JSON payload suitable for CLI output and cache.
- @return {dict[str, object]} Empty cache document.
- @satisfies REQ-003
- @satisfies CTN-004
- @satisfies CTN-004
- @satisfies REQ-003

### fn `def _normalize_cache_document(` `priv` (L2007-2008)

### fn `def _cache_payload_section(cache_document: dict[str, object]) -> dict[str, object]` `priv` (L2031-2043)
- @brief Normalize decoded cache payload to canonical sectioned schema.
- @brief Extract payload section from canonical cache document.
- @details Accepts decoded cache document and enforces object-typed `payload` and
`status` sections. Missing or invalid sections normalize to empty objects.
- @details Returns mutable provider-result mapping from normalized document.
- @param cache_document {dict[str, object] | None} Decoded cache payload from disk.
- @param cache_document {dict[str, object]} Canonical cache document.
- @return {dict[str, object]} Canonical cache document with `payload`/`status`.
- @return {dict[str, object]} Provider payload section.
- @satisfies CTN-004
- @satisfies REQ-003

### fn `def _cache_status_section(cache_document: dict[str, object]) -> dict[str, object]` `priv` (L2044-2056)
- @brief Extract status section from canonical cache document.
- @details Returns mutable provider/window status mapping from normalized document.
- @param cache_document {dict[str, object]} Canonical cache document.
- @return {dict[str, object]} Provider/window status section.

### fn `def _serialize_attempt_status(result: ProviderResult) -> dict[str, object]` `priv` (L2057-2077)
- @brief Serialize one provider/window fetch attempt status for cache persistence.
- @details Converts ProviderResult error state to status object using `OK`/`FAIL`, preserving error text, update timestamp, and optional HTTP status code.
- @param result {ProviderResult} Provider result from current refresh attempt.
- @return {dict[str, object]} Attempt-status payload.
- @satisfies REQ-044

### fn `def _record_attempt_status(` `priv` (L2078-2080)

### fn `def _get_window_attempt_status(` `priv` (L2100-2103)
- @brief Persist one provider/window attempt status into cache status section.
- @details Upserts `status[provider][window]` with serialized attempt metadata and
preserves statuses for untouched providers/windows.
- @param status_section {dict[str, object]} Mutable cache status section.
- @param result {ProviderResult} Provider result to encode.
- @return {None} Function return value.
- @satisfies REQ-044
- @satisfies REQ-046

### fn `def _overlay_cached_failure_status(` `priv` (L2123-2127)
- @brief Read provider/window attempt status from cache status section.
- @details Resolves nested `status[provider][window]` object and validates mapping
shape before returning it to projection helpers.
- @param status_section {dict[str, object]} Cache status section.
- @param provider_key {str} Provider identifier.
- @param window {WindowPeriod} Window identifier.
- @return {dict[str, object] | None} Attempt status object or None.

### fn `def _filter_cached_payload(` `priv` (L2178-2181)
- @brief Overlay cached failure status onto projected result.
- @details Reads `status[provider][window]`; when status marks `FAIL` with a
non-empty error string, returns a copy of projected result carrying the cached
error and optional status code while preserving payload metrics.
- @param provider_key {str} Provider id in cache sections.
- @param target_window {WindowPeriod} Requested window used for status lookup.
- @param projected_result {ProviderResult} Cached payload result after projection.
- @param status_section {dict[str, object]} Cache status section.
- @return {ProviderResult} Result with overlaid cached error state when applicable.
- @satisfies REQ-085
- @satisfies REQ-060
- @satisfies REQ-061

### fn `def _filter_idle_time_by_provider(` `priv` (L2237-2240)
- @brief Filter canonical cache document by provider selector and enable-state.
- @details Filters both cache sections (`payload`, `status`) so output
contains only provider nodes allowed by `allowed_provider_keys` and the
optional selected provider. Schema keys remain stable even when all
providers are filtered out.
- @param cache_document {dict[str, object]} Canonical cache document.
- @param provider_filter {ProviderName | None} Optional provider selector.
- @param allowed_provider_keys {set[str] | None} Optional enabled-provider key set.
- @return {dict[str, object]} Filtered cache document with canonical sections.
- @satisfies REQ-126

### fn `def _enabled_provider_keys(runtime_config: RuntimeConfig) -> set[str]` `priv` (L2273-2292)
- @brief Filter provider-keyed idle-time map by selector and enable-state.
- @brief Resolve enabled-provider key set from runtime configuration.
- @details Converts `resolve_enabled_providers(...)` mapping output into a set of enabled provider keys used by cache, idle-time, and render filtering. Time complexity O(P). Space complexity O(P), where P is provider count.
- @param idle_time_by_provider {dict[str, IdleTimeState]} Provider idle-time state map.
- @param provider_filter {ProviderName | None} Optional provider selector.
- @param allowed_provider_keys {set[str] | None} Optional enabled-provider key set.
- @param runtime_config {RuntimeConfig} Runtime configuration carrying provider flags.
- @return {dict[str, IdleTimeState]} Filtered provider idle-time map.
- @return {set[str]} Enabled provider keys.
- @satisfies REQ-003
- @satisfies REQ-084
- @satisfies REQ-124
- @satisfies REQ-126
- @satisfies CTN-017
- @satisfies REQ-123
- @satisfies REQ-124
- @satisfies REQ-126

### fn `def _serialize_enabled_providers(` `priv` (L2293-2294)

### fn `def _serialize_idle_time_state(` `priv` (L2310-2311)
- @brief Serialize provider-enable flags for `show --json`.
- @details Returns normalized provider-keyed booleans for all known
providers. Missing config keys normalize to `true` for backward
compatibility.
- @param runtime_config {RuntimeConfig} Runtime configuration carrying provider flags.
- @return {dict[str, bool]} Provider-keyed enabled-state mapping.
- @satisfies CTN-017
- @satisfies REQ-126
- @satisfies REQ-127

### fn `def _serialize_freshness_state(` `priv` (L2326-2327)
- @brief Serialize provider-keyed idle-time state for `show --json`.
- @param idle_time_by_provider {dict[str, IdleTimeState]} Provider idle-time map.
- @return {dict[str, dict[str, object]]} JSON-safe provider idle-time section.
- @satisfies REQ-003
- @satisfies CTN-009

### fn `def _fixed_effective_window(provider_name: ProviderName) -> WindowPeriod | None` `priv` (L2351-2365)
- @brief Serialize provider-keyed freshness data for `show --json`.
- @brief Resolve provider fixed effective window override for `show` surfaces.
- @details Projects idle-time timestamps into GNOME-aligned `freshness` entries and
emits local-time `%Y-%m-%d %H:%M` strings for direct parity checks.
- @details Returns `30d` for providers that ignore requested window arguments and must expose a canonical window in payload, text, and JSON output.
- @param idle_time_by_provider {dict[str, IdleTimeState]} Provider idle-time map.
- @param provider_name {ProviderName} Provider enum key.
- @return {dict[str, dict[str, object]]} JSON-safe provider freshness section.
- @return {WindowPeriod | None} Fixed window override, or None when provider is variable-window.
- @satisfies REQ-003
- @satisfies REQ-084
- @satisfies REQ-010
- @satisfies REQ-011
- @satisfies REQ-012
- @satisfies REQ-097

### fn `def _serialize_extension_window_labels(` `priv` (L2366-2367)

### fn `def _project_cached_window(` `priv` (L2390-2393)
- @brief Serialize provider window labels for GNOME extension bar rendering.
- @details Exports provider-keyed fixed window labels from canonical
fixed-window provider mapping for `show --json` `extension.window_labels`.
When `enabled_provider_keys` is provided, disabled providers are omitted.
- @param enabled_provider_keys {set[str] | None} Optional enabled-provider key set.
- @return {dict[str, str]} Provider-keyed window label map.
- @satisfies REQ-003
- @satisfies REQ-017
- @satisfies REQ-126

### fn `def _load_cached_results(` `priv` (L2446-2450)
- @brief Project cached raw payload to requested window without network I/O.
- @details Attempts provider-specific `_parse_response` projection when cached
window differs from requested window; providers with fixed effective windows
(`copilot`, `openrouter`, `openai`, `geminiai`, `zai`, `deepseek`) bypass projection and preserve
canonical window values.
Returns original result on projection failure or when parser is unavailable.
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

### fn `def _update_idle_time_after_refresh(` `priv` (L2494-2496)
- @brief Decode cached JSON payload into ProviderResult mapping.
- @details Validates cached payload entries using `ProviderResult` schema, applies
provider filtering, and projects cached windows to requested window when possible.
Invalid entries are skipped. GeminiAI cached FAIL status is overlaid from `status`
section onto projected payload result for surface-level error rendering.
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

### fn `def _project_next_reset(resets_at_str: str, window: WindowPeriod) -> datetime | None` `priv` (L2575-2606)
- @brief Persist provider-scoped idle-time metadata after refresh completion.
- @brief Compute the next reset boundary after a stale resets_at timestamp.
- @details Computes per-provider idle-time state after refresh execution.
Successful-only provider cycles schedule `idle_until = last_success_at + idle_delay_seconds`.
Provider cycles containing failures schedule
`idle_until = last_attempt_at + max(idle_delay_seconds, resolved_retry_after_seconds)`,
where fallback resolution uses `RuntimeConfig.default_retry_after_seconds` when
provider payload marks `retry_after_unavailable=true`.
- @details Advances `resets_at_str` by multiples of the window period until the result is strictly greater than current UTC time. Returns None if `resets_at_str` is unparseable or the window period is not in `_WINDOW_PERIOD_TIMEDELTA`.
- @param fetched_results {list[ProviderResult]} Live results produced by refresh calls.
- @param runtime_config {RuntimeConfig} Runtime delay configuration.
- @param resets_at_str {str} ISO 8601 timestamp string of the last known reset boundary. May have a Z suffix (converted to +00:00) or an explicit timezone offset.
- @param window {WindowPeriod} Window period whose duration drives the projection step.
- @return {None} Function return value.
- @return {datetime | None} Projected future reset datetime in UTC, or None on parse error.
- @note Uses `math.ceil` to determine the minimum number of full cycles to advance.
- @satisfies REQ-038
- @satisfies REQ-041
- @satisfies REQ-002

### fn `def _apply_reset_projection(result: ProviderResult) -> ProviderResult` `priv` (L2607-2641)
- @brief Return a copy of `result` with `metrics.reset_at` set to the projected next reset boundary when it is currently None but the raw payload contains a parseable past `resets_at` string for the result's window.
- @details When a ProviderResult is obtained from stale disk cache (last-good path) or from a cross-window raw re-parse, `_parse_response` correctly sets `reset_at=None` for past timestamps. This function recovers the display information by projecting the next future reset boundary from the raw payload's `resets_at` field, ensuring the 'Resets in:' countdown is shown even when the cached timestamp has already elapsed. If `reset_at` is already non-None, or the raw payload has no parseable `resets_at` for the window, or projection fails, the original result is returned unchanged.
- @param result {ProviderResult} Candidate result whose reset_at may require projection.
- @return {ProviderResult} Original result unchanged if no projection is needed; otherwise a new ProviderResult with metrics.reset_at set to the projected datetime.
- @see _project_next_reset
- @satisfies REQ-002

### fn `def get_providers() -> dict[ProviderName, BaseProvider]` (L2642-2659)
- @brief Execute get providers.
- @details Applies get providers logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
- @return {dict[ProviderName, BaseProvider]} Function return value.

### fn `def parse_window(window: str) -> WindowPeriod` (L2660-2679)
- @brief Execute parse window.
- @details Applies parse window logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
- @param window {str} Input parameter `window`.
- @return {WindowPeriod} Function return value.
- @throws {Exception} Propagates explicit raised error states from internal validation or provider operations.

### fn `def parse_provider(provider: str) -> ProviderName | None` (L2680-2696)
- @brief Execute parse provider.
- @details Applies parse provider logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
- @param provider {str} Input parameter `provider`.
- @return {ProviderName | None} Function return value.
- @throws {Exception} Propagates explicit raised error states from internal validation or provider operations.

### fn `def _provider_result_debug_summary(result: ProviderResult) -> str` `priv` (L2697-2722)
- @brief Serialize provider result payload for debug log rows.
- @details Builds JSON summary including provider id, window id, error state, error text, and raw payload object using deterministic key ordering. Serialization failures fallback to minimal scalar diagnostics.
- @param result {ProviderResult} Provider result instance to summarize.
- @return {str} JSON debug summary string.
- @satisfies REQ-114

### fn `def _extract_error_json_payload_for_debug_log(result: ProviderResult) -> str | None` `priv` (L2723-2744)
- @brief Extract unmodified JSON error payload text for debug logging.
- @details Returns the original `raw["body"]` string only when provider result is an error and `raw["body"]` is a syntactically valid JSON text payload. Content is returned byte-for-byte without normalization or re-serialization.
- @param result {ProviderResult} Provider result instance to inspect.
- @return {str | None} Raw JSON payload text, or None when unavailable/non-JSON.
- @satisfies REQ-114

### fn `def _append_provider_debug_runtime_log(result: ProviderResult) -> None` `priv` (L2745-2770)
- @brief Append debug runtime-log rows for one provider fetch result.
- @details Emits canonical provider debug summary row and, for failed API calls with JSON error bodies, appends an additional row including the full unmodified JSON response payload exactly as received from the API.
- @param result {ProviderResult} Provider result to log.
- @return {None} Function return value.
- @satisfies REQ-114

### fn `def _fetch_result(` `priv` (L2771-2774)

### fn `def _refresh_and_persist_cache_payload(` `priv` (L2824-2828)
- @brief Execute one provider refresh call without legacy TTL cache reuse.
- @details Executes throttled provider fetch and returns normalized success/error
results for the requested window.
- @param provider {BaseProvider} Provider instance to fetch from.
- @param window {WindowPeriod} Time window for the fetch.
- @param throttle_state {dict[str, float | int] | None} Mutable throttling state
used to enforce inter-call spacing for live API requests.
- @return {ProviderResult} Refreshed provider result for requested window.
- @satisfies CTN-004
- @satisfies REQ-043
- @satisfies REQ-040
- @satisfies REQ-112
- @satisfies REQ-114
- @satisfies REQ-115

### fn `def retrieve_results_via_cache_pipeline(` (L2906-2911)
- @brief Execute modular API calls, merge results into cache in memory, then persist.
- @details Executes provider fetches for configured providers only, records
per-provider/window attempt status in memory, updates payload only for successful
provider/window outcomes, computes new idle-time values using
`idle_until = max(current_time + retry_after, current_time + idle_delay)` for errors,
then writes updated `cache.json` and `idle-time.json` under lock in a single write.
The `cache_document` parameter is the previously loaded cache content passed from
`retrieve_results_via_cache_pipeline` to avoid redundant disk reads.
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

### fn `def _build_cached_dual_window_results(` `priv` (L3100-3103)
- @brief Execute shared cache-based retrieval pipeline for CLI `show`.
- @details Implements the canonical `show` process flow:
(1) Evaluate idle-time per provider to determine refresh need.
(2) If at least one provider has expired idle-time: execute modular API calls
only for expired providers, collect results in memory, compute new idle-time
values, write updated `cache.json` and `idle-time.json` under lock file.
(3) Read `cache.json` under lock file (single read per execution).
(4) Return decoded results for presentation.
Performs at most one `load_cli_cache` disk read per execution when no refresh is
needed, and at most one read (before refresh) plus one write when refresh occurs.
After refresh, the in-memory cache document is used directly without a second read.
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

### fn `def main(ctx: click.Context) -> None` `@click.pass_context` (L3301-3311)
- @brief Execute main.
- @details Applies main logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
- @return {None} Function return value.
- @satisfies REQ-068

### fn `def show(provider: str, window: str, output_json: bool, force_refresh: bool) -> None` (L3344-3543)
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

### fn `def _provider_display_name(provider_name: ProviderName) -> str` `priv` (L3558-3574)
- @brief Resolve human-facing provider title for terminal panel rendering.
- @details Maps machine-readable provider keys to display names aligned with CLI and GNOME extension output surfaces; applies uppercase `GEMINIAI` override for provider key `geminiai`.
- @param provider_name {ProviderName} Provider enum key.
- @return {str} Human-facing provider display name.
- @satisfies REQ-062

### fn `def _provider_panel_sort_key(provider_name: ProviderName) -> tuple[int, str]` `priv` (L3575-3590)
- @brief Build deterministic provider sort key for CLI `show` panel ordering.
- @details Applies canonical provider order `agy/openrouter/copilot/codex/openai/geminiai/zai/deepseek`; unknown providers are appended after known providers using lexical fallback.
- @param provider_name {ProviderName} Provider enum key.
- @return {tuple[int, str]} `(rank, provider_name.value)` sort key.
- @satisfies REQ-067
- @satisfies TST-030

### fn `def _ordered_rendered_panels(` `priv` (L3591-3592)

### fn `def _provider_panel_color_code(provider_name: ProviderName) -> str` `priv` (L3608-3617)
- @brief Order rendered CLI provider panels by canonical provider sequence.
- @brief Resolve ANSI color code for one provider output surface.
- @details Sorts the already-filtered CLI render queue with `_provider_panel_sort_key(...)`
so visible panels keep stable `agy/openrouter/copilot/codex/openai/geminiai/zai/deepseek`
ordering regardless of which disabled providers were removed earlier. Time
complexity O(P log P). Space complexity O(P).
- @param rendered_panels {list[tuple[ProviderName, str, list[str]]]} CLI render queue after provider filtering.
- @param provider_name {ProviderName} Provider enum key.
- @return {list[tuple[ProviderName, str, list[str]]]} New render queue in canonical provider order.
- @return {str} ANSI foreground color code.
- @satisfies REQ-067
- @satisfies REQ-133
- @satisfies REQ-067

### fn `def _provider_supports_api_counters(provider_name: ProviderName) -> bool` `priv` (L3618-3633)
- @brief Determine whether provider panels always render API counter lines.
- @details Returns true for providers that expose requests/token counters in CLI and GNOME output surfaces, enforcing null-to-zero normalization. OpenRouter is excluded: its key API exposes no per-key request/token counters, so its `OK` blocks render the `Total cost:` row instead of `Requests`/`Tokens` rows (REQ-155).
- @param provider_name {ProviderName} Provider enum key.
- @return {bool} True when requests/tokens lines must render on OK state.
- @satisfies REQ-036
- @satisfies REQ-155

### fn `def _should_render_cli_progress_bar(provider_name: ProviderName) -> bool` `priv` (L3634-3658)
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

### fn `def _build_cli_usage_line(` `priv` (L3659-3660)

### fn `def _strip_ansi_sequences(value: str) -> str` `priv` (L3684-3695)
- @brief Build one CLI usage row with provider-specific progress-bar policy.
- @brief Remove ANSI SGR color escape sequences from terminal text.
- @details Uses `_should_render_cli_progress_bar(...)` to emit
`Usage: <window> <progress_bar> <percent>%` for `agy`, `openrouter`,
`copilot`, and `codex`. Returns `Usage: <window> <percent>%` for
`openai/geminiai` so those providers omit progress-bar glyphs while
preserving explicit window and percentage text. Time complexity O(W) when a
progress bar is rendered and O(1) otherwise. Space complexity O(W) when a
progress bar is rendered and O(1) otherwise.
- @details Strips `\x1b[...m` segments so panel width calculations can use visible glyph length instead of byte length with hidden control codes.
- @param provider_name {ProviderName} Provider enum key.
- @param window_label {str} Effective usage-window label for rendered text.
- @param percent {float} Usage percentage value.
- @param value {str} Input string that may include ANSI color escapes.
- @return {str} Rendered CLI usage row.
- @return {str} String with ANSI SGR escapes removed.
- @satisfies REQ-128
- @satisfies REQ-131
- @satisfies REQ-132
- @satisfies REQ-067

### fn `def _visible_text_length(value: str) -> int` `priv` (L3696-3707)
- @brief Compute visible text length for terminal panel alignment.
- @details Calculates string length after ANSI SGR stripping to keep bordered-panel width deterministic for colored progress bar rows.
- @param value {str} Input string potentially containing ANSI escapes.
- @return {int} Visible glyph count used by panel width and padding logic.
- @satisfies REQ-067

### fn `def _ansi_ljust(value: str, width: int) -> str` `priv` (L3708-3720)
- @brief Left-pad ANSI-colored text to one visible width.
- @details Appends trailing spaces using visible-length semantics so rows that include ANSI escapes align with border columns exactly.
- @param value {str} Source text rendered inside one panel cell.
- @param width {int} Target visible width for the panel cell.
- @return {str} Padded terminal text preserving existing ANSI sequences.
- @satisfies REQ-067

### fn `def _ansi_rjust(value: str, width: int) -> str` `priv` (L3721-3733)
- @brief Right-pad ANSI-colored text to one visible width.
- @details Prefixes leading spaces using visible-length semantics so rows that include ANSI escapes align right to panel content width deterministically.
- @param value {str} Source text rendered inside one panel cell.
- @param width {int} Target visible width for the panel cell.
- @return {str} Right-aligned terminal text preserving ANSI sequences.
- @satisfies REQ-067

### fn `def _is_right_aligned_panel_line(value: str) -> bool` `priv` (L3734-3746)
- @brief Determine whether one panel body line must render right-aligned.
- @details Marks freshness rows (`Updated: ..., Next: ...`) for right-aligned rendering while all other body rows remain left-aligned.
- @param value {str} Panel body line candidate.
- @return {bool} True when line requires right alignment.
- @satisfies REQ-067
- @satisfies REQ-084

### fn `def _format_bright_white_bold(value: str) -> str` `priv` (L3747-3759)
- @brief Wrap one metric value with bright-white bold ANSI style.
- @details Applies ANSI SGR sequences for bold (`1`) and bright-white foreground (`97`) and appends reset (`0`) for deterministic inline metric emphasis.
- @param value {str} Visible metric value string.
- @return {str} Styled value with ANSI SGR wrappers.
- @satisfies REQ-035
- @satisfies REQ-051

### fn `def _wrap_panel_lines(body_lines: list[str], wrap_width: int) -> list[str]` `priv` (L3760-3784)
- @brief Wrap panel body lines to one deterministic visible width.
- @details Applies ANSI-aware wrapping: lines containing ANSI SGR sequences are measured by visible glyph length and wrapped on stripped text only when needed.
- @param body_lines {list[str]} Raw panel body lines.
- @param wrap_width {int} Maximum visible width for one wrapped line.
- @return {list[str]} Wrapped panel lines ready for width calculation/rendering.
- @satisfies REQ-067

### fn `def _panel_content_width(title: str, body_lines: list[str]) -> int` `priv` (L3785-3804)
- @brief Resolve one panel visible content width from title and body lines.
- @details Computes width from wrapped visible-line lengths and clamps to configured min/max panel boundaries.
- @param title {str} Panel title string.
- @param body_lines {list[str]} Raw body lines for the panel.
- @return {int} Content width used for bordered panel rendering.
- @satisfies REQ-067

### fn `def _resolve_shared_panel_content_width(` `priv` (L3805-3806)

### fn `def _emit_provider_panel(` `priv` (L3824-3828)
- @brief Resolve shared panel width for one CLI show rendering cycle.
- @details Selects the largest computed content width across all rendered
provider panels, then applies that width to every panel in the cycle.
- @param rendered_panels {list[tuple[ProviderName, str, list[str]]]} Render queue.
- @return {int} Shared content width used by all emitted panels.
- @satisfies REQ-067

### fn `def _format_http_status_retry_line(` `priv` (L3878-3880)
- @brief Render provider-colored ANSI bordered output panel with wrapped content lines.
- @details Creates fixed-width terminal panels aligned with GNOME extension
card layout, preserving deterministic borders and line wrapping behavior.
The panel frame follows the generated-table border contract: rounded
corners `╭`/`╮`/`╰`/`╯` and the title/body separator rendered as the
double-line border `╞` + `═` fills + `╡` (REQ-267, REQ-268). Border and
title color use provider-specific ANSI palette.
- @param provider_name {ProviderName} Provider enum key.
- @param title {str} Panel header text.
- @param body_lines {list[str]} Content lines rendered in panel body.
- @param content_width {int | None} Shared content width override for this panel.
- @return {None} Function return value.
- @satisfies REQ-067
- @satisfies REQ-267
- @satisfies REQ-268

### fn `def _build_fail_panel_lines(` `priv` (L3902-3905)
- @brief Build normalized HTTP status/retry diagnostic line for text output.
- @details Returns one deterministic line matching requirement wording:
`HTTP status: <code>, Retry after: <seconds> sec.` when both values exist.
- @param status_code_raw {object} Status code candidate from result raw payload.
- @param retry_after_raw {object} Retry-after candidate from result raw payload.
- @return {str | None} Diagnostic line or None when both values are missing.
- @satisfies REQ-037

### fn `def _extract_copilot_extra_premium_cost(result: ProviderResult) -> float | None` `priv` (L3926-3986)
- @brief Build deterministic CLI body lines for one failed provider panel.
- @brief Resolve Copilot premium-request overage cost from normalized raw payload.
- @details Emits the required failed-state block layout: `Status: FAIL`, blank
separator, `Reason: <reason>`, blank separator, and one right-aligned
freshness line (`Updated: ..., Next: ...`) using provider freshness state.
- @details Computes Copilot overage primarily from `metrics.remaining` semantics: `0` when `remaining >= 0`, otherwise `-remaining * unit_cost`. Falls back to direct `premium_requests_extra_cost` or `max(premium_requests - premium_requests_included, 0) * unit_cost` when `remaining` is unavailable.
- @param result {ProviderResult} Provider result used for freshness fallback.
- @param reason {str} Normalized failure reason text.
- @param freshness_state {IdleTimeState | None} Optional provider freshness state.
- @param result {ProviderResult} Copilot provider result candidate.
- @return {list[str]} Ordered panel body lines for failed-state rendering.
- @return {float | None} Non-negative overage cost value or None when unavailable.
- @satisfies REQ-036
- @satisfies REQ-084
- @satisfies REQ-012
- @satisfies REQ-129

### fn `def _build_copilot_extra_premium_cost_line(result: ProviderResult) -> str | None` `priv` (L3987-4002)
- @brief Build CLI Copilot cost row from premium-request overage payload fields.
- @details Formats fallback Copilot cost text as `Cost: <currency><value>` when `metrics.cost` is unavailable and overage fields can still be resolved from raw payload.
- @param result {ProviderResult} Copilot provider result candidate.
- @return {str | None} Formatted row `Cost: ...` or None.
- @satisfies REQ-129

### fn `def _coerce_zai_quota_reset_at(quota: dict[str, object]) -> datetime | None` `priv` (L4003-4038)
- @brief Resolve a Z.ai quota reset datetime from round-trip-safe fields.
- @details The shared cache pipeline serializes provider results with `model_dump(mode="json")`, which converts the untyped `raw.zai_quotas[i].reset_at` datetime into an ISO-8601 string, and reloads it via `ProviderResult.model_validate` without reconverting nested raw values. This helper restores a timezone-aware UTC datetime by preferring the round-trip-safe `reset_at_epoch_ms` integer (consumed identically by the GNOME extension card) and falling back to a `datetime` or ISO-8601 string `reset_at`, so `Resets in:` rows render on both the fresh-fetch and cached `show` paths.
- @param quota {dict[str, object]} Normalized Z.ai quota record.
- @return {datetime | None} UTC reset datetime or None when unavailable/invalid.
- @satisfies REQ-137

### fn `def _build_zai_quota_lines(result: ProviderResult) -> list[str]` `priv` (L4039-4085)
- @brief Build Z.ai per-quota usage and reset rows for CLI text panels.
- @details Projects the normalized `raw.zai_quotas` array into one `Usage: <label> <progress_bar> <percent>%` row followed by one `Resets in: <duration>` row per quota when a reset timestamp is available. Quotas without a parseable percentage normalize to `0.0%`; quotas without a future reset time omit the reset row. Usage rows delegate to `_build_cli_usage_line(ProviderName.ZAI, ...)` so Z.ai renders the standard fixed-width bracketed progress bar like `agy/openrouter/copilot/codex`. Quota labels resolve from the `label` field with the round-trip-safe `quota_key` fallback. Reset datetimes are resolved via `_coerce_zai_quota_reset_at` from the round-trip-safe `reset_at_epoch_ms` field (with `datetime`/ISO-string `reset_at` fallback) so cached `show` executions render `Resets in:` rows after the `model_dump(mode="json")` -> `model_validate` cache round-trip.
- @param result {ProviderResult} Z.ai provider result.
- @return {list[str]} Ordered quota usage/reset detail lines.
- @satisfies REQ-137
- @satisfies REQ-140

### fn `def _build_agy_quota_lines(result: ProviderResult) -> list[str]` `priv` (L4086-4133)
- @brief Build Antigravity per-quota usage rows for CLI text panels.
- @details Projects the `raw.agy_quotas` array into one `<stored label> <progress_bar> <percent>%` row per quota after reconciling the records through `AntigravityProvider.canonicalize_quota_records(...)`, so cached payloads written before the model-family label format render the canonical REQ-278 render order with the REQ-159/REQ-160 model-family labels. The generic `Usage:` prefix is intentionally omitted because each stored label already carries the model-family description and the quota window token (REQ-279). Quotas without a parseable percentage normalize to `0.0%`. Rows delegate bar rendering to `_progress_bar(...)` so Antigravity renders the standard fixed-width bracketed progress bar like the other bar providers. Quota labels render verbatim (REQ-168) with the round-trip-safe `quota_key` fallback and a `Quota` terminal fallback.
- @param result {ProviderResult} Antigravity provider result.
- @return {list[str]} Ordered quota usage detail lines.
- @satisfies REQ-168
- @satisfies REQ-278
- @satisfies REQ-279

### fn `def _build_deepseek_balance_lines(result: ProviderResult) -> list[str]` `priv` (L4134-4210)
- @brief Build DeepSeek monetary balance rows for CLI text panels.
- @details Projects `metrics.remaining` into one `Balance: <currency_symbol><value>` row rendered in bold bright white, then appends `Topped up: <currency_symbol><topped_up_balance>` and `Granted: <currency_symbol><granted_balance>` from the preferred `raw.deepseek_balance_infos[0]` record when those values are finite (REQ-251). The DeepSeek balance API exposes no quota, percentage, request, token, or spend basis, so no `Usage:`, progress-bar, `Requests`, `Tokens`, `Spent`, or `Cost` row is produced (REQ-246, REQ-252). Additional normalized `raw.deepseek_balance_infos` records are appended as `Balance (<currency>): <currency_symbol><value>` rows so multi-currency accounts stay visible without re-parsing API strings.
- @param result {ProviderResult} DeepSeek provider result.
- @return {list[str]} Ordered balance detail lines.
- @satisfies REQ-245
- @satisfies REQ-246
- @satisfies REQ-251
- @satisfies REQ-252

### fn `def _build_result_panel(` `priv` (L4211-4215)

### fn `def _format_billing_service_descriptions(services: list[object]) -> str | None` `priv` (L4518-4545)
- @brief Build one provider panel title/body payload for CLI text rendering.
- @brief Build human-readable GeminiAI billing service summary.
- @details Formats deterministic panel lines for one provider/window result and
preserves provider-specific metrics/error rendering rules used by `show`.
`FAIL` states emit `Status: FAIL`, `Reason: <reason>`, and `Updated/Next`
separated by blank lines. `OK` states emit `Status: OK` first, render
`agy/openrouter/copilot/codex` usage rows as
`Usage: <window> <progress_bar> <percent>%`, render `openai/geminiai`
usage rows as `Usage: <window> <percent>%`, render `deepseek` as monetary
balance rows only (`Balance: <currency_symbol><remaining>`), default
OpenRouter usage display
to `0.0%` when quota inputs are unavailable so the CLI stays aligned with
GNOME single-window progress-bar behavior, do not emit `Window <window>`
headings, insert one blank separator between Copilot `Remaining credits`
and `Cost` rows, and end with one right-aligned freshness line.
OpenRouter `OK` blocks render the currency-symbol-prefixed key rows
`Key limit (30d)`, `Key spent (30d)`, and `Key remaining (30d)` followed
by the account rows `Account remaining credit`, `Account usage
(all-time)`, and `Account spent (all-time)` after one blank separator,
each omitted when its value is absent (REQ-269, REQ-273, REQ-275,
REQ-277), and MUST NOT render `Requests`/`Tokens` rows because the key
API exposes no request/token counters (REQ-155).
- @details Extracts ordered `service_description` values from billing service entries and returns all valid names in source order as one comma-separated summary string.
- @param name {ProviderName} Provider name enum value.
- @param result {ProviderResult} Provider result to render.
- @param label {str | None} Optional window label suffix (e.g. `"5h"`, `"7d"`).
- @param freshness_state {IdleTimeState | None} Optional provider idle-time state
carrying `last_success_timestamp` and `idle_until_timestamp` freshness values.
- @param services {list[object]} Billing service entries from GeminiAI raw billing payload.
- @return {tuple[str, list[str]]} Panel title and body lines.
- @return {str | None} Comma-separated service names summary without surrounding parentheses, or `None` when no valid names exist.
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
- @satisfies REQ-106

### fn `def _build_dual_window_section(` `priv` (L4546-4548)

### fn `def _build_dual_window_panel(` `priv` (L4564-4568)
- @brief Build one labeled dual-window CLI section.
- @details Prepends the raw window label (`5h` or `7d`) to the ordered detail
lines for one dual-window provider section. The helper intentionally preserves
duplicate metric text across sections so identical `Usage` or `Resets in`
rows remain visible in both windows.
- @param window_label {str} Window label text rendered as the section heading.
- @param detail_lines {list[str]} Ordered non-empty detail lines for one window.
- @return {list[str]} Section heading followed by the provided detail lines.
- @satisfies REQ-002

### fn `def _print_result(name: ProviderName, result, label: str | None = None) -> None` `priv` (L4674-4698)
- @brief Build one grouped CLI panel for dual-window providers.
- @brief Render CLI text output for one provider result.
- @details Produces one provider panel from `5h` and `7d` results while
keeping explicit `5h` and `7d` section labels and preserving duplicate
section content when both windows render identical metric text. `FAIL`
states emit `Status: FAIL`, `Reason: <reason>`, and `Updated/Next`
separated by blank lines. `OK` states emit `Status: OK` first, preserve
usage rows formatted as `Usage: <window> <progress_bar> <percent>%`, avoid
`Window <window>` headings, and append one trailing right-aligned freshness
line.
- @details Formats provider-specific usage text, reset countdown, remaining credits, cost, requests, and token counts for one provider/window result. `openai/geminiai` usage rows omit progress bars while other providers keep existing bar rendering. Cost is formatted using `metrics.currency_symbol` (never hardcoded `$`).
- @param name {ProviderName} Provider enum value.
- @param result_5h {ProviderResult} Five-hour provider result.
- @param result_7d {ProviderResult} Seven-day provider result.
- @param freshness_state {IdleTimeState | None} Optional provider freshness state.
- @param name {ProviderName} Provider name enum value.
- @param result {ProviderResult} Provider result to render.
- @param label {str | None} Optional window label suffix (e.g. `"5h"`, `"7d"`).
- @return {tuple[str, list[str]]} Provider title and grouped body lines.
- @return {None} Function return value.
- @satisfies REQ-002
- @satisfies REQ-035
- @satisfies REQ-067
- @satisfies REQ-084
- @satisfies REQ-128
- @satisfies REQ-129
- @satisfies REQ-034
- @satisfies REQ-035
- @satisfies REQ-051
- @satisfies REQ-067
- @satisfies REQ-128
- @satisfies REQ-129
- @satisfies REQ-131
- @satisfies REQ-132

### fn `def _format_reset_duration(seconds: float) -> str` `priv` (L4699-4714)
- @brief Execute format reset duration.
- @details Applies format reset duration logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
- @param seconds {float} Input parameter `seconds`.
- @return {str} Function return value.

### fn `def _progress_bar_layout(percent: float, width: int) -> tuple[int, int, int]` `priv` (L4715-4747)
- @brief Compute fixed-width CLI progress-bar segment widths.
- @details Normalizes `percent` to a non-negative finite value. Percentages up to `100` allocate provider-color fill plus empty cells. Percentages above `100` allocate one 100%-boundary marker cell and one over-limit segment scaled across the extra `0..100` range, clamped for larger values, and forced visible for any positive over-limit usage. Time complexity O(1). Space complexity O(1).
- @param percent {float} Raw usage percentage.
- @param width {int} Total cell width inside the surrounding brackets.
- @return {tuple[int, int, int]} Tuple `(base_width, over_limit_width, marker_width)`.
- @satisfies REQ-122

### fn `def _progress_bar(percent: float, provider_name: ProviderName, width: int = 20) -> str` `priv` (L4748-4772)
- @brief Render one fixed-width CLI usage bar.
- @details Uses provider-color fill for in-limit usage. Percentages above `100` preserve fixed bar width by rendering a bright-white `|` marker at the 100% boundary and a neutral shaded over-limit segment (`▓`) inside the same bar. Time complexity O(width). Space complexity O(width).
- @param percent {float} Raw usage percentage.
- @param provider_name {ProviderName} Provider enum key for base-fill color mapping.
- @param width {int} Total cell width inside the surrounding brackets.
- @return {str} ANSI-colored progress bar string.
- @satisfies REQ-122
- @satisfies REQ-128

### fn `def doctor() -> None` (L4777-4832)
- @brief Execute doctor.
- @details Applies doctor logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
- @return {None} Function return value.

### fn `def env() -> None` (L4837-4845)
- @brief Execute env.
- @details Applies env logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
- @return {None} Function return value.

### fn `def _expand_user_home_path(raw_path: str) -> str` `priv` (L4846-4858)
- @brief Expand home-directory references in one user-provided file path.
- @details Resolves a leading `~` or `~user` segment through `os.path.expanduser` and `$HOME`-style variable references through `os.path.expandvars`, returning the resolved path text unchanged when no reference applies.
- @param raw_path {str} Raw path text entered at the setup prompt.
- @return {str} Path text with home-directory references resolved.
- @satisfies REQ-265

### fn `def setup() -> None` (L4863-5062)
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

### fn `def login(provider: str | None) -> None` (L5262-5290)
- @brief Execute provider login dispatch.
- @details With `--provider`, executes the single provider login flow and prints diagnostics with non-zero exit for unsupported provider values. Without `--provider`, delegates to `_login_error_state_providers(...)` so only login-capable providers whose cached last-attempt status is `FAIL` are re-authenticated (the former default `copilot` fallback is removed).
- @param provider {str | None} Optional provider selector (`copilot`, `geminiai`); `None` selects cached error-state providers.
- @return {None} Function return value.
- @throws {SystemExit} Exits non-zero for unsupported provider values and failed login flows.
- @satisfies REQ-172
- @satisfies REQ-173
- @satisfies REQ-174
- @satisfies REQ-175

### fn `def _login_copilot() -> None` `priv` (L5291-5318)
- @brief Execute login copilot.
- @details Applies login copilot logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
- @return {None} Function return value.

### fn `def _login_geminiai() -> None` `priv` (L5319-5343)
- @brief Print the GeminiAI service-account authentication guidance.
- @details GeminiAI authenticates exclusively through the service-account key JSON persisted by `aibar setup`; no interactive OAuth authorization flow exists, so the command prints an informational message and returns with exit status 0.
- @return {None} Function return value.
- @satisfies REQ-261

### fn `def _select_login_error_providers() -> list[ProviderName]` `priv` (L5350-5379)
- @brief Select login-capable providers whose cached last-attempt status is FAIL.
- @details Reads `~/.cache/aibar/cache.json` through the locked `load_cli_cache` reader, extracts the canonical `status` section via `_cache_status_section(...)`, and returns one registry-ordered entry per login-capable provider carrying at least one cached window status with `result == "FAIL"`. Providers whose cached window statuses are all `OK` or absent are skipped (REQ-173). Missing, corrupt, or empty cache documents yield an empty selection.
- @return {list[ProviderName]} Registry-ordered login-capable providers in error state.
- @note Complexity: O(P*W) time over providers P and cached windows W; O(P) space.
- @satisfies REQ-172
- @satisfies REQ-173

### fn `def _login_error_state_providers() -> None` `priv` (L5380-5425)
- @brief Re-authenticate login-capable providers currently in cached error state.
- @details Selects cached `result=FAIL` login-capable providers via `_select_login_error_providers(...)`. An empty selection prints one informational message and returns with exit status 0 (REQ-174). Each selected provider executes its login flow sequentially in registry order (REQ-172); `SystemExit` raised by a failed flow and any flow exception are captured per provider so remaining providers still execute. When at least one flow fails, one `ClickException` forces a non-zero exit after all flows complete (REQ-175).
- @return {None} Function return value.
- @throws {click.ClickException} When at least one executed login flow fails.
- @satisfies REQ-172
- @satisfies REQ-174
- @satisfies REQ-175

### fn `def _resolve_extension_target_dir() -> Path` `priv` (L5426-5447)
- @brief Resolve the GNOME Shell extension installation target directory.
- @details Returns `Path(AIBAR_EXT_TARGET_DIR)` when that environment override is set to a non-blank value, otherwise returns the module-level canonical target `~/.local/share/gnome-shell/extensions/aibar@aibar.panel` read at call time so per-test monkeypatching of `_EXT_TARGET_DIR` stays effective. The override lets isolated executions (unit-test suites, CI jobs) guarantee that no install/update/remove operation can mutate the developer's real extension directory (REQ-026, REQ-081).
- @return {Path} Absolute extension target directory candidate.
- @note Complexity O(1) time; O(1) space.
- @see _validate_extension_metadata
- @satisfies REQ-026
- @satisfies REQ-081

### fn `def _validate_extension_metadata(metadata_path: Path) -> str | None` `priv` (L5448-5488)
- @brief Validate one GNOME Shell extension `metadata.json` document.
- @details Decodes `metadata_path` as UTF-8 JSON and enforces the GNOME Shell load contract: the root node MUST be a JSON object, `uuid` MUST be a non-empty string, and `shell-version` MUST be a non-empty array of non-empty strings. Every failure mode (missing file, unreadable file, invalid JSON, contract violation) returns one deterministic diagnostic instead of raising, so `gnome_install` can abort before `os.makedirs`, `shutil.copy2`, `gnome-extensions disable`, or `gnome-extensions enable` execute. This prevents a source tree with placeholder metadata (`{}`) from overwriting a valid installed extension and making it unloadable (REQ-027, REQ-029).
- @param metadata_path {Path} Candidate extension metadata file path.
- @return {str | None} Failure diagnostic text; None when the document is loadable by GNOME Shell.
- @note Complexity O(B) time and O(B) space over document bytes B.
- @see _resolve_extension_target_dir
- @satisfies REQ-027
- @satisfies REQ-030

### fn `def _resolve_extension_source_dir() -> Path` `priv` (L5489-5501)
- @brief Resolve GNOME extension source directory from within the `aibar` package.
- @details Uses `Path(__file__).resolve().parent` to locate the `aibar` package directory, then appends `gnome-extension/<UUID>/`. Works in development (editable install), wheel-installed, and `uv tool install` layouts because the extension directory resides inside the `aibar` Python package subtree.
- @return {Path} Absolute path to the extension source directory.
- @satisfies REQ-025, REQ-083

### fn `def _read_extension_state_token(info_stdout: str) -> str | None` `priv` (L5502-5520)
- @brief Extract the uppercase state token from `gnome-extensions info` output.
- @details Scans the decoded stdout lines of one `gnome-extensions info <uuid>` probe for the first `State:` label and returns its uppercase normalized value (for example `ACTIVE`, `INACTIVE`, `ERROR`); returns None when no `State:` line exists. Complexity O(L) over stdout lines L; space O(1).
- @param info_stdout {str} Decoded stdout of one `gnome-extensions info` probe.
- @return {str | None} Uppercase state token, or None when the label is absent.
- @satisfies REQ-032

### fn `def _wait_for_extension_state_inactive(` `priv` (L5521-5522)

### fn `def gnome_install() -> None` (L5581-5729)
- @brief Install or update the AIBar GNOME Shell extension to the user's local extensions directory.
- @details Resolves extension source from the installed package path, validates source directory contains `metadata.json` and is non-empty, validates the metadata document against the GNOME Shell load contract (`uuid`, `shell-version`) before any target mutation, then executes one of two flows: install flow (`target` absent) creates target and copies files before enabling extension; update flow (`target` present) disables extension, waits for the asynchronous Shell-side disable transition to settle before copying files, then enables extension. The target directory resolves through `_resolve_extension_target_dir`, so an `AIBAR_EXT_TARGET_DIR` override keeps isolated executions away from the real user extension directory. Update flow masks non-zero disable outcomes caused by missing extension and continues. Produces colored Click-styled terminal output for all status messages.
- @return {None} Function return value.
- @throws {SystemExit} Exits with code 1 on prerequisite validation failure.
- @see _validate_extension_metadata
- @satisfies PRJ-008, REQ-025, REQ-026, REQ-027, REQ-028, REQ-029, REQ-030, REQ-032, REQ-099

### fn `def gnome_uninstall() -> None` (L5739-5811)
- @brief Remove the AIBar GNOME Shell extension from the user's local extensions directory.
- @details Disables the extension via `gnome-extensions disable`, then removes the entire extension directory resolved by `_resolve_extension_target_dir` (canonical `~/.local/share/gnome-shell/extensions/aibar@aibar.panel/`, overridable through `AIBAR_EXT_TARGET_DIR`). Exits with code 1 if the extension directory does not exist. Produces colored Click-styled terminal output for all status messages.
- @return {None} Function return value.
- @throws {SystemExit} Exits with code 1 when extension directory does not exist.
- @satisfies REQ-028, REQ-080, REQ-081, REQ-082

## Symbol Index
|Symbol|Kind|Vis|Lines|Sig|
|---|---|---|---|---|
|`RetrievalPipelineOutput`|class|pub|285-314|class RetrievalPipelineOutput|
|`StartupReleaseCheckResponse`|class|pub|316-340|class StartupReleaseCheckResponse|
|`_startup_idle_state_path`|fn|priv|349-358|def _startup_idle_state_path() -> Path|
|`_startup_human_timestamp`|fn|priv|359-371|def _startup_human_timestamp(epoch_seconds: int) -> str|
|`_startup_parse_int`|fn|priv|372-389|def _startup_parse_int(value: object, default: int = 0) -...|
|`_load_startup_idle_state`|fn|priv|390-409|def _load_startup_idle_state() -> dict[str, object] | None|
|`_startup_idle_epochs`|fn|priv|410-431|def _startup_idle_epochs(state: dict[str, object] | None)...|
|`_save_startup_idle_state`|fn|priv|432-462|def _save_startup_idle_state(last_success_epoch: int, idl...|
|`_cleanup_startup_idle_state_artifacts`|fn|priv|463-488|def _cleanup_startup_idle_state_artifacts() -> int|
|`_emit_startup_preflight_message`|fn|priv|489-490|def _emit_startup_preflight_message(|
|`_parse_retry_after_header`|fn|priv|506-530|def _parse_retry_after_header(retry_after_raw: str | None...|
|`_normalize_release_version`|fn|priv|531-547|def _normalize_release_version(raw_version: object) -> st...|
|`_normalize_github_release_tag`|fn|priv|548-565|def _normalize_github_release_tag(raw_tag: object) -> str...|
|`_fetch_startup_latest_release`|fn|priv|566-629|def _fetch_startup_latest_release() -> StartupReleaseChec...|
|`_fetch_github_latest_release`|fn|priv|630-700|def _fetch_github_latest_release() -> StartupReleaseCheck...|
|`_parse_version_triplet`|fn|priv|701-719|def _parse_version_triplet(version_text: str) -> tuple[in...|
|`_is_newer_release`|fn|priv|720-736|def _is_newer_release(installed_version: str, latest_vers...|
|`_run_startup_update_preflight`|fn|priv|737-823|def _run_startup_update_preflight() -> None|
|`_startup_force_ignore_idle_from_args`|fn|priv|824-844|def _startup_force_ignore_idle_from_args(args: Sequence[s...|
|`_github_upgrade_requested_from_args`|fn|priv|845-863|def _github_upgrade_requested_from_args(args: Sequence[st...|
|`_upgrade_force_requested_from_args`|fn|priv|864-882|def _upgrade_force_requested_from_args(args: Sequence[str...|
|`_insert_upgrade_force_options`|fn|priv|883-906|def _insert_upgrade_force_options(command: list[str]) -> ...|
|`_resolve_github_upgrade_lifecycle_command`|fn|priv|907-944|def _resolve_github_upgrade_lifecycle_command() -> list[s...|
|`_resolve_upgrade_lifecycle_command`|fn|priv|945-980|def _resolve_upgrade_lifecycle_command() -> list[str] | None|
|`_resolve_lifecycle_subprocess_env`|fn|priv|981-1009|def _resolve_lifecycle_subprocess_env() -> dict[str, str]|
|`_execute_lifecycle_subprocess`|fn|priv|1010-1042|def _execute_lifecycle_subprocess(command: list[str]) -> int|
|`_resolve_installed_aibar_executable`|fn|priv|1043-1064|def _resolve_installed_aibar_executable() -> str | None|
|`_run_post_upgrade_gnome_install`|fn|priv|1065-1093|def _run_post_upgrade_gnome_install() -> int|
|`_is_linux_runtime`|fn|priv|1094-1106|def _is_linux_runtime() -> bool|
|`_emit_non_linux_lifecycle_guidance`|fn|priv|1107-1133|def _emit_non_linux_lifecycle_guidance(option_name: str, ...|
|`_handle_upgrade_option`|fn|priv|1134-1135|def _handle_upgrade_option(|
|`_handle_uninstall_option`|fn|priv|1185-1186|def _handle_uninstall_option(|
|`_format_release_report_value`|fn|priv|1219-1221|def _format_release_report_value(|
|`_format_version_report_line`|fn|priv|1251-1266|def _format_version_report_line(label: str, value: str) -...|
|`_emit_version_option_release_report`|fn|priv|1267-1315|def _emit_version_option_release_report() -> None|
|`_handle_version_option`|fn|priv|1316-1317|def _handle_version_option(|
|`_update_runtime_logging_flags`|fn|priv|1338-1341|def _update_runtime_logging_flags(|
|`_handle_enable_log_option`|fn|priv|1371-1372|def _handle_enable_log_option(|
|`_handle_disable_log_option`|fn|priv|1392-1393|def _handle_disable_log_option(|
|`_handle_enable_debug_option`|fn|priv|1413-1414|def _handle_enable_debug_option(|
|`_handle_disable_debug_option`|fn|priv|1434-1435|def _handle_disable_debug_option(|
|`_handle_configuration_print_option`|fn|priv|1455-1456|def _handle_configuration_print_option(|
|`_handle_configuration_info_option`|fn|priv|1476-1477|def _handle_configuration_info_option(|
|`_handle_configuration_print_raw_option`|fn|priv|1497-1498|def _handle_configuration_print_raw_option(|
|`_handle_configuration_get_option`|fn|priv|1517-1518|def _handle_configuration_get_option(|
|`_handle_configuration_set_option`|fn|priv|1535-1538|def _handle_configuration_set_option(|
|`_handle_configuration_unset_option`|fn|priv|1557-1558|def _handle_configuration_unset_option(|
|`StartupPreflightGroup`|class|pub|1576-1671|class StartupPreflightGroup(click.Group)|
|`StartupPreflightGroup.format_epilog`|fn|pub|1586-1589|def format_epilog(|
|`StartupPreflightGroup.main`|fn|pub|1606-1613|def main(|
|`_normalize_utc`|fn|priv|1672-1684|def _normalize_utc(value: datetime) -> datetime|
|`_format_local_datetime`|fn|priv|1685-1697|def _format_local_datetime(value: datetime) -> str|
|`_epoch_to_utc_datetime`|fn|priv|1698-1706|def _epoch_to_utc_datetime(epoch_seconds: int) -> datetime|
|`_build_freshness_line`|fn|priv|1707-1709|def _build_freshness_line(|
|`_next_utc_month_boundary`|fn|priv|1734-1763|def _next_utc_month_boundary(reference_time: datetime | N...|
|`_apply_api_call_delay`|fn|priv|1764-1793|def _apply_api_call_delay(throttle_state: dict[str, float...|
|`_coerce_retry_after_seconds`|fn|priv|1794-1825|def _coerce_retry_after_seconds(value: object) -> int | None|
|`_extract_retry_after_seconds`|fn|priv|1826-1846|def _extract_retry_after_seconds(result: ProviderResult) ...|
|`_classify_provider_failure_log_category`|fn|priv|1847-1868|def _classify_provider_failure_log_category(result: Provi...|
|`_append_provider_failure_runtime_log`|fn|priv|1869-1906|def _append_provider_failure_runtime_log(result: Provider...|
|`_extract_retry_after_for_failure_log`|fn|priv|1907-1938|def _extract_retry_after_for_failure_log(result: Provider...|
|`_retry_after_probe_payload`|fn|priv|1939-1962|def _retry_after_probe_payload(raw_payload: dict[str, obj...|
|`_is_http_429_result`|fn|priv|1963-1973|def _is_http_429_result(result: ProviderResult) -> bool|
|`_serialize_results_payload`|fn|priv|1974-1975|def _serialize_results_payload(|
|`_empty_cache_document`|fn|priv|1992-2006|def _empty_cache_document() -> dict[str, object]|
|`_normalize_cache_document`|fn|priv|2007-2008|def _normalize_cache_document(|
|`_cache_payload_section`|fn|priv|2031-2043|def _cache_payload_section(cache_document: dict[str, obje...|
|`_cache_status_section`|fn|priv|2044-2056|def _cache_status_section(cache_document: dict[str, objec...|
|`_serialize_attempt_status`|fn|priv|2057-2077|def _serialize_attempt_status(result: ProviderResult) -> ...|
|`_record_attempt_status`|fn|priv|2078-2080|def _record_attempt_status(|
|`_get_window_attempt_status`|fn|priv|2100-2103|def _get_window_attempt_status(|
|`_overlay_cached_failure_status`|fn|priv|2123-2127|def _overlay_cached_failure_status(|
|`_filter_cached_payload`|fn|priv|2178-2181|def _filter_cached_payload(|
|`_filter_idle_time_by_provider`|fn|priv|2237-2240|def _filter_idle_time_by_provider(|
|`_enabled_provider_keys`|fn|priv|2273-2292|def _enabled_provider_keys(runtime_config: RuntimeConfig)...|
|`_serialize_enabled_providers`|fn|priv|2293-2294|def _serialize_enabled_providers(|
|`_serialize_idle_time_state`|fn|priv|2310-2311|def _serialize_idle_time_state(|
|`_serialize_freshness_state`|fn|priv|2326-2327|def _serialize_freshness_state(|
|`_fixed_effective_window`|fn|priv|2351-2365|def _fixed_effective_window(provider_name: ProviderName) ...|
|`_serialize_extension_window_labels`|fn|priv|2366-2367|def _serialize_extension_window_labels(|
|`_project_cached_window`|fn|priv|2390-2393|def _project_cached_window(|
|`_load_cached_results`|fn|priv|2446-2450|def _load_cached_results(|
|`_update_idle_time_after_refresh`|fn|priv|2494-2496|def _update_idle_time_after_refresh(|
|`_project_next_reset`|fn|priv|2575-2606|def _project_next_reset(resets_at_str: str, window: Windo...|
|`_apply_reset_projection`|fn|priv|2607-2641|def _apply_reset_projection(result: ProviderResult) -> Pr...|
|`get_providers`|fn|pub|2642-2659|def get_providers() -> dict[ProviderName, BaseProvider]|
|`parse_window`|fn|pub|2660-2679|def parse_window(window: str) -> WindowPeriod|
|`parse_provider`|fn|pub|2680-2696|def parse_provider(provider: str) -> ProviderName | None|
|`_provider_result_debug_summary`|fn|priv|2697-2722|def _provider_result_debug_summary(result: ProviderResult...|
|`_extract_error_json_payload_for_debug_log`|fn|priv|2723-2744|def _extract_error_json_payload_for_debug_log(result: Pro...|
|`_append_provider_debug_runtime_log`|fn|priv|2745-2770|def _append_provider_debug_runtime_log(result: ProviderRe...|
|`_fetch_result`|fn|priv|2771-2774|def _fetch_result(|
|`_refresh_and_persist_cache_payload`|fn|priv|2824-2828|def _refresh_and_persist_cache_payload(|
|`retrieve_results_via_cache_pipeline`|fn|pub|2906-2911|def retrieve_results_via_cache_pipeline(|
|`_build_cached_dual_window_results`|fn|priv|3100-3103|def _build_cached_dual_window_results(|
|`main`|fn|pub|3301-3311|def main(ctx: click.Context) -> None|
|`show`|fn|pub|3344-3543|def show(provider: str, window: str, output_json: bool, f...|
|`_provider_display_name`|fn|priv|3558-3574|def _provider_display_name(provider_name: ProviderName) -...|
|`_provider_panel_sort_key`|fn|priv|3575-3590|def _provider_panel_sort_key(provider_name: ProviderName)...|
|`_ordered_rendered_panels`|fn|priv|3591-3592|def _ordered_rendered_panels(|
|`_provider_panel_color_code`|fn|priv|3608-3617|def _provider_panel_color_code(provider_name: ProviderNam...|
|`_provider_supports_api_counters`|fn|priv|3618-3633|def _provider_supports_api_counters(provider_name: Provid...|
|`_should_render_cli_progress_bar`|fn|priv|3634-3658|def _should_render_cli_progress_bar(provider_name: Provid...|
|`_build_cli_usage_line`|fn|priv|3659-3660|def _build_cli_usage_line(|
|`_strip_ansi_sequences`|fn|priv|3684-3695|def _strip_ansi_sequences(value: str) -> str|
|`_visible_text_length`|fn|priv|3696-3707|def _visible_text_length(value: str) -> int|
|`_ansi_ljust`|fn|priv|3708-3720|def _ansi_ljust(value: str, width: int) -> str|
|`_ansi_rjust`|fn|priv|3721-3733|def _ansi_rjust(value: str, width: int) -> str|
|`_is_right_aligned_panel_line`|fn|priv|3734-3746|def _is_right_aligned_panel_line(value: str) -> bool|
|`_format_bright_white_bold`|fn|priv|3747-3759|def _format_bright_white_bold(value: str) -> str|
|`_wrap_panel_lines`|fn|priv|3760-3784|def _wrap_panel_lines(body_lines: list[str], wrap_width: ...|
|`_panel_content_width`|fn|priv|3785-3804|def _panel_content_width(title: str, body_lines: list[str...|
|`_resolve_shared_panel_content_width`|fn|priv|3805-3806|def _resolve_shared_panel_content_width(|
|`_emit_provider_panel`|fn|priv|3824-3828|def _emit_provider_panel(|
|`_format_http_status_retry_line`|fn|priv|3878-3880|def _format_http_status_retry_line(|
|`_build_fail_panel_lines`|fn|priv|3902-3905|def _build_fail_panel_lines(|
|`_extract_copilot_extra_premium_cost`|fn|priv|3926-3986|def _extract_copilot_extra_premium_cost(result: ProviderR...|
|`_build_copilot_extra_premium_cost_line`|fn|priv|3987-4002|def _build_copilot_extra_premium_cost_line(result: Provid...|
|`_coerce_zai_quota_reset_at`|fn|priv|4003-4038|def _coerce_zai_quota_reset_at(quota: dict[str, object]) ...|
|`_build_zai_quota_lines`|fn|priv|4039-4085|def _build_zai_quota_lines(result: ProviderResult) -> lis...|
|`_build_agy_quota_lines`|fn|priv|4086-4133|def _build_agy_quota_lines(result: ProviderResult) -> lis...|
|`_build_deepseek_balance_lines`|fn|priv|4134-4210|def _build_deepseek_balance_lines(result: ProviderResult)...|
|`_build_result_panel`|fn|priv|4211-4215|def _build_result_panel(|
|`_format_billing_service_descriptions`|fn|priv|4518-4545|def _format_billing_service_descriptions(services: list[o...|
|`_build_dual_window_section`|fn|priv|4546-4548|def _build_dual_window_section(|
|`_build_dual_window_panel`|fn|priv|4564-4568|def _build_dual_window_panel(|
|`_print_result`|fn|priv|4674-4698|def _print_result(name: ProviderName, result, label: str ...|
|`_format_reset_duration`|fn|priv|4699-4714|def _format_reset_duration(seconds: float) -> str|
|`_progress_bar_layout`|fn|priv|4715-4747|def _progress_bar_layout(percent: float, width: int) -> t...|
|`_progress_bar`|fn|priv|4748-4772|def _progress_bar(percent: float, provider_name: Provider...|
|`doctor`|fn|pub|4777-4832|def doctor() -> None|
|`env`|fn|pub|4837-4845|def env() -> None|
|`_expand_user_home_path`|fn|priv|4846-4858|def _expand_user_home_path(raw_path: str) -> str|
|`setup`|fn|pub|4863-5062|def setup() -> None|
|`login`|fn|pub|5262-5290|def login(provider: str | None) -> None|
|`_login_copilot`|fn|priv|5291-5318|def _login_copilot() -> None|
|`_login_geminiai`|fn|priv|5319-5343|def _login_geminiai() -> None|
|`_select_login_error_providers`|fn|priv|5350-5379|def _select_login_error_providers() -> list[ProviderName]|
|`_login_error_state_providers`|fn|priv|5380-5425|def _login_error_state_providers() -> None|
|`_resolve_extension_target_dir`|fn|priv|5426-5447|def _resolve_extension_target_dir() -> Path|
|`_validate_extension_metadata`|fn|priv|5448-5488|def _validate_extension_metadata(metadata_path: Path) -> ...|
|`_resolve_extension_source_dir`|fn|priv|5489-5501|def _resolve_extension_source_dir() -> Path|
|`_read_extension_state_token`|fn|priv|5502-5520|def _read_extension_state_token(info_stdout: str) -> str ...|
|`_wait_for_extension_state_inactive`|fn|priv|5521-5522|def _wait_for_extension_state_inactive(|
|`gnome_install`|fn|pub|5581-5729|def gnome_install() -> None|
|`gnome_uninstall`|fn|pub|5739-5811|def gnome_uninstall() -> None|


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
### class `class RuntimeConfig(BaseModel)` : BaseModel (L50-113)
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

### class `class IdleTimeState(BaseModel)` : BaseModel (L114-128)
- @brief Define persisted idle-time entry for one provider.
- @details Stores provider-local last-success and idle-until timestamps in epoch-seconds and local-timezone ISO-8601 formats. Serialized as one value under provider key in `~/.cache/aibar/idle-time.json`.
- @satisfies CTN-009

### class `class LockAcquisitionTimeoutError(RuntimeError)` : RuntimeError (L129-138)
- @brief Define lock-acquisition timeout error for cache-file synchronization.
- @details Raised when lock-file acquisition for `cache.json` or `idle-time.json` remains blocked beyond the configured timeout window.
- @satisfies REQ-066

### fn `def _ensure_app_config_dir() -> None` `priv` (L139-148)
- @brief Ensure AIBar configuration directory exists before file persistence.
- @details Creates `~/.config/aibar` recursively when missing. This function is called by env-file and runtime-config persistence helpers.
- @return {None} Function return value.

### fn `def _ensure_app_cache_dir() -> None` `priv` (L149-158)
- @brief Ensure AIBar cache directory exists before cache and idle-time persistence.
- @details Creates `~/.cache/aibar` recursively when missing. This function is called by CLI cache and idle-time persistence helpers.
- @return {None} Function return value.

### fn `def _runtime_log_path() -> Path` `priv` (L159-169)
- @brief Resolve runtime execution log file path.
- @details Produces deterministic path `~/.cache/aibar/aibar.log` under user cache directory for append-only execution logging.
- @return {Path} Absolute runtime log file path.
- @satisfies REQ-111

### fn `def _runtime_log_flags() -> tuple[bool, bool]` `priv` (L170-186)
- @brief Resolve persisted runtime log and debug flags.
- @details Loads runtime configuration and extracts `log_enabled` and `debug_enabled`; invalid or unreadable config yields `(False, False)`.
- @return {tuple[bool, bool]} Tuple `(log_enabled, debug_enabled)`.
- @satisfies REQ-107
- @satisfies REQ-109
- @satisfies REQ-110

### fn `def append_runtime_log_line(message: str, debug_only: bool = False) -> None` (L187-212)
- @brief Append one timestamped runtime log line.
- @details Writes `<timestamp> <message>` rows in append mode to `~/.cache/aibar/aibar.log` when `log_enabled` is true. Debug-only rows are emitted only when both `log_enabled` and `debug_enabled` are true.
- @param message {str} Runtime log message payload without trailing newline.
- @param debug_only {bool} True to gate emission on debug flag.
- @return {None} Function return value.
- @satisfies REQ-111
- @satisfies REQ-114

### fn `def append_runtime_log_separator() -> None` (L213-231)
- @brief Append one trailing empty line to runtime log.
- @details Emits one blank separator row in append mode when `log_enabled` is true to delimit consecutive execution blocks.
- @return {None} Function return value.
- @satisfies REQ-113

### fn `def _lock_file_path(target_path: Path) -> Path` `priv` (L232-243)
- @brief Resolve lock-file path for one cache artifact.
- @details Produces deterministic lock-file names under `~/.cache/aibar/` using `<filename>.lock` to coordinate cross-process read/write exclusion.
- @param target_path {Path} Cache file path guarded by lock.
- @return {Path} Absolute lock-file path.
- @satisfies REQ-066

### fn `def _blocking_file_lock(target_path: Path)` `priv` `@contextmanager` (L245-293)
- @brief Acquire and release blocking lock-file for cache artifact I/O.
- @details Uses atomic `O_CREAT|O_EXCL` lock-file creation. When lock-file already exists, polls every `250ms` until lock release, then acquires lock. Raises timeout error after `5s` blocked wait and appends timeout diagnostics to runtime log when logging is enabled. Always removes owned lock-file during exit.
- @param target_path {Path} Cache artifact path protected by this lock.
- @return {Iterator[None]} Context manager yielding while lock is held.
- @throws {LockAcquisitionTimeoutError} When lock remains blocked beyond timeout.
- @satisfies REQ-066
- @satisfies REQ-112

### fn `def _sanitize_cache_payload(payload: dict[str, Any]) -> dict[str, Any]` `priv` (L294-328)
- @brief Redact sensitive keys from cache payload before disk persistence.
- @details Recursively traverses dictionaries/lists and replaces values for case-insensitive key matches in `{token,key,secret,password,authorization}` with deterministic placeholder string `[REDACTED]`.
- @param payload {dict[str, Any]} Cache document containing `payload` and `status` sections.
- @return {dict[str, Any]} Sanitized deep-copy structure safe for persistence.
- @satisfies DES-004

### fn `def clean(value: Any) -> Any` (L306-325)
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

### fn `def load_runtime_config() -> RuntimeConfig` (L329-345)
- @brief Load runtime refresh configuration from disk with schema validation.
- @details Reads `~/.config/aibar/config.json`, validates fields against `RuntimeConfig`, and returns defaults when file is missing or invalid.
- @return {RuntimeConfig} Validated runtime configuration payload.
- @satisfies CTN-008

### fn `def _fsync_directory(directory: Path) -> None` `priv` (L346-369)
- @brief Flush directory metadata entries to persistent storage.
- @details Opens the directory read-only (adding `O_DIRECTORY` when the platform exposes it) and calls `os.fsync` so a preceding `os.replace` survives a crash. Platforms rejecting directory fsync are tolerated because the file-level flush already completed.
- @param directory {Path} Directory whose entries must be durable.
- @return {None} Function return value.
- @satisfies REQ-212

### fn `def write_json_document_atomic(target_path: Path, document: dict[str, Any]) -> None` (L370-414)
- @brief Persist a JSON document atomically with durability safeguards.
- @details Serializes `document` as pretty-printed UTF-8 JSON into a temporary file created in the target directory, flushes and fsyncs it, copies the mode of an existing target (or applies `0o600` for a new file), atomically replaces the target, and fsyncs the directory. A failure removes the temporary file so the previous target content survives unchanged.
- @param target_path {Path} JSON document destination path.
- @param document {dict[str, Any]} JSON-serializable mapping to persist.
- @return {None} Function return value.
- @throws {OSError} Propagates filesystem failures after cleanup.
- @satisfies REQ-212
- @satisfies REQ-213
- @satisfies REQ-214

### fn `def save_runtime_config(runtime_config: RuntimeConfig) -> None` (L415-432)
- @brief Persist runtime refresh configuration to disk.
- @details Serializes `RuntimeConfig` to `~/.config/aibar/config.json` as stable pretty-printed JSON (`indent=2`) through the shared atomic JSON writer so partial writes can never corrupt the persisted configuration.
- @param runtime_config {RuntimeConfig} Validated runtime configuration model.
- @return {None} Function return value.
- @satisfies CTN-008
- @satisfies CTN-017
- @satisfies REQ-212

### fn `def resolve_enabled_providers(` (L433-434)

### fn `def load_cli_cache() -> dict[str, Any] | None` (L457-483)
- @brief Resolve normalized provider-enable flags from runtime configuration.
- @brief Load CLI cache payload from disk.
- @details Produces a provider-keyed boolean map for all `ProviderName`
values. Missing `enabled_providers` keys normalize to `True` to preserve
backward compatibility with pre-flag config documents. Time complexity
O(P). Space complexity O(P), where P is provider count.
- @details Reads `~/.cache/aibar/cache.json` and returns parsed object only when payload root is a JSON object with canonical cache sections.
- @param runtime_config {RuntimeConfig | None} Optional preloaded runtime configuration.
- @return {dict[str, bool]} Provider-keyed enabled-state mapping for all providers.
- @return {dict[str, Any] | None} Parsed cache payload or None if unavailable.
- @satisfies CTN-017
- @satisfies REQ-123
- @satisfies REQ-124
- @satisfies REQ-126
- @satisfies CTN-004
- @satisfies REQ-047
- @satisfies REQ-066
- @satisfies REQ-112

### fn `def resolve_currency_symbol(raw: dict[str, Any] | None, provider_name: str) -> str` (L484-515)
- @brief Resolve currency symbol for a provider result from API response or config.
- @details Extraction priority: 1. `raw["currency"]` field: if a recognized symbol (`$`, `£`, `€`) → use directly; if an ISO-4217 code (`USD`, `GBP`, `EUR`) → map to symbol. 2. `RuntimeConfig.currency_symbols[provider_name]` configured default. 3. `DEFAULT_CURRENCY_SYMBOL` (`"$"`) as final fallback.
- @param raw {dict[str, Any] | None} Raw API response dict from the provider fetch call, or None.
- @param provider_name {str} Provider name string key (e.g. `"codex"`, `"openai"`).
- @return {str} Resolved currency symbol; always a member of `VALID_CURRENCY_SYMBOLS`.
- @satisfies REQ-050

### fn `def save_cli_cache(payload: dict[str, Any]) -> None` (L516-542)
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

### fn `def build_idle_time_state(` (L543-544)

### fn `def load_idle_time() -> dict[str, IdleTimeState]` (L578-608)
- @brief Build provider-local idle-time entry from UTC-compatible datetimes.
- @brief Load provider-keyed idle-time state from disk.
- @details Normalizes timestamps to UTC for epoch conversion, then emits
human-readable ISO-8601 values in runtime local timezone for deterministic
parity with CLI/GNOME freshness rendering.
- @details Reads `~/.cache/aibar/idle-time.json` and validates each provider value as `IdleTimeState`. Invalid provider entries are ignored. Missing or unreadable payloads return an empty map.
- @param last_success_at {datetime} Last successful refresh timestamp.
- @param idle_until {datetime} Timestamp until provider refresh remains gated.
- @return {IdleTimeState} Normalized provider idle-time entry.
- @return {dict[str, IdleTimeState]} Provider-keyed idle-time state map.
- @satisfies CTN-009
- @satisfies CTN-009
- @satisfies REQ-066

### fn `def save_idle_time(` (L609-610)

### fn `def remove_idle_time_file() -> None` (L645-660)
- @brief Persist provider-keyed idle-time state map.
- @brief Remove persisted idle-time state file if present.
- @details Validates each provider entry, serializes canonical epoch and
ISO-8601 fields, and writes `~/.cache/aibar/idle-time.json` in pretty-printed JSON.
Invalid map entries are skipped.
- @details Deletes `~/.cache/aibar/idle-time.json` to force immediate refresh behavior on subsequent `show` execution.
- @param idle_time_by_provider {dict[str, IdleTimeState]} Provider-keyed idle-time map.
- @return {dict[str, IdleTimeState]} Persisted provider-keyed idle-time map.
- @return {None} Function return value.
- @satisfies CTN-009
- @satisfies REQ-066
- @satisfies REQ-039
- @satisfies REQ-066

### fn `def get_api_call_timeout_seconds() -> float` (L661-677)
- @brief Resolve HTTP response timeout in seconds from runtime configuration.
- @details Reads `api_call_timeout_milliseconds` from `RuntimeConfig` and converts to seconds. Returns `DEFAULT_API_CALL_TIMEOUT_MILLISECONDS / 1000.0` when configuration is missing or invalid.
- @return {float} HTTP response timeout in seconds (>= 0.001).
- @satisfies REQ-095
- @satisfies CTN-003

### fn `def load_env_file() -> dict[str, str]` (L678-696)
- @brief Execute load env file.
- @details Applies load env file logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
- @return {dict[str, str]} Function return value.

### fn `def write_env_file(updates: dict[str, str]) -> None` (L697-736)
- @brief Execute write env file.
- @details Applies write env file logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
- @param updates {dict[str, str]} Input parameter `updates`.
- @return {None} Function return value.

### class `class Config` (L737-936)
- @brief Define config component.
- @details Encapsulates config state and operations for AIBar runtime flows with deterministic behavior and explicit interfaces.
- fn `def get_token(self, provider: ProviderName) -> str | None` (L805-839)
  - @brief Define config component.
  - @brief Execute get token.
  - @details Encapsulates config state and operations for AIBar runtime flows with deterministic behavior and explicit interfaces.
  - @details Applies get token logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
  - @param provider {ProviderName} Input parameter `provider`.
  - @return {str | None} Function return value.
- fn `def is_provider_configured(self, provider: ProviderName) -> bool` (L840-875)
  - @brief Execute is provider configured.
  - @details Applies is provider configured logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
  - @param provider {ProviderName} Input parameter `provider`.
  - @return {bool} Function return value.
- fn `def get_provider_status(self, provider: ProviderName) -> dict[str, Any]` (L876-900)
  - @brief Execute get provider status.
  - @details Applies get provider status logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
  - @param provider {ProviderName} Input parameter `provider`.
  - @return {dict[str, Any]} Function return value.
- fn `def get_all_provider_status(self) -> list[dict[str, Any]]` (L901-908)
  - @brief Execute get all provider status.
  - @details Applies get all provider status logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
  - @return {list[dict[str, Any]]} Function return value.
- fn `def _get_token_preview(self, provider: ProviderName) -> str | None` `priv` (L909-920)
  - @brief Execute get token preview.
  - @details Applies get token preview logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
  - @param provider {ProviderName} Input parameter `provider`.
  - @return {str | None} Function return value.

### fn `def get_env_var_help(self) -> str` (L921-945)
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
|`RuntimeConfig`|class|pub|50-113|class RuntimeConfig(BaseModel)|
|`IdleTimeState`|class|pub|114-128|class IdleTimeState(BaseModel)|
|`LockAcquisitionTimeoutError`|class|pub|129-138|class LockAcquisitionTimeoutError(RuntimeError)|
|`_ensure_app_config_dir`|fn|priv|139-148|def _ensure_app_config_dir() -> None|
|`_ensure_app_cache_dir`|fn|priv|149-158|def _ensure_app_cache_dir() -> None|
|`_runtime_log_path`|fn|priv|159-169|def _runtime_log_path() -> Path|
|`_runtime_log_flags`|fn|priv|170-186|def _runtime_log_flags() -> tuple[bool, bool]|
|`append_runtime_log_line`|fn|pub|187-212|def append_runtime_log_line(message: str, debug_only: boo...|
|`append_runtime_log_separator`|fn|pub|213-231|def append_runtime_log_separator() -> None|
|`_lock_file_path`|fn|priv|232-243|def _lock_file_path(target_path: Path) -> Path|
|`_blocking_file_lock`|fn|priv|245-293|def _blocking_file_lock(target_path: Path)|
|`_sanitize_cache_payload`|fn|priv|294-328|def _sanitize_cache_payload(payload: dict[str, Any]) -> d...|
|`clean`|fn|pub|306-325|def clean(value: Any) -> Any|
|`load_runtime_config`|fn|pub|329-345|def load_runtime_config() -> RuntimeConfig|
|`_fsync_directory`|fn|priv|346-369|def _fsync_directory(directory: Path) -> None|
|`write_json_document_atomic`|fn|pub|370-414|def write_json_document_atomic(target_path: Path, documen...|
|`save_runtime_config`|fn|pub|415-432|def save_runtime_config(runtime_config: RuntimeConfig) ->...|
|`resolve_enabled_providers`|fn|pub|433-434|def resolve_enabled_providers(|
|`load_cli_cache`|fn|pub|457-483|def load_cli_cache() -> dict[str, Any] | None|
|`resolve_currency_symbol`|fn|pub|484-515|def resolve_currency_symbol(raw: dict[str, Any] | None, p...|
|`save_cli_cache`|fn|pub|516-542|def save_cli_cache(payload: dict[str, Any]) -> None|
|`build_idle_time_state`|fn|pub|543-544|def build_idle_time_state(|
|`load_idle_time`|fn|pub|578-608|def load_idle_time() -> dict[str, IdleTimeState]|
|`save_idle_time`|fn|pub|609-610|def save_idle_time(|
|`remove_idle_time_file`|fn|pub|645-660|def remove_idle_time_file() -> None|
|`get_api_call_timeout_seconds`|fn|pub|661-677|def get_api_call_timeout_seconds() -> float|
|`load_env_file`|fn|pub|678-696|def load_env_file() -> dict[str, str]|
|`write_env_file`|fn|pub|697-736|def write_env_file(updates: dict[str, str]) -> None|
|`Config`|class|pub|737-936|class Config|
|`Config.get_token`|fn|pub|805-839|def get_token(self, provider: ProviderName) -> str | None|
|`Config.is_provider_configured`|fn|pub|840-875|def is_provider_configured(self, provider: ProviderName) ...|
|`Config.get_provider_status`|fn|pub|876-900|def get_provider_status(self, provider: ProviderName) -> ...|
|`Config.get_all_provider_status`|fn|pub|901-908|def get_all_provider_status(self) -> list[dict[str, Any]]|
|`Config._get_token_preview`|fn|priv|909-920|def _get_token_preview(self, provider: ProviderName) -> s...|
|`get_env_var_help`|fn|pub|921-945|def get_env_var_help(self) -> str|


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
### class `class ConfigCliError(Exception)` : Exception (L52-63)
- @brief Report one user-facing configuration CLI failure.
- @details Carries a deterministic English diagnostic that callers route to stderr before exiting with status 1. Invalid paths, invalid values, invalid documents, and persistence failures all use this single error type.
- @satisfies REQ-202
- @satisfies REQ-217

### class `class ConfigParamKind(str, Enum)` : str, Enum (L64-81)
- @brief Enumerate the schema value kinds supported by the configuration CLI.
- @details `MAP` denotes a dynamic `Map[String, Value]` parameter; `SELECTION` denotes one value drawn from a closed domain; the remaining members denote primitive scalar parameters.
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

### class `class ConfigNodeKind(str, Enum)` : str, Enum (L82-93)
- @brief Enumerate configuration tree node kinds.
- @details Only `SECTION` nodes carry a `[Path: ...]` badge; `PARAMETER` nodes carry a value or schema heading.
- @satisfies REQ-222
- var `SECTION = "section"` (L90)
  - @brief Enumerate configuration tree node kinds.
  - @details Only `SECTION` nodes carry a `[Path: ...]` badge; `PARAMETER` nodes
carry a value or schema heading.
  - @satisfies REQ-222
- var `PARAMETER = "parameter"` (L91)

### class `class ConfigParamSpec` `@dataclass(frozen=True)` (L102-160)
- @brief Describe one `RuntimeConfig` field for every configuration CLI surface.
- @details Single source for path tokens, description text, constraint labels, `--set` examples, map action examples, and selection domains. Defaults are resolved from `RuntimeConfig` model fields by `field_default(...)` so the schema, validation, rendering, and `--info` documentation cannot diverge.
- @satisfies REQ-235
- fn `def type_label(self) -> str` (L126-160)
  - @brief Render the constraint label used inside `--info` headings.
  - @details Derives the label from the declared constraint fields so a constraint edit automatically updates the published documentation.
  - @return {str} Type-and-constraints label text.
  - @satisfies REQ-231
  - @satisfies REQ-235

### class `class ResolvedConfigPath` `@dataclass(frozen=True)` (L291-313)
- @brief Represent one resolved canonical configuration path.
- @details Carries the addressed schema parameter and the optional dynamic map key so callers never re-parse display text.
- @satisfies REQ-201
- fn `def canonical_path(self) -> str` (L303-313)
  - @brief Render the canonical colon-separated path of the resolved target.
  - @return {str} Canonical path text.
  - @satisfies REQ-201

### class `class ConfigTreeNode` `@dataclass(frozen=True)` (L315-349)
- @brief Represent one real configuration tree node.
- @details `heading` is one logical line rendered after the structural marker; `details` are attached metadata/table lines rendered with the node detail prefix; `children` are real configuration nodes only.
- @satisfies REQ-222
- @satisfies REQ-227
- fn `def __post_init__(self) -> None` `priv` (L332-349)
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

### fn `def field_default(key: str) -> Any` (L350-363)
- @brief Resolve the declared schema default of one configuration field.
- @details Reads the `RuntimeConfig` model field default (calling a factory when declared) so defaults have exactly one source of truth.
- @param key {str} `RuntimeConfig` field name.
- @return {Any} Declared default value.
- @satisfies REQ-209
- @satisfies REQ-235

### fn `def _verify_schema_alignment() -> None` `priv` (L364-384)
- @brief Verify the CLI schema table matches the `RuntimeConfig` model.
- @details Raises at import time when the schema table omits, reorders, or adds fields relative to `RuntimeConfig`, and validates every declared default against its own schema rules.
- @return {None} Function return value.
- @throws {RuntimeError} When schema fields and model fields diverge.
- @satisfies REQ-236

### fn `def _verify_single_line(text: str) -> str` `priv` (L385-401)
- @brief Reject multi-line or control-character text in one output line.
- @param text {str} Candidate output line.
- @return {str} Unmodified text when clean.
- @throws {ConfigCliError} When the text embeds a forbidden character.
- @satisfies REQ-227

### fn `def _split_path_tokens(path_text: str) -> list[str]` `priv` (L402-433)
- @brief Split one canonical configuration path into validated tokens.
- @details Rejects empty paths, empty tokens, virtual-root tokens, and reserved array-operation tokens before schema resolution runs.
- @param path_text {str} Canonical colon-separated path text.
- @return {list[str]} Validated path tokens.
- @throws {ConfigCliError} When the path grammar is violated.
- @satisfies REQ-202
- @satisfies REQ-203
- @satisfies REQ-204

### fn `def resolve_config_path(path_text: str) -> ResolvedConfigPath` (L434-474)
- @brief Resolve one canonical path against the configuration schema.
- @details Accepts `<Field>` for any parameter and `<Field>:<Key>` only for dynamic map parameters. Map keys are exact, case-sensitive JSON object keys and MUST NOT contain `:` because the colon separates path tokens.
- @param path_text {str} Canonical colon-separated path text.
- @return {ResolvedConfigPath} Resolved schema parameter and optional map key.
- @throws {ConfigCliError} When a token is unknown, surplus, or unusable.
- @satisfies REQ-201
- @satisfies REQ-202

### fn `def render_json_value(value: Any) -> str` (L475-487)
- @brief Render one configuration value as a JSON literal.
- @details Strings become JSON-quoted strings so newlines and control characters render as visible escapes; numbers, booleans, null, arrays, and objects render as JSON literals.
- @param value {Any} JSON-compatible value.
- @return {str} JSON literal text.
- @satisfies REQ-228

### fn `def format_cli_argument(value: Any) -> str` (L488-499)
- @brief Render one value as a shell-safe `--set` argument.
- @details Encodes the value as JSON and applies POSIX shell quoting so the published command is copy/paste executable for every value shape.
- @param value {Any} JSON-compatible value.
- @return {str} Shell-quoted JSON argument text.
- @satisfies REQ-235

### fn `def format_set_command(path_text: str, value: Any) -> str` (L500-510)
- @brief Build one copyable `--set` command for a canonical path.
- @param path_text {str} Canonical path text.
- @param value {Any} Schema-valid example value.
- @return {str} Copyable command text starting with `--set`.
- @satisfies REQ-235

### fn `def format_unset_command(path_text: str) -> str` (L511-520)
- @brief Build one copyable `--unset` command for a canonical path.
- @param path_text {str} Canonical path text.
- @return {str} Copyable command text starting with `--unset`.
- @satisfies REQ-235

### fn `def display_width(text: str) -> int` (L521-540)
- @brief Measure the terminal display width of one already-escaped text.
- @details Counts East-Asian wide and fullwidth characters as two cells and ignores combining marks so table borders stay aligned for Unicode data.
- @param text {str} Escaped cell text without control characters.
- @return {int} Display width in terminal cells.
- @satisfies REQ-234

### fn `def format_config_table(` (L541-542)

### fn `def render_cells(cells: Sequence[str]) -> str` (L572-578)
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

### fn `def render_border(left: str, junction: str, right: str, fill: str = "─") -> str` (L579-582)

### fn `def validate_schema_value(` (L590-591)

### fn `def _validate_scalar_value(` `priv` (L639-644)
- @brief Validate one configuration value against its schema parameter.
- @details Map values are validated as JSON objects with string keys and
per-entry value domains; scalar values are validated by type, minimum,
non-empty, and selection-domain constraints.
- @param spec {ConfigParamSpec} Schema parameter declaration.
- @param value {Any} Candidate decoded value.
- @param path_label {str} Canonical path used inside diagnostics.
- @return {None} Function return value.
- @throws {ConfigCliError} When the value violates the declared constraints.
- @satisfies REQ-208
- @satisfies REQ-212

### fn `def validate_config_document(document: Any) -> None` (L713-746)
- @brief Validate one scalar value against a schema kind.
- @brief Validate one complete configuration document against the schema.
- @details Rejects non-object roots, fields absent from `RuntimeConfig`, and values violating declared constraints, then confirms the document against the `RuntimeConfig` model. Missing fields are accepted because defaults apply at load time.
- @param spec {ConfigParamSpec} Schema parameter supplying constraints.
- @param kind {ConfigParamKind} Scalar kind to enforce.
- @param value {Any} Candidate decoded value.
- @param path_label {str} Canonical path used inside diagnostics.
- @param document {Any} Decoded configuration document.
- @return {None} Function return value.
- @return {None} Function return value.
- @throws {ConfigCliError} When the value violates the declared constraints.
- @throws {ConfigCliError} When the document is not schema-valid.
- @satisfies REQ-212
- @satisfies REQ-208
- @satisfies REQ-209

### fn `def configuration_file_path() -> Path` (L747-758)
- @brief Resolve the global configuration file path.
- @details Resolves the module-level `RUNTIME_CONFIG_PATH` at call time so the configuration CLI always targets `~/.config/aibar/config.json`; the application defines no project-local configuration layer.
- @return {Path} Absolute global configuration file path.
- @satisfies REQ-205

### fn `def display_configuration_path(path: Path) -> str` (L759-772)
- @brief Render one configuration path with a `~` home abbreviation.
- @param path {Path} Absolute configuration path.
- @return {str} Display path text.
- @satisfies REQ-238

### fn `def schema_default_document() -> dict[str, Any]` (L773-783)
- @brief Build the default configuration document from the schema.
- @details Uses `RuntimeConfig` model defaults so bootstrap content matches the canonical schema exactly.
- @return {dict[str, Any]} JSON-compatible default document.
- @satisfies REQ-206

### fn `def load_config_document(*, create_if_missing: bool) -> dict[str, Any]` (L784-826)
- @brief Load and strictly validate the global configuration document.
- @details Creates the configuration directory and file from schema defaults only when the file is absent and `create_if_missing` is true. Unparsable JSON, non-object roots, and schema-invalid documents raise instead of being rewritten.
- @param create_if_missing {bool} Bootstrap the file when it is missing.
- @return {dict[str, Any]} Validated configuration document.
- @throws {ConfigCliError} When the file is missing or not schema-valid.
- @satisfies REQ-206
- @satisfies REQ-207
- @satisfies REQ-208

### fn `def get_config_value(document: dict[str, Any], resolved: ResolvedConfigPath) -> Any` (L827-851)
- @brief Read one value addressed by a resolved canonical path.
- @details Fields absent from the document resolve to schema defaults; a map key absent from the stored map is a path error.
- @param document {dict[str, Any]} Validated configuration document.
- @param resolved {ResolvedConfigPath} Resolved canonical path.
- @return {Any} Addressed value.
- @throws {ConfigCliError} When the map key is not set.
- @satisfies REQ-202
- @satisfies REQ-209

### fn `def _parse_json_text(raw_value: str) -> tuple[bool, Any]` `priv` (L852-864)
- @brief Attempt to decode one CLI value as JSON.
- @param raw_value {str} Raw CLI argument text.
- @return {tuple[bool, Any]} Pair `(is_json, decoded_value)`.
- @satisfies REQ-210

### fn `def parse_cli_value(resolved: ResolvedConfigPath, raw_value: str) -> Any` (L865-932)
- @brief Parse one CLI value into the schema type of its target path.
- @details JSON-parseable input must already match the target type. Non-JSON text is accepted as a literal string only for `String` and `Optional[String]` targets. Whole-map targets require one JSON object.
- @param resolved {ResolvedConfigPath} Resolved canonical path.
- @param raw_value {str} Raw CLI argument text.
- @return {Any} Typed schema value.
- @throws {ConfigCliError} When parsing or type-checking fails.
- @satisfies REQ-210
- @satisfies REQ-211

### fn `def set_config_value(` (L933-934)

### fn `def unset_config_value(` (L962-963)
- @brief Apply one `--set` mutation to a copy of the configuration document.
- @details Parses the CLI value into the schema type, replaces the addressed
field or map entry, and validates the complete candidate document before it
is returned for persistence.
- @param document {dict[str, Any]} Validated configuration document.
- @param resolved {ResolvedConfigPath} Resolved canonical path.
- @param raw_value {str} Raw CLI argument text.
- @return {dict[str, Any]} Validated candidate document.
- @throws {ConfigCliError} When parsing or validation fails.
- @satisfies REQ-208
- @satisfies REQ-221

### fn `def _persist_config_document(document: dict[str, Any]) -> None` `priv` (L997-1014)
- @brief Apply one `--unset` mutation to a copy of the configuration document.
- @brief Persist one validated configuration document atomically.
- @details Field resets remove the addressed field so schema defaults apply;
map resets delete exactly the addressed map key. Missing fields are a no-op,
while missing map keys are rejected.
- @param document {dict[str, Any]} Validated configuration document.
- @param resolved {ResolvedConfigPath} Resolved canonical path.
- @param document {dict[str, Any]} Validated configuration document.
- @return {tuple[dict[str, Any], bool]} Candidate document plus change flag.
- @return {None} Function return value.
- @throws {ConfigCliError} When the addressed map key is absent.
- @throws {ConfigCliError} When the atomic write fails.
- @satisfies REQ-219
- @satisfies REQ-220
- @satisfies REQ-212
- @satisfies REQ-214

### fn `def format_print_parameter(` (L1015-1016)

### fn `def build_print_tree(` (L1075-1076)
- @brief Build one `--print` node for a configuration parameter.
- @details Scalars render as JSON literals with a default/custom status suffix.
Dynamic maps render an entry-count summary with a `Key | Value` table, or an
actionable empty-map hint without any table.
- @param document {dict[str, Any]} Validated configuration document.
- @param spec {ConfigParamSpec} Schema parameter declaration.
- @return {ConfigTreeNode} Parameter node with attached detail lines.
- @satisfies REQ-228
- @satisfies REQ-229
- @satisfies REQ-230

### fn `def _selection_rows(spec: ConfigParamSpec) -> tuple[tuple[str, str, str], ...]` `priv` (L1119-1137)
- @brief Build the `--print` display tree for a whole document or one path.
- @brief Build `Allowed Values` rows for one selection domain.
- @details With no path the virtual root renders every schema parameter in
declaration order. With a path the addressed parameter (or map entry) is the
marker-free display root without invented ancestors.
- @param document {dict[str, Any]} Validated configuration document.
- @param path_text {str | None} Optional canonical path selector.
- @param spec {ConfigParamSpec} Map parameter carrying the selection domain.
- @return {ConfigTreeNode} Display root node.
- @return {tuple[tuple[str, str, str], ...]} Value, default marker, and meaning.
- @throws {ConfigCliError} When the selected path is invalid.
- @satisfies REQ-223
- @satisfies REQ-226
- @satisfies REQ-232

### fn `def format_selection_state_table(` (L1138-1139)

### fn `def build_info_parameter(spec: ConfigParamSpec) -> ConfigTreeNode` (L1161-1219)
- @brief Render the `Sel | Value` table for one selection-typed value.
- @brief Build one `--info` node documenting a configuration parameter.
- @details Marks exactly one row with `[*]` for the active selection and every
remaining domain member with `[ ]`, using the shared measured table
formatter.
- @details Emits the typed heading plus attached `Default`, `Set cmd`, `Reset cmd`/map action, and selection-domain detail lines, all with complete canonical paths and schema-derived valid examples.
- @param spec {ConfigParamSpec} Schema parameter carrying the selection domain.
- @param current_value {Any} Currently stored selection value.
- @param spec {ConfigParamSpec} Schema parameter declaration.
- @return {tuple[str, ...]} Table lines for the attached detail block.
- @return {ConfigTreeNode} Documentation node with attached detail lines.
- @satisfies REQ-232
- @satisfies REQ-231
- @satisfies REQ-232
- @satisfies REQ-235

### fn `def build_info_map_key(resolved: ResolvedConfigPath) -> ConfigTreeNode` (L1220-1267)
- @brief Build one `--info` node documenting a dynamic map key.
- @details Documents the resolved map-entry domain, its effective fallback, and the copyable `--set`/`--unset` commands for the concrete key.
- @param resolved {ResolvedConfigPath} Resolved canonical map-entry path.
- @return {ConfigTreeNode} Documentation node with attached detail lines.
- @satisfies REQ-223
- @satisfies REQ-231

### fn `def build_info_tree(path_text: str | None = None) -> ConfigTreeNode` (L1268-1293)
- @brief Build the `--info` display tree for the whole schema or one path.
- @details Uses the same node model as `--print`; only the heading and detail formatters differ. A requested path becomes the marker-free display root.
- @param path_text {str | None} Optional canonical path selector.
- @return {ConfigTreeNode} Documentation root node.
- @throws {ConfigCliError} When the selected path is invalid.
- @satisfies REQ-222
- @satisfies REQ-223

### fn `def render_config_tree(root: ConfigTreeNode) -> tuple[str, ...]` (L1294-1316)
- @brief Render one configuration tree into deterministic output lines.
- @details Implements the normative prefix algorithm: the display root has no marker, every real node has exactly one `├── ` or `└── ` marker preceded by one ancestor segment per ancestor with a later sibling, and every attached detail line uses the owner ancestor segments plus one own continuation segment. Table lines are details and never add a structural depth.
- @param root {ConfigTreeNode} Display root node.
- @return {tuple[str, ...]} Physical output lines in emission order.
- @satisfies REQ-222
- @satisfies REQ-224
- @satisfies REQ-225
- @satisfies REQ-226

### fn `def _emit_config_node(` `priv` (L1317-1321)

### fn `def _resolve_text_stream(stream: TextIO | None, *, error: bool) -> TextIO` `priv` (L1350-1362)
- @brief Emit one real configuration node and its subtree.
- @brief Resolve one text output stream with late-bound defaults.
- @param node {ConfigTreeNode} Node to emit.
- @param ancestor_has_next {list[bool]} Later-sibling flags of real ancestors.
- @param is_last {bool} True when the node is the final real sibling.
- @param lines {list[str]} Mutable output accumulator.
- @param stream {TextIO | None} Explicit stream override.
- @param error {bool} True to fall back to stderr instead of stdout.
- @return {None} Function return value.
- @return {TextIO} Resolved text stream.
- @satisfies REQ-224
- @satisfies REQ-225
- @satisfies REQ-217

### fn `def _write_lines(stream: TextIO, lines: Sequence[str]) -> None` `priv` (L1363-1374)
- @brief Write complete output lines to one text stream.
- @param stream {TextIO} Destination text stream.
- @param lines {Sequence[str]} Lines without trailing newlines.
- @return {None} Function return value.
- @satisfies REQ-217

### fn `def _write_diagnostic(stream: TextIO, message: str) -> None` `priv` (L1375-1386)
- @brief Write one error diagnostic line to stderr.
- @param stream {TextIO} Destination error stream.
- @param message {str} Diagnostic text.
- @return {None} Function return value.
- @satisfies REQ-217

### fn `def run_config_print(` (L1387-1391)

### fn `def run_config_info(` (L1415-1419)
- @brief Execute `--print` for the whole configuration or one path.
- @param path_text {str | None} Optional canonical path selector.
- @param stdout {TextIO | None} Optional stdout override.
- @param stderr {TextIO | None} Optional stderr override.
- @return {int} Process exit status.
- @satisfies REQ-217
- @satisfies REQ-223

### fn `def run_config_print_raw(` (L1442-1445)
- @brief Execute `--info` for the whole schema or one path.
- @param path_text {str | None} Optional canonical path selector.
- @param stdout {TextIO | None} Optional stdout override.
- @param stderr {TextIO | None} Optional stderr override.
- @return {int} Process exit status.
- @satisfies REQ-217
- @satisfies REQ-222

### fn `def run_config_get(` (L1484-1488)
- @brief Execute `--print-raw` byte-preserving output.
- @details Bootstraps a missing configuration file from schema defaults, then
emits the selected file bytes exactly as stored without validation,
reformatting, headings, or appended text.
- @param binary_stdout {BinaryIO | None} Optional binary stdout override.
- @param stderr {TextIO | None} Optional stderr override.
- @return {int} Process exit status.
- @satisfies REQ-216
- @satisfies REQ-217

### fn `def run_config_set(` (L1514-1518)
- @brief Execute `--get` for one canonical path.
- @details Emits exactly one JSON value plus one newline on stdout so the
output can be piped into JSON tools.
- @param path_text {str} Canonical path text.
- @param stdout {TextIO | None} Optional stdout override.
- @param stderr {TextIO | None} Optional stderr override.
- @return {int} Process exit status.
- @satisfies REQ-215
- @satisfies REQ-217

### fn `def run_config_unset(` (L1542-1545)
- @brief Execute `--set` for one canonical path and value.
- @param path_text {str} Canonical path text.
- @param raw_value {str} Raw CLI value text.
- @param stderr {TextIO | None} Optional stderr override.
- @return {int} Process exit status.
- @satisfies REQ-217
- @satisfies REQ-218
- @satisfies REQ-221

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
|`ConfigCliError`|class|pub|52-63|class ConfigCliError(Exception)|
|`ConfigParamKind`|class|pub|64-81|class ConfigParamKind(str, Enum)|
|`ConfigParamKind.INTEGER`|var|pub|73||
|`ConfigParamKind.FLOAT`|var|pub|74||
|`ConfigParamKind.BOOLEAN`|var|pub|75||
|`ConfigParamKind.STRING`|var|pub|76||
|`ConfigParamKind.OPTIONAL_STRING`|var|pub|77||
|`ConfigParamKind.SELECTION`|var|pub|78||
|`ConfigParamKind.MAP`|var|pub|79||
|`ConfigNodeKind`|class|pub|82-93|class ConfigNodeKind(str, Enum)|
|`ConfigNodeKind.SECTION`|var|pub|90||
|`ConfigNodeKind.PARAMETER`|var|pub|91||
|`ConfigParamSpec`|class|pub|102-160|class ConfigParamSpec|
|`ConfigParamSpec.type_label`|fn|pub|126-160|def type_label(self) -> str|
|`ResolvedConfigPath`|class|pub|291-313|class ResolvedConfigPath|
|`ResolvedConfigPath.canonical_path`|fn|pub|303-313|def canonical_path(self) -> str|
|`ConfigTreeNode`|class|pub|315-349|class ConfigTreeNode|
|`ConfigTreeNode.__post_init__`|fn|priv|332-349|def __post_init__(self) -> None|
|`field_default`|fn|pub|350-363|def field_default(key: str) -> Any|
|`_verify_schema_alignment`|fn|priv|364-384|def _verify_schema_alignment() -> None|
|`_verify_single_line`|fn|priv|385-401|def _verify_single_line(text: str) -> str|
|`_split_path_tokens`|fn|priv|402-433|def _split_path_tokens(path_text: str) -> list[str]|
|`resolve_config_path`|fn|pub|434-474|def resolve_config_path(path_text: str) -> ResolvedConfig...|
|`render_json_value`|fn|pub|475-487|def render_json_value(value: Any) -> str|
|`format_cli_argument`|fn|pub|488-499|def format_cli_argument(value: Any) -> str|
|`format_set_command`|fn|pub|500-510|def format_set_command(path_text: str, value: Any) -> str|
|`format_unset_command`|fn|pub|511-520|def format_unset_command(path_text: str) -> str|
|`display_width`|fn|pub|521-540|def display_width(text: str) -> int|
|`format_config_table`|fn|pub|541-542|def format_config_table(|
|`render_cells`|fn|pub|572-578|def render_cells(cells: Sequence[str]) -> str|
|`render_border`|fn|pub|579-582|def render_border(left: str, junction: str, right: str, f...|
|`validate_schema_value`|fn|pub|590-591|def validate_schema_value(|
|`_validate_scalar_value`|fn|priv|639-644|def _validate_scalar_value(|
|`validate_config_document`|fn|pub|713-746|def validate_config_document(document: Any) -> None|
|`configuration_file_path`|fn|pub|747-758|def configuration_file_path() -> Path|
|`display_configuration_path`|fn|pub|759-772|def display_configuration_path(path: Path) -> str|
|`schema_default_document`|fn|pub|773-783|def schema_default_document() -> dict[str, Any]|
|`load_config_document`|fn|pub|784-826|def load_config_document(*, create_if_missing: bool) -> d...|
|`get_config_value`|fn|pub|827-851|def get_config_value(document: dict[str, Any], resolved: ...|
|`_parse_json_text`|fn|priv|852-864|def _parse_json_text(raw_value: str) -> tuple[bool, Any]|
|`parse_cli_value`|fn|pub|865-932|def parse_cli_value(resolved: ResolvedConfigPath, raw_val...|
|`set_config_value`|fn|pub|933-934|def set_config_value(|
|`unset_config_value`|fn|pub|962-963|def unset_config_value(|
|`_persist_config_document`|fn|priv|997-1014|def _persist_config_document(document: dict[str, Any]) ->...|
|`format_print_parameter`|fn|pub|1015-1016|def format_print_parameter(|
|`build_print_tree`|fn|pub|1075-1076|def build_print_tree(|
|`_selection_rows`|fn|priv|1119-1137|def _selection_rows(spec: ConfigParamSpec) -> tuple[tuple...|
|`format_selection_state_table`|fn|pub|1138-1139|def format_selection_state_table(|
|`build_info_parameter`|fn|pub|1161-1219|def build_info_parameter(spec: ConfigParamSpec) -> Config...|
|`build_info_map_key`|fn|pub|1220-1267|def build_info_map_key(resolved: ResolvedConfigPath) -> C...|
|`build_info_tree`|fn|pub|1268-1293|def build_info_tree(path_text: str | None = None) -> Conf...|
|`render_config_tree`|fn|pub|1294-1316|def render_config_tree(root: ConfigTreeNode) -> tuple[str...|
|`_emit_config_node`|fn|priv|1317-1321|def _emit_config_node(|
|`_resolve_text_stream`|fn|priv|1350-1362|def _resolve_text_stream(stream: TextIO | None, *, error:...|
|`_write_lines`|fn|priv|1363-1374|def _write_lines(stream: TextIO, lines: Sequence[str]) ->...|
|`_write_diagnostic`|fn|priv|1375-1386|def _write_diagnostic(stream: TextIO, message: str) -> None|
|`run_config_print`|fn|pub|1387-1391|def run_config_print(|
|`run_config_info`|fn|pub|1415-1419|def run_config_info(|
|`run_config_print_raw`|fn|pub|1442-1445|def run_config_print_raw(|
|`run_config_get`|fn|pub|1484-1488|def run_config_get(|
|`run_config_set`|fn|pub|1514-1518|def run_config_set(|
|`run_config_unset`|fn|pub|1542-1545|def run_config_unset(|


---

# extension.js | JavaScript | 3021L | 56 symbols | 9 imports | 70 comments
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
- @return s {string} Display label for provider tab and card.

### fn `function canonicalizeAgyQuotas(quotas)` (L150-176)
- @brief Canonicalize AGY quota records for card bar rendering.
- @details Re-labels each record from `AGY_QUOTA_LABELS` by `quota_key`,
resolving the identifier from the record field first and from the legacy
`G`/`CG` label aliases (`AGY_LEGACY_LABEL_KEYS`) for cached payloads
written before the model-family format, then sorts the known records into
the canonical REQ-278 render order. Unrecognized records are preserved
unchanged at the end with their stored labels, and missing quota rows are
never fabricated. Idempotent on already-canonical payloads. Time
complexity O(Q log Q). Space complexity O(Q).
- @param {any} quotas Candidate `raw.agy_quotas` array from the CLI JSON payload.
- @return s {any[]} Canonicalized quota records in render order; empty when the input is not an array.
- @satisfies REQ-278

### fn `function _normalizeEnabledProvidersSection(enabledProviders)` (L187-196)
- @brief Normalize `enabled_providers` JSON section for extension state.
- @details Builds one provider-keyed boolean map for all known providers.
Missing keys normalize to `true` for backward compatibility with CLI JSON
documents emitted before provider-disable support existed.
- @param {Object<string, any> | null} enabledProviders Raw `enabled_providers` JSON section.
- @return s {Object<string, boolean>} Normalized provider-enabled mapping.
- @satisfies REQ-127

### fn `function _filterProviderObjectByEnabledProviders(providerData, enabledProviders)` (L208-218)
- @brief Filter provider-keyed JSON object by normalized enable-state map.
- @details Copies only provider entries whose normalized enabled flag is not
`false`. Non-object inputs normalize to `{}` to keep parser state
deterministic.
- @param {Object<string, any> | null} providerData Provider-keyed JSON section.
- @param {Object<string, boolean>} enabledProviders Normalized provider-enabled mapping.
- @return s {Object<string, any>} Filtered provider-keyed object.
- @satisfies REQ-127

### fn `function _orderedEnabledProviderNames(providerOrder, enabledProviders, providerData)` (L233-250)
- @brief Order visible provider names by canonical extension surface sequence.
- @details Returns provider keys present in `providerData`, excludes keys whose
normalized enable-state is `false`, preserves canonical order
`agy/openrouter/copilot/codex/openai/geminiai/zai/deepseek`, and appends unknown keys
in lexical order. Time complexity O(P log P). Space complexity O(P).
- @param {string[]} providerOrder Canonical provider order array.
- @param {Object<string, boolean>} enabledProviders Normalized provider-enabled mapping.
- @param {Object<string, any> | null} providerData Provider-keyed data source.
- @return s {string[]} Ordered visible provider keys.
- @satisfies REQ-019
- @satisfies REQ-133

### fn `function _resetMenuItemFocusVisualState(menuItem)` (L261-267)
- @brief Reset popup menu item pseudo-class state to base visual style.
- @details Removes `focus` and `active` pseudo classes from the menu item actor so
focus-loss transitions always return to the original color surface.
Time complexity O(1). Space complexity O(1).
- @param {any} menuItem Popup menu item actor candidate.
- @return s {boolean} True when pseudo-class removal API is available and executed.
- @satisfies DES-006

### fn `function _providerSupportsApiCounters(providerName)` (L277-279)
- @brief Check whether provider cards must render API counter labels.
- @details API-counter providers render `requests` and `tokens` labels on OK states
with null/undefined counters normalized to zero.
- @param {string} providerName Provider key from JSON payload.
- @return s {boolean} True when provider requires API counter label rendering.
- @satisfies REQ-017

### fn `function _resolveCopilotExtraPremiumCost(data, configuredUnitCost)` (L294-334)
- @brief Resolve Copilot premium-request overage monetary value.
- @details Computes overage primarily from `metrics.remaining`: returns `0` when
`remaining >= 0`; returns `-remaining * unit_cost` when `remaining < 0`.
Falls back to raw `premium_requests_extra_cost` or
`max(premium_requests - premium_requests_included, 0) * unit_cost` when
`remaining` is unavailable.
- @param {Object<string, any> | null} data Copilot provider payload.
- @param {number} configuredUnitCost Configured USD unit cost per extra request.
- @return s {number | null} Non-negative overage monetary value or null.
- @satisfies REQ-117
- @satisfies REQ-118

### fn `function _formatLocalDateTime(value)` (L342-353)
- @brief Format one Date object as local datetime for provider freshness labels.
- @details Produces `%Y-%m-%d %H:%M` in runtime local timezone; invalid Date values return null.
- @param {Date} value Date object to format.
- @return s {string | null} Formatted local datetime string or null.

### fn `function _coerceRetryAfterSeconds(value)` (L360-370)
- @brief Normalize retry-after value to positive integer seconds.
- @param {any} value Retry-after candidate value.
- @return s {number | null} Integer retry-after seconds or null when unavailable.

### fn `function _classifyPanelFailureCategory(statusEntry)` (L379-394)
- @brief Classify panel-failure category from cache status metadata.
- @details Returns one of `oauth`, `rate_limit`, or `other` by inspecting
normalized status error text and optional HTTP status code.
- @param {any} statusEntry Window-specific cache status entry.
- @return s {'oauth' | 'rate_limit' | 'other'} Failure category.

### fn `function _panelProviderFailureState(statusData, providerName, windows)` (L405-428)
- @brief Build provider-scoped panel failure state for one provider.
- @details Resolves per-window FAIL entries from status data and computes
`hasFailure` plus failure category for panel collapse logic.
- @param {Object<string, any>} statusData Provider-keyed status section.
- @param {string} providerName Provider key.
- @param {string[]} windows Ordered window keys to inspect.
- @return s {{hasFailure: boolean, category: 'oauth' | 'rate_limit' | 'other'}} Provider failure state.

### fn `function _buildHttpStatusRetryLabel(statusCodeRaw, retryAfterRaw)` (L437-447)
- @brief Build normalized HTTP status/retry metadata label.
- @param {any} statusCodeRaw HTTP status candidate value.
- @param {any} retryAfterRaw Retry-after candidate value.
- @return s {string} Diagnostic label text or empty string.
- @satisfies REQ-037

### fn `function _escapeMarkup(value)` (L454-461)
- @brief Escape text for safe Pango markup insertion.
- @param {string} value Raw text.
- @return s {string} Markup-safe text.

### fn `function _boldWhiteMarkup(value)` (L468-470)
- @brief Wrap one value as bright-white bold Pango markup.
- @param {string} value Raw text value.
- @return s {string} Bright-white bold markup snippet.

### fn `function _buildFallbackFreshnessState(statusEntry, idleDelaySeconds)` (L482-503)
- @brief Build provider freshness fallback from cache-status `updated_at` metadata.
- @details Converts `statusEntry.updated_at` to epoch seconds and derives
`idle_until_timestamp` using configured idle-delay seconds when the `freshness`
section is unavailable from CLI JSON output.
- @param {any} statusEntry Window-specific cache status entry.
- @param {number} idleDelaySeconds Active idle delay in seconds.
- @return s {{last_success_timestamp: number, idle_until_timestamp: number} | null} Fallback freshness state or null.
- @satisfies REQ-017

### fn `function _resolveProviderFreshnessState(freshnessData, providerName, statusEntry, idleDelaySeconds)` (L516-530)
- @brief Resolve provider freshness state from canonical CLI freshness source.
- @details Uses `freshness.<provider>` and falls back to status-derived timestamps only
when freshness state is unavailable in CLI JSON.
- @param {Object<string, any>} freshnessData Provider-keyed freshness object.
- @param {string} providerName Provider key from usage payload.
- @param {any} statusEntry Window-specific cache status entry.
- @param {number} idleDelaySeconds Active idle delay in seconds.
- @return s {{last_success_timestamp: number, idle_until_timestamp: number} | null} Resolved freshness state.
- @satisfies REQ-017

### fn `function _getAiBarPath()` (L537-547)
- @brief Resolve aibar executable path.
- @details Prefers PATH discovery and falls back to AIBAR_PATH from the env file.
- @return s {string} Resolved executable path or fallback command name.

### fn `function _loadEnvFromFile()` (L554-606)
- @brief Load key-value environment variables from aibar env file.
- @details Parses export syntax, quoted values, and inline comments.
- @return s {Object<string,string>} Parsed environment map.

### fn `function _getProviderProgressClass(providerName)` (L613-615)
- @brief Map percentage usage to CSS progress severity class.
- @param {number} pct Usage percentage.
- @return s {string} CSS class suffix for progress state.

### fn `function _isDisplayedZeroPercent(pct)` (L624-631)
- @brief Check whether a percentage renders as `0.0%` in one-decimal UI output.
- @details Mirrors display rounding semantics so fallback reset text is shown when
usage is effectively zero from the user's perspective (e.g. internal 0.04 -> 0.0%).
- @param {number} pct Usage percentage candidate.
- @return s {boolean} True when value is finite, non-negative, and rounds to 0.0.

### fn `function _isDisplayedFullPercent(pct)` (L640-645)
- @brief Check whether a percentage renders as `100.0%` in one-decimal UI output.
- @details Mirrors display rounding semantics so near-full values are treated as
full usage for limit-reached warning rendering.
- @param {number} pct Usage percentage candidate.
- @return s {boolean} True when value is finite and rounds to `100.0`.

### fn `function _attachOverLimitActors(backgroundActor, fillActor)` (L660-674)
- @brief Attach over-limit visualization actors to one progress background.
- @details Appends one bright-neutral 100%-boundary marker actor and one opaque
neutral over-limit fill actor to the same horizontal background container used
by the provider fill.
Stores actor references on `fillActor` so shared geometry updates require only the
existing `_applyProgressFillGeometry(...)` call sites. Time complexity O(1). Space
complexity O(1).
- @param {St.BoxLayout} backgroundActor Progress background container.
- @param {St.Widget} fillActor Primary provider-color fill actor.
- @return s {void} No return value.
- @satisfies REQ-121

### fn `function _applyProgressSegmentRadii(fillActor, markerActor, overLimitActor, fillWidth, markerWidth, overLimitWidth)` (L692-722)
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
- @return s {void} No return value.
- @satisfies REQ-121

### fn `function _applyProgressFillGeometry(fillActor, backgroundActor, pct)` (L742-790)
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
- @return s {void} No return value.
- @satisfies REQ-119
- @satisfies REQ-121

### class `class AIBarIndicator extends PanelMenu.Button` : PanelMenu.Button (L794-1093)
- @brief Panel indicator widget that manages popup rendering and refresh lifecycle. */
- @brief Execute init.
- @details Applies init logic for GNOME extension runtime behavior with deterministic UI and subprocess side effects.
- @return s {any} Function return value.

### fn `const createWindowBar = (labelText) =>` (L1281-1327)
- @brief Allocate one quota bar with a vertical reset-label container.
- @details Uses Clutter.Orientation; allocates actors without I/O.
Time O(1); space O(1).
- @param {string} labelText Quota window label.
- @return {Object<string, any>} Container, row, fill and label actors.
- @satisfies REQ-187

### fn `const updateWindowBar = (bar, pct, resetTime, useDays, allowResetPendingHint = true) =>` (L1720-1784)
- @brief Execute populate provider card.
- @details Projects provider payload and cached status into one card surface.
Failed states render a strict block with `Status: FAIL` and `Reason: ...`
while keeping `Updated: ..., Next: ...` freshness output and suppressing
usage/reset/quota/cost rows. Successful states render metrics using
existing provider-specific card rules, including Copilot
`Cost: <currency_symbol><value>` row. `agy/openrouter/copilot/codex/zai`
keep progress bars, while `openai/geminiai` render
`Usage: <window> <percent>%` text without bar widgets. Z.ai renders one
per-quota progress bar with its `Reset in:` label in the same location as
other providers. Dual-window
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
- @return s {any} Function return value.
- @satisfies REQ-017
- @satisfies REQ-117
- @satisfies REQ-130
- @satisfies REQ-155
- @satisfies REQ-157
- @satisfies REQ-269
- @satisfies REQ-270
- @satisfies REQ-274
- @satisfies REQ-275
- @satisfies REQ-276
- @satisfies REQ-277
- @satisfies REQ-252

### fn `const setResetLabel = (baseText) =>` (L1726-1732)

### fn `const showResetPendingHint = () =>` (L1739-1741)

### fn `const toPercent = (value) =>` (L2518-2523)
- @brief Execute update u i.
- @details Applies update u i logic for GNOME extension runtime behavior with deterministic UI and subprocess side effects.
Resolves provider-window failure metadata from cache `status` section and forwards it
to card renderers. Panel status row renders fixed-order percentages and per-provider costs.
Icon threshold aggregation derives the maximum panel percentage from AGY, OpenRouter,
Copilot, Codex, and Z.ai inputs so the icon reacts to any rendered percentage,
including OpenRouter over-credit values above 100 (REQ-069, REQ-149, REQ-150).
After card refresh, re-sizes the popup provider viewport to the visible card height.
- @return s {any} Function return value.
- @satisfies REQ-021
- @satisfies REQ-149
- @satisfies REQ-053
- @satisfies REQ-069
- @satisfies REQ-118
- @satisfies REQ-120
- @satisfies REQ-127

### fn `const getPanelUsageValues = (providerName, data) =>` (L2544-2730)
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

### class `export default class AIBarExtension extends Extension` : Extension (L2995-3021)
- @brief GNOME extension lifecycle adapter for AIBarIndicator registration.
- @brief Execute enable.
- @details Extends Extension (GNOME Shell 45+ API) to integrate with the extension lifecycle.
Uses this.uuid (provided by the Extension base class) as the status-area key.
- @details Instantiates AIBarIndicator and adds it to the GNOME panel status area.
- @return s {void}
- @satisfies PRJ-004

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
|`_normalizeEnabledProvidersSection`|fn||187-196|function _normalizeEnabledProvidersSection(enabledProviders)|
|`_filterProviderObjectByEnabledProviders`|fn||208-218|function _filterProviderObjectByEnabledProviders(provider...|
|`_orderedEnabledProviderNames`|fn||233-250|function _orderedEnabledProviderNames(providerOrder, enab...|
|`_resetMenuItemFocusVisualState`|fn||261-267|function _resetMenuItemFocusVisualState(menuItem)|
|`_providerSupportsApiCounters`|fn||277-279|function _providerSupportsApiCounters(providerName)|
|`_resolveCopilotExtraPremiumCost`|fn||294-334|function _resolveCopilotExtraPremiumCost(data, configured...|
|`_formatLocalDateTime`|fn||342-353|function _formatLocalDateTime(value)|
|`_coerceRetryAfterSeconds`|fn||360-370|function _coerceRetryAfterSeconds(value)|
|`_classifyPanelFailureCategory`|fn||379-394|function _classifyPanelFailureCategory(statusEntry)|
|`_panelProviderFailureState`|fn||405-428|function _panelProviderFailureState(statusData, providerN...|
|`_buildHttpStatusRetryLabel`|fn||437-447|function _buildHttpStatusRetryLabel(statusCodeRaw, retryA...|
|`_escapeMarkup`|fn||454-461|function _escapeMarkup(value)|
|`_boldWhiteMarkup`|fn||468-470|function _boldWhiteMarkup(value)|
|`_buildFallbackFreshnessState`|fn||482-503|function _buildFallbackFreshnessState(statusEntry, idleDe...|
|`_resolveProviderFreshnessState`|fn||516-530|function _resolveProviderFreshnessState(freshnessData, pr...|
|`_getAiBarPath`|fn||537-547|function _getAiBarPath()|
|`_loadEnvFromFile`|fn||554-606|function _loadEnvFromFile()|
|`_getProviderProgressClass`|fn||613-615|function _getProviderProgressClass(providerName)|
|`_isDisplayedZeroPercent`|fn||624-631|function _isDisplayedZeroPercent(pct)|
|`_isDisplayedFullPercent`|fn||640-645|function _isDisplayedFullPercent(pct)|
|`_attachOverLimitActors`|fn||660-674|function _attachOverLimitActors(backgroundActor, fillActor)|
|`_applyProgressSegmentRadii`|fn||692-722|function _applyProgressSegmentRadii(fillActor, markerActo...|
|`_applyProgressFillGeometry`|fn||742-790|function _applyProgressFillGeometry(fillActor, background...|
|`AIBarIndicator`|class||794-1093|class AIBarIndicator extends PanelMenu.Button|
|`createWindowBar`|fn||1281-1327|const createWindowBar = (labelText) =>|
|`updateWindowBar`|fn||1720-1784|const updateWindowBar = (bar, pct, resetTime, useDays, al...|
|`setResetLabel`|fn||1726-1732|const setResetLabel = (baseText) =>|
|`showResetPendingHint`|fn||1739-1741|const showResetPendingHint = () =>|
|`toPercent`|fn||2518-2523|const toPercent = (value) =>|
|`getPanelUsageValues`|fn||2544-2730|const getPanelUsageValues = (providerName, data) =>|
|`AIBarExtension`|class||2995-3021|export default class AIBarExtension extends Extension|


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

# agy.py | Python | 413L | 12 symbols | 8 imports | 32 comments
> Path: `src/aibar/aibar/providers/agy.py`
- @brief Antigravity (AGY) quota usage provider.
- @details Extracts Antigravity CLI quota metrics by executing `agy -p /usage`
as one local subprocess, stripping ANSI escape sequences, and parsing
tab-separated `<group>\\t<field>\\t<value>` rows into normalized per-quota
used-percentage metrics covering `Gemini Models Usage: 5h`,
`Gemini Models Usage: 7d`, `Claude and GPT models: 5h`,
`Claude and GPT models: 7d`, and `A 7d`.

## Imports
```
import asyncio
import re
import shutil
import subprocess  # nosec B404
from typing import ClassVar
from aibar.providers.base import (
from aibar.config import get_api_call_timeout_seconds
from aibar.config import resolve_currency_symbol
```

## Definitions

### class `class AntigravityProvider(BaseProvider)` : BaseProvider (L40-174)
- @brief Define Antigravity (AGY) quota provider component.
- @details Encapsulates Antigravity quota retrieval and normalization for AIBar runtime flows. The provider executes one local `agy -p /usage` subprocess call, strips ANSI escape sequences from the combined output, and parses tab-separated rows into the five canonical quota records carrying remaining percentages normalized to used percentages.
- @satisfies REQ-158
- @satisfies REQ-165
- fn `def canonicalize_quota_records(cls, quotas: object) -> list[dict]` (L114-158)
  - @brief Reconcile AGY quota records to the canonical label set and order.
  - @details Rewrites each record label from `_QUOTA_SPECS` by `quota_key`, resolving the identifier from the record field first and from the legacy `G`/`CG` label aliases for cache payloads written before the model-family format, then sorts the known records into the canonical REQ-278 render order. Records with unrecognized identifiers are preserved unchanged at the end with their stored labels, and missing quota rows are never fabricated. Idempotent on already-canonical payloads; complexity O(Q log Q), space O(Q).
  - @param quotas {object} Candidate `agy_quotas` records from a live fetch or a cached payload.
  - @return {list[dict]} Canonicalized quota records in render order; empty when the input is not a list.
  - @satisfies REQ-159
  - @satisfies REQ-160
  - @satisfies REQ-278
- fn `def is_configured(self) -> bool` (L159-167)
  - @brief Report whether the Antigravity CLI executable is available.
  - @details Resolves the `agy` executable from `PATH` via `shutil.which`.
  - @return {bool} True when the `agy` executable is found in `PATH`.
  - @satisfies REQ-167
- fn `def get_config_help(self) -> str` (L168-174)
  - @brief Render Antigravity configuration guidance.
  - @return {str} Human-readable configuration help text.

### fn `async def fetch(self, window: WindowPeriod = WindowPeriod.DAY_7) -> ProviderResult` (L180-192)

### fn `def _strip_ansi(output: str) -> str` `priv` `@staticmethod` (L250-260)
- @brief Remove ANSI escape sequences from CLI output text.
- @details Strips `\x1b[...` escape sequences (any letter terminator) so terminal color codes never interfere with TSV metric parsing.
- @param output {str} Raw CLI output text.
- @return {str} Output text with ANSI escapes removed.
- @satisfies REQ-158

### fn `def _is_auth_error(output: str) -> bool` `priv` `@staticmethod` (L262-273)
- @brief Detect Antigravity authentication failure text.
- @details Matches `authentication failed`, `unauthorized`, `not authenticated`, `please log in`, or `login expired` case-insensitively in the CLI output.
- @param output {str} ANSI-stripped CLI output text.
- @return {bool} True when output indicates an authentication failure.
- @satisfies REQ-166

### fn `def _parse_tsv_rows(output: str) -> list[list[str]]` `priv` `@staticmethod` (L275-290)
- @brief Parse tab-separated `<group>\\t<field>\\t<value>` rows.
- @details Splits each output line on tab characters and keeps rows with at least three columns, trimming surrounding whitespace per column.
- @param output {str} ANSI-stripped CLI output text.
- @return {list[list[str]]} Parsed TSV rows with three or more columns.
- @satisfies REQ-158

### fn `def _find_remaining_percent(` `priv` `@classmethod` (L292-293)

### fn `def _extract_quotas(cls, output: str) -> list[dict]` `priv` `@classmethod` (L319-355)
- @brief Map parsed TSV rows into normalized AGY quota records.
- @details Projects each canonical `(quota_key, label, group, field)` specification onto the parsed rows in `_QUOTA_SPECS` order, clamps each remaining percentage to `[0.0, 100.0]`, normalizes the used percentage as `100.0 - remaining`, and omits quotas whose rows are missing so no quota values are fabricated. The emitted record order is the canonical AGY render order: Gemini Models 5h, Gemini Models 7d, Claude and GPT models 5h, Claude and GPT models 7d, then `A 7d` (REQ-278).
- @param output {str} ANSI-stripped CLI output text.
- @return {list[dict]} Ordered normalized quota records.
- @satisfies REQ-159
- @satisfies REQ-160
- @satisfies REQ-161
- @satisfies REQ-162
- @satisfies REQ-163
- @satisfies REQ-164
- @satisfies REQ-278

### fn `def _parse_response(` `priv` (L356-357)

### fn `def _max_percentage(quotas: list[dict]) -> float` `priv` `@staticmethod` (L399-413)
- @brief Compute the maximum quota used percentage for aggregation.
- @param quotas {list[dict]} Normalized AGY quota records.
- @return {float} Maximum used percentage clamped to `>= 0`.
- @satisfies REQ-170

## Symbol Index
|Symbol|Kind|Vis|Lines|Sig|
|---|---|---|---|---|
|`AntigravityProvider`|class|pub|40-174|class AntigravityProvider(BaseProvider)|
|`AntigravityProvider.canonicalize_quota_records`|fn|pub|114-158|def canonicalize_quota_records(cls, quotas: object) -> li...|
|`AntigravityProvider.is_configured`|fn|pub|159-167|def is_configured(self) -> bool|
|`AntigravityProvider.get_config_help`|fn|pub|168-174|def get_config_help(self) -> str|
|`fetch`|fn|pub|180-192|async def fetch(self, window: WindowPeriod = WindowPeriod...|
|`_strip_ansi`|fn|priv|250-260|def _strip_ansi(output: str) -> str|
|`_is_auth_error`|fn|priv|262-273|def _is_auth_error(output: str) -> bool|
|`_parse_tsv_rows`|fn|priv|275-290|def _parse_tsv_rows(output: str) -> list[list[str]]|
|`_find_remaining_percent`|fn|priv|292-293|def _find_remaining_percent(|
|`_extract_quotas`|fn|priv|319-355|def _extract_quotas(cls, output: str) -> list[dict]|
|`_parse_response`|fn|priv|356-357|def _parse_response(|
|`_max_percentage`|fn|priv|399-413|def _max_percentage(quotas: list[dict]) -> float|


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

### class `class WindowPeriod(str, Enum)` : str, Enum (L15-25)
- @brief Define window period component.
- @details Encapsulates window period state and operations for AIBar runtime flows with deterministic behavior and explicit interfaces.
- var `HOUR_5 = "5h"` (L21)
  - @brief Define window period component.
  - @details Encapsulates window period state and operations for AIBar runtime flows with deterministic behavior and explicit interfaces.
- var `DAY_7 = "7d"` (L22)
- var `DAY_30 = "30d"` (L23)

### class `class ProviderName(str, Enum)` : str, Enum (L26-41)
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

### class `class UsageMetrics(BaseModel)` : BaseModel (L42-91)
- @brief Define usage metrics component.
- @details Encapsulates normalized provider usage metrics for AIBar runtime flows. Field `currency_symbol` annotates all monetary fields (`cost`, `remaining`, `limit`, `total_cost`) and defaults to `"$"` when not resolved from API response or provider config. `total_cost` carries the provider all-time API usage total (OpenRouter `data.usage`) when exposed.
- @satisfies CTN-002
- @satisfies REQ-050
- @satisfies REQ-051
- @satisfies REQ-052
- @satisfies REQ-053
- @satisfies REQ-156
- fn `def usage_percent(self) -> float | None` (L68-79)
  - @brief Execute usage percent.
  - @details Applies usage percent logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
  - @return {float | None} Function return value.
- fn `def total_tokens(self) -> int | None` (L81-91)
  - @brief Execute total tokens.
  - @details Applies total tokens logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
  - @return {int | None} Function return value.

### class `class ProviderResult(BaseModel)` : BaseModel (L92-114)
- @brief Define provider result component.
- @details Encapsulates provider result state and operations for AIBar runtime flows with deterministic behavior and explicit interfaces.
- fn `def is_error(self) -> bool` (L106-114)
  - @brief Execute is error.
  - @details Applies is error logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
  - @return {bool} Function return value.

### class `class ProviderError(Exception)` : Exception (L115-122)
- @brief Define provider error component.
- @details Encapsulates provider error state and operations for AIBar runtime flows with deterministic behavior and explicit interfaces.

### class `class AuthenticationError(ProviderError)` : ProviderError (L123-130)
- @brief Define authentication error component.
- @details Encapsulates authentication error state and operations for AIBar runtime flows with deterministic behavior and explicit interfaces.

### class `class RateLimitError(ProviderError)` : ProviderError (L131-138)
- @brief Define rate limit error component.
- @details Encapsulates rate limit error state and operations for AIBar runtime flows with deterministic behavior and explicit interfaces.

### class `class BaseProvider(ABC)` : ABC (L139-189)
- @brief Define base provider component.
- @details Encapsulates base provider state and operations for AIBar runtime flows with deterministic behavior and explicit interfaces.
- fn `async def fetch(self, window: WindowPeriod = WindowPeriod.DAY_7) -> ProviderResult` (L148-155)
  - @brief Execute fetch.
  - @details Applies fetch logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
  - @param window {WindowPeriod} Input parameter `window`.
  - @return {ProviderResult} Function return value.
- fn `def is_configured(self) -> bool` (L157-163)
  - @brief Execute is configured.
  - @details Applies is configured logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
  - @return {bool} Function return value.
- fn `def get_config_help(self) -> str` (L165-171)
  - @brief Execute get config help.
  - @details Applies get config help logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
  - @return {str} Function return value.
- fn `def _make_error_result(` `priv` (L172-173)

## Symbol Index
|Symbol|Kind|Vis|Lines|Sig|
|---|---|---|---|---|
|`WindowPeriod`|class|pub|15-25|class WindowPeriod(str, Enum)|
|`WindowPeriod.HOUR_5`|var|pub|21||
|`WindowPeriod.DAY_7`|var|pub|22||
|`WindowPeriod.DAY_30`|var|pub|23||
|`ProviderName`|class|pub|26-41|class ProviderName(str, Enum)|
|`ProviderName.AGY`|var|pub|32||
|`ProviderName.OPENAI`|var|pub|33||
|`ProviderName.OPENROUTER`|var|pub|34||
|`ProviderName.COPILOT`|var|pub|35||
|`ProviderName.CODEX`|var|pub|36||
|`ProviderName.GEMINIAI`|var|pub|37||
|`ProviderName.ZAI`|var|pub|38||
|`ProviderName.DEEPSEEK`|var|pub|39||
|`UsageMetrics`|class|pub|42-91|class UsageMetrics(BaseModel)|
|`UsageMetrics.usage_percent`|fn|pub|68-79|def usage_percent(self) -> float | None|
|`UsageMetrics.total_tokens`|fn|pub|81-91|def total_tokens(self) -> int | None|
|`ProviderResult`|class|pub|92-114|class ProviderResult(BaseModel)|
|`ProviderResult.is_error`|fn|pub|106-114|def is_error(self) -> bool|
|`ProviderError`|class|pub|115-122|class ProviderError(Exception)|
|`AuthenticationError`|class|pub|123-130|class AuthenticationError(ProviderError)|
|`RateLimitError`|class|pub|131-138|class RateLimitError(ProviderError)|
|`BaseProvider`|class|pub|139-189|class BaseProvider(ABC)|
|`BaseProvider.fetch`|fn|pub|148-155|async def fetch(self, window: WindowPeriod = WindowPeriod...|
|`BaseProvider.is_configured`|fn|pub|157-163|def is_configured(self) -> bool|
|`BaseProvider.get_config_help`|fn|pub|165-171|def get_config_help(self) -> str|
|`BaseProvider._make_error_result`|fn|priv|172-173|def _make_error_result(|


---

# codex.py | Python | 451L | 22 symbols | 10 imports | 36 comments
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

### fn `def _resolve_provider_currency(raw: dict, provider_name: str) -> str` `priv` (L26-38)
- @brief Resolve currency symbol from raw API response or configured provider default.
- @details Delegates to `resolve_currency_symbol` in `aibar.config` (lazy import).
- @param raw {dict} Raw API response dict.
- @param provider_name {str} Provider name key.
- @return {str} Resolved currency symbol.
- @satisfies REQ-050

### class `class CodexCredentials` (L39-104)
- @brief Define codex credentials component.
- @details Encapsulates codex credentials state and operations for AIBar runtime flows with deterministic behavior and explicit interfaces.
- fn `def __init__(  # nosec B107` `priv` (L45-51)
  - @brief Define codex credentials component.
  - @details Encapsulates codex credentials state and operations for AIBar runtime flows with deterministic behavior and explicit interfaces.
- fn `def needs_refresh(self) -> bool` (L69-79)
  - @brief Execute init.
  - @brief Execute needs refresh.
  - @details Applies init logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
  - @details Applies needs refresh logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
  - @param access_token {str} Input parameter `access_token`.
  - @param refresh_token {str} Input parameter `refresh_token`.
  - @param id_token {str} Input parameter `id_token`.
  - @param account_id {str | None} Input parameter `account_id`.
  - @param last_refresh {datetime | None} Input parameter `last_refresh`.
  - @return {None} Function return value.
  - @return {bool} Function return value.
- fn `def from_auth_json(cls, data: dict) -> "CodexCredentials"` (L81-104)
  - @brief Execute from auth json.
  - @details Applies from auth json logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
  - @param data {dict} Input parameter `data`.
  - @return {'CodexCredentials'} Function return value.

### class `class CodexCredentialStore` (L105-194)
- @brief Define codex credential store component.
- @details Encapsulates codex credential store state and operations for AIBar runtime flows with deterministic behavior and explicit interfaces.
- fn `def codex_home(self) -> Path` (L112-121)
  - @brief Execute codex home.
  - @details Applies codex home logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
  - @return {Path} Function return value.
- fn `def auth_file(self) -> Path` (L123-130)
  - @brief Execute auth file.
  - @details Applies auth file logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
  - @return {Path} Function return value.
- fn `def load(self) -> CodexCredentials | None` (L131-169)
  - @brief Execute load.
  - @details Applies load logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
  - @return {CodexCredentials | None} Function return value.
- fn `def save(self, credentials: CodexCredentials) -> None` (L170-194)
  - @brief Execute save.
  - @details Applies save logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
  - @param credentials {CodexCredentials} Input parameter `credentials`.
  - @return {None} Function return value.

### class `class CodexTokenRefresher` (L195-260)
- @brief Define codex token refresher component.
- @details Encapsulates codex token refresher state and operations for AIBar runtime flows with deterministic behavior and explicit interfaces.
- var `REFRESH_URL = "https://auth.openai.com/oauth/token"` (L201)
  - @brief Define codex token refresher component.
  - @details Encapsulates codex token refresher state and operations for AIBar runtime flows with deterministic behavior and explicit interfaces.
- var `CLIENT_ID = "app_EMoamEEZ73f0CkXaXp7hrann"` (L202)
- fn `async def refresh(self, credentials: CodexCredentials) -> CodexCredentials` (L204-260)
  - @brief Execute refresh.
  - @details Applies refresh logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
  - @param credentials {CodexCredentials} Input parameter `credentials`.
  - @return {CodexCredentials} Function return value.
  - @throws {Exception} Propagates explicit raised error states from internal validation or provider operations.

### class `class CodexProvider(BaseProvider)` : BaseProvider (L261-299)
- @brief Define codex provider component.
- @details Encapsulates codex provider state and operations for AIBar runtime flows with deterministic behavior and explicit interfaces.
- var `BASE_URL = "https://chatgpt.com/backend-api"` (L270)
- var `USAGE_PATH = "/wham/usage"` (L271)
- fn `def __init__(self, credentials: CodexCredentials | None = None) -> None` `priv` (L273-283)
  - @brief Execute init.
  - @details Applies init logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
  - @param credentials {CodexCredentials | None} Input parameter `credentials`.
  - @return {None} Function return value.
- fn `def is_configured(self) -> bool` (L284-291)
  - @brief Execute is configured.
  - @details Applies is configured logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
  - @return {bool} Function return value.
- fn `def get_config_help(self) -> str` (L292-299)
  - @brief Execute get config help.
  - @details Applies get config help logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
  - @return {str} Function return value.

### fn `async def fetch(self, window: WindowPeriod = WindowPeriod.DAY_7) -> ProviderResult` (L311-399)
- @brief Execute fetch.
- @details Applies fetch logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
- @param window {WindowPeriod} Input parameter `window`.
- @return {ProviderResult} Function return value.
- @throws {Exception} Propagates explicit raised error states from internal validation or provider operations.

### fn `def _parse_response(self, data: dict, window: WindowPeriod) -> ProviderResult` `priv` (L400-451)
- @brief Execute parse response.
- @details Applies parse response logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
- @param data {dict} Input parameter `data`.
- @param window {WindowPeriod} Input parameter `window`.
- @return {ProviderResult} Function return value.

## Symbol Index
|Symbol|Kind|Vis|Lines|Sig|
|---|---|---|---|---|
|`_resolve_provider_currency`|fn|priv|26-38|def _resolve_provider_currency(raw: dict, provider_name: ...|
|`CodexCredentials`|class|pub|39-104|class CodexCredentials|
|`CodexCredentials.__init__`|fn|priv|45-51|def __init__(  # nosec B107|
|`CodexCredentials.needs_refresh`|fn|pub|69-79|def needs_refresh(self) -> bool|
|`CodexCredentials.from_auth_json`|fn|pub|81-104|def from_auth_json(cls, data: dict) -> "CodexCredentials"|
|`CodexCredentialStore`|class|pub|105-194|class CodexCredentialStore|
|`CodexCredentialStore.codex_home`|fn|pub|112-121|def codex_home(self) -> Path|
|`CodexCredentialStore.auth_file`|fn|pub|123-130|def auth_file(self) -> Path|
|`CodexCredentialStore.load`|fn|pub|131-169|def load(self) -> CodexCredentials | None|
|`CodexCredentialStore.save`|fn|pub|170-194|def save(self, credentials: CodexCredentials) -> None|
|`CodexTokenRefresher`|class|pub|195-260|class CodexTokenRefresher|
|`CodexTokenRefresher.REFRESH_URL`|var|pub|201||
|`CodexTokenRefresher.CLIENT_ID`|var|pub|202||
|`CodexTokenRefresher.refresh`|fn|pub|204-260|async def refresh(self, credentials: CodexCredentials) ->...|
|`CodexProvider`|class|pub|261-299|class CodexProvider(BaseProvider)|
|`CodexProvider.BASE_URL`|var|pub|270||
|`CodexProvider.USAGE_PATH`|var|pub|271||
|`CodexProvider.__init__`|fn|priv|273-283|def __init__(self, credentials: CodexCredentials | None =...|
|`CodexProvider.is_configured`|fn|pub|284-291|def is_configured(self) -> bool|
|`CodexProvider.get_config_help`|fn|pub|292-299|def get_config_help(self) -> str|
|`fetch`|fn|pub|311-399|async def fetch(self, window: WindowPeriod = WindowPeriod...|
|`_parse_response`|fn|priv|400-451|def _parse_response(self, data: dict, window: WindowPerio...|


---

# copilot.py | Python | 602L | 30 symbols | 15 imports | 32 comments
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

### fn `def _resolve_provider_currency(raw: dict, provider_name: str) -> str` `priv` (L28-40)
- @brief Resolve currency symbol from raw API response or configured provider default.
- @details Delegates to `resolve_currency_symbol` in `aibar.config` (lazy import).
- @param raw {dict} Raw API response dict.
- @param provider_name {str} Provider name key.
- @return {str} Resolved currency symbol.
- @satisfies REQ-050

### class `class CopilotDeviceFlow` (L41-133)
- @brief Define copilot device flow component.
- @details Encapsulates copilot device flow state and operations for AIBar runtime flows with deterministic behavior and explicit interfaces.
- var `CLIENT_ID = "Iv1.b507a08c87ecfe98"` (L48)
- var `SCOPES = "read:user"` (L49)
- var `DEVICE_CODE_URL = "https://github.com/login/device/code"` (L51)
- var `TOKEN_URL = "https://github.com/login/oauth/access_token"  # nosec B105` (L52)
- fn `async def request_device_code(self) -> dict[str, Any]` (L54-80)
  - @brief Execute request device code.
  - @details Applies request device code logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
  - @return {dict[str, Any]} Function return value.
  - @throws {Exception} Propagates explicit raised error states from internal validation or provider operations.
- fn `async def poll_for_token(self, device_code: str, interval: int = 5) -> str` (L81-133)
  - @brief Execute poll for token.
  - @details Applies poll for token logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
  - @param device_code {str} Input parameter `device_code`.
  - @param interval {int} Input parameter `interval`.
  - @return {str} Function return value.
  - @throws {Exception} Propagates explicit raised error states from internal validation or provider operations.

### class `class CopilotCredentialStore` (L134-179)
- @brief Define copilot credential store component.
- @details Encapsulates copilot credential store state and operations for AIBar runtime flows with deterministic behavior and explicit interfaces.
- var `CONFIG_DIR = Path.home() / ".config" / "aibar"` (L140)
  - @brief Define copilot credential store component.
  - @details Encapsulates copilot credential store state and operations for AIBar runtime flows with deterministic behavior and explicit interfaces.
- var `CREDS_FILE = CONFIG_DIR / "copilot.json"` (L141)
- fn `def load_token(self) -> str | None` (L143-164)
  - @brief Resolve the stored Copilot API token.
  - @details Applies two-step precedence with O(1) filesystem access per step: (1) `GITHUB_TOKEN` environment variable, (2) `access_token` field in `~/.config/aibar/copilot.json`. Unreadable or malformed JSON files normalize to no token. Time complexity O(1); space complexity O(1).
  - @return {str | None} Resolved token or None when unavailable.
- fn `def save_token(self, token: str) -> None` (L165-179)
  - @brief Execute save token.
  - @details Applies save token logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
  - @param token {str} Input parameter `token`.
  - @return {None} Function return value.

### class `class CopilotProvider(BaseProvider)` : BaseProvider (L180-220)
- @brief Define copilot provider component.
- @details Encapsulates copilot provider state and operations for AIBar runtime flows with deterministic behavior and explicit interfaces.
- var `USAGE_URL = "https://api.github.com/copilot_internal/user"` (L187)
  - @brief Define copilot provider component.
  - @details Encapsulates copilot provider state and operations for AIBar runtime flows with deterministic behavior and explicit interfaces.
- var `EDITOR_VERSION = "vscode/1.96.2"` (L190)
- var `PLUGIN_VERSION = "copilot-chat/0.26.7"` (L191)
- var `USER_AGENT = "GitHubCopilotChat/0.26.7"` (L192)
- var `API_VERSION = "2025-04-01"` (L193)
- fn `def __init__(self, token: str | None = None) -> None` `priv` (L195-204)
  - @brief Execute init.
  - @details Applies init logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
  - @param token {str | None} Input parameter `token`.
  - @return {None} Function return value.
- fn `def is_configured(self) -> bool` (L205-212)
  - @brief Execute is configured.
  - @details Applies is configured logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
  - @return {bool} Function return value.
- fn `def get_config_help(self) -> str` (L213-220)
  - @brief Execute get config help.
  - @details Applies get config help logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
  - @return {str} Function return value.

### fn `async def fetch(self, window: WindowPeriod = WindowPeriod.DAY_7) -> ProviderResult` (L230-308)
- @brief Execute fetch.
- @details Applies fetch logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
- @param window {WindowPeriod} Input parameter `window`.
- @return {ProviderResult} Function return value.
- @throws {Exception} Propagates explicit raised error states from internal validation or provider operations.

### fn `def _parse_response(self, data: dict, window: WindowPeriod) -> ProviderResult` `priv` (L309-508)
- @brief Normalize Copilot quota payload to ProviderResult.
- @details Resolves quota snapshot fields and computes Copilot premium-request overage from normalized `remaining` semantics: when `remaining >= 0`, overage is `0`; when `remaining < 0`, overage is `-remaining`. Computes `premium_requests_extra_cost = premium_requests_extra * copilot_extra_premium_request_cost`, sets `metrics.cost` to the computed overage monetary value (fallback `0.0`), and persists normalized premium-overage fields in `raw` for CLI and GNOME rendering.
- @param data {dict} Raw Copilot API JSON payload.
- @param window {WindowPeriod} Effective window (`30d` for Copilot).
- @return {ProviderResult} Normalized provider result payload.
- @satisfies REQ-012
- @satisfies REQ-116
- @satisfies REQ-117
- @satisfies REQ-118

### fn `def _coerce_float(value: Any) -> float | None` `priv` (L328-342)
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

### fn `def _first_numeric(snapshot: dict[str, Any], keys: tuple[str, ...]) -> float | None` `priv` (L343-358)
- @brief Resolve first available numeric field from snapshot keys.
- @details Scans keys in order and returns the first finite numeric value.
- @param snapshot {dict[str, Any]} Snapshot payload mapping.
- @param keys {tuple[str, ...]} Candidate key sequence.
- @return {float | None} First parsed float value or None.

### fn `def _get_snapshot(key_camel: str, key_snake: str) -> dict` `priv` (L359-367)
- @brief Resolve one quota snapshot object by camel/snake aliases.
- @param key_camel {str} CamelCase snapshot key.
- @param key_snake {str} snake_case snapshot key.
- @return {dict} Snapshot mapping or empty dict.

### fn `def _extract_quota_data(snapshot: dict) -> tuple[float | None, float | None]` `priv` (L368-392)
- @brief Extract remaining and limit values from one quota snapshot.
- @details Prefers entitlement/remaining numeric values and falls back to percentage-normalized `(remaining_percent, 100.0)` representation.
- @param snapshot {dict} Snapshot payload mapping.
- @return {tuple[float | None, float | None]} Tuple `(remaining, limit)`.

### fn `def _extract_premium_request_dimensions(` `priv` (L393-394)

### fn `async def login(self) -> str` (L572-602)
- @brief Execute login.
- @details Applies login logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
- @return {str} Function return value.

## Symbol Index
|Symbol|Kind|Vis|Lines|Sig|
|---|---|---|---|---|
|`_resolve_provider_currency`|fn|priv|28-40|def _resolve_provider_currency(raw: dict, provider_name: ...|
|`CopilotDeviceFlow`|class|pub|41-133|class CopilotDeviceFlow|
|`CopilotDeviceFlow.CLIENT_ID`|var|pub|48||
|`CopilotDeviceFlow.SCOPES`|var|pub|49||
|`CopilotDeviceFlow.DEVICE_CODE_URL`|var|pub|51||
|`CopilotDeviceFlow.TOKEN_URL`|var|pub|52||
|`CopilotDeviceFlow.request_device_code`|fn|pub|54-80|async def request_device_code(self) -> dict[str, Any]|
|`CopilotDeviceFlow.poll_for_token`|fn|pub|81-133|async def poll_for_token(self, device_code: str, interval...|
|`CopilotCredentialStore`|class|pub|134-179|class CopilotCredentialStore|
|`CopilotCredentialStore.CONFIG_DIR`|var|pub|140||
|`CopilotCredentialStore.CREDS_FILE`|var|pub|141||
|`CopilotCredentialStore.load_token`|fn|pub|143-164|def load_token(self) -> str | None|
|`CopilotCredentialStore.save_token`|fn|pub|165-179|def save_token(self, token: str) -> None|
|`CopilotProvider`|class|pub|180-220|class CopilotProvider(BaseProvider)|
|`CopilotProvider.USAGE_URL`|var|pub|187||
|`CopilotProvider.EDITOR_VERSION`|var|pub|190||
|`CopilotProvider.PLUGIN_VERSION`|var|pub|191||
|`CopilotProvider.USER_AGENT`|var|pub|192||
|`CopilotProvider.API_VERSION`|var|pub|193||
|`CopilotProvider.__init__`|fn|priv|195-204|def __init__(self, token: str | None = None) -> None|
|`CopilotProvider.is_configured`|fn|pub|205-212|def is_configured(self) -> bool|
|`CopilotProvider.get_config_help`|fn|pub|213-220|def get_config_help(self) -> str|
|`fetch`|fn|pub|230-308|async def fetch(self, window: WindowPeriod = WindowPeriod...|
|`_parse_response`|fn|priv|309-508|def _parse_response(self, data: dict, window: WindowPerio...|
|`_coerce_float`|fn|priv|328-342|def _coerce_float(value: Any) -> float | None|
|`_first_numeric`|fn|priv|343-358|def _first_numeric(snapshot: dict[str, Any], keys: tuple[...|
|`_get_snapshot`|fn|priv|359-367|def _get_snapshot(key_camel: str, key_snake: str) -> dict|
|`_extract_quota_data`|fn|priv|368-392|def _extract_quota_data(snapshot: dict) -> tuple[float | ...|
|`_extract_premium_request_dimensions`|fn|priv|393-394|def _extract_premium_request_dimensions(|
|`login`|fn|pub|572-602|async def login(self) -> str|


---

# deepseek.py | Python | 280L | 10 symbols | 6 imports | 10 comments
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
from aibar.config import get_api_call_timeout_seconds
from aibar.config import resolve_currency_symbol
```

## Definitions

### class `class DeepSeekProvider(BaseProvider)` : BaseProvider (L27-80)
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
- fn `def __init__(self, api_key: str | None = None) -> None` `priv` (L45-62)
  - @brief Initialize DeepSeek provider with optional explicit API key.
  - @details When `api_key` is provided it takes precedence; otherwise the key is resolved from `Config.get_token(ProviderName.DEEPSEEK)` using the `DEEPSEEK_API_KEY` environment variable -> `~/.config/aibar/env` precedence chain.
  - @param api_key {str | None} Optional explicit DeepSeek API key.
  - @return {None} Function return value.
  - @satisfies REQ-240
- fn `def is_configured(self) -> bool` (L63-70)
  - @brief Report whether the DeepSeek API key is available.
  - @return {bool} True when a non-empty API key is resolved.
  - @satisfies REQ-240
- fn `def get_config_help(self) -> str` (L71-80)
  - @brief Render DeepSeek configuration guidance.
  - @details Documents that the inference API key authorizes the balance endpoint only, so no aggregated per-key usage report is available.
  - @return {str} Human-readable configuration help text.
  - @satisfies REQ-250

### fn `async def fetch(self, window: WindowPeriod = WindowPeriod.DAY_7) -> ProviderResult` (L90-177)
- @brief Fetch DeepSeek account balance data.
- @details Ignores the requested window because the balance document describes the whole account and the provider is a fixed-window provider with effective window `30d`. Maps HTTP 401 to `AuthenticationError`, HTTP 429 to a rate-limit error result carrying normalized `retry_after_seconds`, and any other non-200 status to a provider error result.
- @param window {WindowPeriod} Requested window (ignored; effective window is `30d`).
- @return {ProviderResult} Normalized DeepSeek balance result.
- @throws {AuthenticationError} When the API key is rejected (HTTP 401).
- @throws {ProviderError} When the request fails unexpectedly.
- @satisfies REQ-239
- @satisfies REQ-243
- @satisfies REQ-247

### fn `def _parse_response(self, data: dict, window: WindowPeriod) -> ProviderResult` `priv` (L178-222)
- @brief Project the DeepSeek balance document into a provider result.
- @details Normalizes `balance_infos[]` entries into `raw.deepseek_balance_infos` records carrying the raw currency code, the resolved currency symbol, and the total/granted/topped-up balances. `metrics.remaining` receives the preferred record total balance while `limit`, `cost`, `total_cost`, `reset_at`, and every usage counter stay unset because the endpoint exposes no quota or usage basis.
- @param data {dict} Raw DeepSeek balance API response document.
- @param window {WindowPeriod} Effective window (always `30d`).
- @return {ProviderResult} Normalized DeepSeek balance result.
- @satisfies REQ-241
- @satisfies REQ-242
- @satisfies REQ-246

### fn `def _normalize_balance_infos(` `priv` (L223-224)

### fn `def _to_optional_float(value: object) -> float | None` `priv` `@staticmethod` (L264-280)
- @brief Convert one API numeric field to float preserving missing values.
- @details Accepts numbers and numeric strings because the DeepSeek balance endpoint serializes balances as decimal strings. Returns None for absent, non-numeric, and non-finite values.
- @param value {object} Raw candidate value from the balance payload.
- @return {float | None} Parsed finite float or None when unavailable.
- @satisfies REQ-241

## Symbol Index
|Symbol|Kind|Vis|Lines|Sig|
|---|---|---|---|---|
|`DeepSeekProvider`|class|pub|27-80|class DeepSeekProvider(BaseProvider)|
|`DeepSeekProvider.BALANCE_URL`|var|pub|42||
|`DeepSeekProvider.TOKEN_ENV_VAR`|var|pub|43||
|`DeepSeekProvider.__init__`|fn|priv|45-62|def __init__(self, api_key: str | None = None) -> None|
|`DeepSeekProvider.is_configured`|fn|pub|63-70|def is_configured(self) -> bool|
|`DeepSeekProvider.get_config_help`|fn|pub|71-80|def get_config_help(self) -> str|
|`fetch`|fn|pub|90-177|async def fetch(self, window: WindowPeriod = WindowPeriod...|
|`_parse_response`|fn|priv|178-222|def _parse_response(self, data: dict, window: WindowPerio...|
|`_normalize_balance_infos`|fn|priv|223-224|def _normalize_balance_infos(|
|`_to_optional_float`|fn|priv|264-280|def _to_optional_float(value: object) -> float | None|


---

# geminiai.py | Python | 957L | 41 symbols | 19 imports | 48 comments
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
from aibar.config import load_runtime_config
from aibar.config import load_runtime_config
from aibar.config import resolve_currency_symbol
```

## Definitions

- var `GEMINIAI_SERVICE_ACCOUNT_PATH = Path.home() / ".config" / "aibar" / "geminiai_service_account.json"` (L42)
- var `GEMINIAI_PROJECT_ID_ENV_VAR = "GEMINIAI_PROJECT_ID"` (L43)
- var `DEFAULT_BILLING_DATASET_ID = "billing_data"` (L44)
- var `BILLING_TABLE_PREFIX = "gcp_billing_export_v1_"` (L45)
### fn `def _to_rfc3339_utc(value: datetime) -> str` `priv` (L92-103)
- @brief Convert datetime to RFC3339 UTC string accepted by Google APIs.
- @details Normalizes timezone awareness and strips microseconds to produce stable API query timestamps.
- @param value {datetime} Input datetime value.
- @return {str} RFC3339 UTC timestamp (e.g. `2026-03-08T11:00:00Z`).
- @satisfies REQ-064
- @satisfies REQ-065

### fn `def _extract_http_status(error: HttpError) -> int` `priv` (L104-124)
- @brief Extract integer HTTP status from Google API HttpError.
- @details Returns `0` when status is unavailable to preserve deterministic error payload shape.
- @param error {HttpError} Google API exception.
- @return {int} HTTP status code or `0`.

### fn `def _extract_retry_after_seconds(error: HttpError) -> float` `priv` (L125-148)
- @brief Extract retry-after seconds from HttpError response headers.
- @details Reads `retry-after` case-insensitively and normalizes invalid values to `0.0`.
- @param error {HttpError} Google API exception.
- @return {float} Non-negative retry-after delay in seconds.

### fn `def _has_retry_after_header(error: HttpError) -> bool` `priv` (L149-165)
- @brief Detect Retry-After header presence in Google HttpError response.
- @details Evaluates case-insensitive `retry-after` header availability using `HttpError.resp.get(...)` access without parsing numeric values.
- @param error {HttpError} Google API exception.
- @return {bool} True when Retry-After header exists.

### fn `def _extract_google_api_status(error: GoogleAPICallError) -> int` `priv` (L166-186)
- @brief Extract HTTP-like status code from Google API Core exceptions.
- @details Normalizes exception `code` payloads to integer status values and returns `0` when status is unavailable.
- @param error {GoogleAPICallError} Google API Core exception.
- @return {int} Status code or `0`.

### fn `def _is_scope_insufficient_error(error: Exception) -> bool` `priv` (L187-210)
- @brief Determine whether exception payload indicates authentication scope insufficiency.
- @details Matches Google API error reason `ACCESS_TOKEN_SCOPE_INSUFFICIENT` and equivalent human-readable messages.
- @param error {Exception} Exception to inspect.
- @return {bool} True when the error indicates insufficient authentication scopes.

### class `class GeminiAIWindowRange` `@dataclass(frozen=True)` (L212-221)
- @brief Immutable time-range descriptor for one GeminiAI fetch window.
- @details Encodes start and end UTC timestamps used for Monitoring API queries.

### class `class GeminiAICredentialStore` (L222-338)
- @brief Service-account credential persistence and validation helper for GeminiAI.
- @details Manages service-account key JSON validation, verbatim key-file persistence, project-id extraction, and scoped Google credential construction.
- fn `def __init__(` `priv` (L229-231)
  - @brief Service-account credential persistence and validation helper for GeminiAI.
  - @details Manages service-account key JSON validation, verbatim key-file
persistence, project-id extraction, and scoped Google credential construction.
- fn `def _ensure_config_dir(self) -> None` `priv` (L240-246)
  - @brief Initialize credential store with optional custom file path.
  - @brief Create parent directories for the service-account key file when missing.
  - @param service_account_path {Path | None} Optional service-account key path.
  - @return {None} Function return value.
  - @return {None} Function return value.
- fn `def has_service_account(self) -> bool` (L247-255)
  - @brief Check whether a persisted service-account key document exists.
  - @return {bool} True when the service-account key file exists.
  - @satisfies REQ-258
  - @satisfies REQ-263
- fn `def validate_service_account_payload(self, payload: dict[str, Any]) -> dict[str, Any]` (L256-280)
  - @brief Validate a Google service-account key payload.
  - @details Enforces the `type=service_account` marker and the non-empty `project_id`, `private_key`, and `client_email` fields required to build `google.oauth2.service_account.Credentials`.
  - @param payload {dict[str, Any]} Decoded JSON payload to validate.
  - @return {dict[str, Any]} Normalized payload.
  - @throws {ValueError} When the payload is not a JSON object or required fields are missing or malformed.
  - @satisfies REQ-257
- fn `def save_service_account(self, payload: dict[str, Any]) -> None` (L281-295)
  - @brief Persist validated service-account key JSON to disk.
  - @param payload {dict[str, Any]} Decoded service-account key payload.
  - @return {None} Function return value.
  - @throws {ValueError} When the payload fails service-account validation.
  - @satisfies REQ-257
- fn `def load_service_account_project_id(self) -> str | None` (L296-314)
  - @brief Read the `project_id` field from the persisted service-account key.
  - @return {str | None} Project identifier or None when absent or unreadable.
  - @satisfies REQ-260
- fn `def load_service_account_credentials(` (L315-317)

### class `class GeminiAIProvider(BaseProvider)` : BaseProvider (L339-418)
- @brief GeminiAI usage provider backed by Monitoring and BigQuery APIs.
- @details Retrieves Generative Language API usage counters and status telemetry from Cloud Monitoring, retrieves latest-available billing-period costs from BigQuery export, then maps data into AIBar `ProviderResult` models.
- var `SERVICE_FILTER = 'resource.labels.service="generativelanguage.googleapis.com"'` (L349)
  - @brief GeminiAI usage provider backed by Monitoring and BigQuery APIs.
  - @details Retrieves Generative Language API usage counters and status telemetry
from Cloud Monitoring, retrieves latest-available billing-period costs from BigQuery export,
then maps data into AIBar `ProviderResult` models.
- var `REQUEST_COUNT_FILTER = REQUEST_COUNT_FILTERS[0]` (L359)
- var `LATENCY_FILTER = (` (L375)
- var `ERROR_FILTER = (` (L378)
- fn `def __init__(` `priv` (L384-387)
- fn `def is_configured(self) -> bool` (L398-410)
  - @brief Initialize GeminiAI provider with optional overrides.
  - @brief Check whether GeminiAI provider has required auth and project metadata.
  - @details Reports configured only when the project id resolves and the persisted service-account key document exists.
  - @param credential_store {GeminiAICredentialStore | None} Optional credential store.
  - @param project_id {str | None} Optional project id override.
  - @return {None} Function return value.
  - @return {bool} True when project id and service-account credentials are available.
  - @satisfies REQ-263
- fn `def get_config_help(self) -> str` (L411-418)
  - @brief Return setup guidance for GeminiAI service-account configuration.
  - @return {str} Provider-specific setup instructions.

### fn `async def fetch(self, window: WindowPeriod = WindowPeriod.DAY_7) -> ProviderResult` (L430-457)
- @brief Fetch GeminiAI monitoring usage metrics for one window.
- @details Executes synchronous Google API calls in a worker thread and returns normalized provider metrics. HTTP 429 responses are normalized as rate-limit provider error payloads with retry-after metadata.
- @param window {WindowPeriod} Requested window period.
- @return {ProviderResult} Provider result payload.
- @throws {AuthenticationError} When service-account credentials are invalid.

### fn `def _load_fetch_credentials(self) -> AuthCredentials | None` `priv` (L458-468)
- @brief Resolve fetch credentials from the persisted service-account key.
- @details Service-account credentials are the single supported GeminiAI authentication source; no user OAuth fallback exists.
- @return {Credentials | None} Service-account credentials or None when unavailable.
- @satisfies REQ-258
- @satisfies REQ-264

### fn `def _fetch_sync(self, window: WindowPeriod) -> ProviderResult` `priv` (L469-643)
- @brief Execute blocking Google API retrieval flow for GeminiAI metrics.
- @param window {WindowPeriod} Requested window period.
- @return {ProviderResult} Normalized provider result.
- @throws {AuthenticationError} When credentials are missing/invalid.
- @throws {ProviderError} On non-auth API failures.

### fn `def _build_window_range(self, window: WindowPeriod) -> GeminiAIWindowRange` `priv` (L644-662)
- @brief Build current-month UTC interval used for Monitoring queries.
- @details Uses `[UTC month start, current UTC time]` to align Monitoring usage aggregation with current-month GeminiAI billing semantics.
- @param window {WindowPeriod} Requested window period (ignored by interval policy).
- @return {GeminiAIWindowRange} Start/end UTC timestamps.
- @satisfies REQ-098

### fn `def _resolve_project_id(self) -> str | None` `priv` (L663-683)
- @brief Resolve project id from override, env, runtime config, or service-account key.
- @return {str | None} Project id or None when unresolved.
- @satisfies REQ-260

### fn `def _resolve_billing_dataset(self) -> str` `priv` (L684-700)
- @brief Resolve billing dataset id from runtime configuration.
- @details Uses `RuntimeConfig.billing_data` and falls back to `DEFAULT_BILLING_DATASET_ID` when configuration is empty.
- @return {str} BigQuery billing dataset id.
- @satisfies REQ-005
- @satisfies REQ-064

### fn `def _build_monitoring_service(self, credentials: AuthCredentials) -> Any` `priv` (L701-708)
- @brief Build Google Cloud Monitoring API client.
- @param credentials {AuthCredentials} Service-account credentials.
- @return {Any} Monitoring service client.

### fn `def _build_bigquery_client(` `priv` (L709-712)

### fn `def _discover_billing_table_id(` `priv` (L725-729)
- @brief Build BigQuery client for GeminiAI billing export queries.
- @param credentials {AuthCredentials} Service-account credentials with
BigQuery read scope.
- @param project_id {str} Google Cloud project id.
- @return {bigquery.Client} BigQuery API client.
- @satisfies REQ-056
- @satisfies REQ-065

### fn `def _query_current_month_billing_cost(` `priv` (L755-760)
- @brief Discover billing export table id in configured billing dataset.
- @details Lists dataset tables and selects the first lexicographically sorted
id that starts with `gcp_billing_export_v1_`.
- @param bigquery_client {bigquery.Client} BigQuery client.
- @param project_id {str} Google Cloud project id.
- @param dataset_id {str} BigQuery dataset id configured by setup.
- @return {str} Billing export table id.
- @throws {ProviderError} When billing export table is unavailable.
- @satisfies REQ-064

### fn `def _coerce_float(self, value: Any) -> float` `priv` (L803-822)
- @brief Query latest-available invoice-month billing costs grouped by service.
- @brief Convert numeric BigQuery row field values to float.
- @details Uses explicit projection and latest invoice-month selection
(`MAX(invoice.month)`), with fallback to current-month `usage_start_time`
filter when invoice month data is unavailable.
- @param bigquery_client {bigquery.Client} BigQuery client.
- @param project_id {str} Google Cloud project id.
- @param billing_dataset {str} BigQuery dataset id configured by setup.
- @param table_id {str} Billing export table id.
- @param value {Any} Numeric row value.
- @return {tuple[list[dict[str, float | str]], float]} Per-service aggregates and
total net monthly cost.
- @return {float} Parsed float value or `0.0` when value is invalid.
- @satisfies REQ-057
- @satisfies REQ-065

### fn `def _query_monitoring_metric(` `priv` (L823-830)

### fn `def _sum_time_series_values(self, response: dict[str, Any]) -> float | None` `priv` (L869-921)
- @brief Query Monitoring time-series metric and aggregate point values.
- @brief Sum numeric point values in Monitoring `timeSeries` payload.
- @details Returns None when metric is unavailable and `allow_missing=True`.
- @param monitoring_service {Any} Monitoring client.
- @param project_id {str} Google Cloud project id.
- @param metric_filter {str} Monitoring filter expression.
- @param start_time {datetime} Query range start.
- @param end_time {datetime} Query range end.
- @param allow_missing {bool} Allow 400/404 as non-fatal missing metric.
- @param response {dict[str, Any]} Monitoring API response.
- @return {tuple[float | None, dict[str, Any]]} Aggregated value and raw response.
- @return {float | None} Aggregated numeric value or None when no points exist.
- @throws {HttpError} For non-missing API errors.

### fn `def _build_metrics(` `priv` (L922-927)

## Symbol Index
|Symbol|Kind|Vis|Lines|Sig|
|---|---|---|---|---|
|`GEMINIAI_SERVICE_ACCOUNT_PATH`|var|pub|42||
|`GEMINIAI_PROJECT_ID_ENV_VAR`|var|pub|43||
|`DEFAULT_BILLING_DATASET_ID`|var|pub|44||
|`BILLING_TABLE_PREFIX`|var|pub|45||
|`_to_rfc3339_utc`|fn|priv|92-103|def _to_rfc3339_utc(value: datetime) -> str|
|`_extract_http_status`|fn|priv|104-124|def _extract_http_status(error: HttpError) -> int|
|`_extract_retry_after_seconds`|fn|priv|125-148|def _extract_retry_after_seconds(error: HttpError) -> float|
|`_has_retry_after_header`|fn|priv|149-165|def _has_retry_after_header(error: HttpError) -> bool|
|`_extract_google_api_status`|fn|priv|166-186|def _extract_google_api_status(error: GoogleAPICallError)...|
|`_is_scope_insufficient_error`|fn|priv|187-210|def _is_scope_insufficient_error(error: Exception) -> bool|
|`GeminiAIWindowRange`|class|pub|212-221|class GeminiAIWindowRange|
|`GeminiAICredentialStore`|class|pub|222-338|class GeminiAICredentialStore|
|`GeminiAICredentialStore.__init__`|fn|priv|229-231|def __init__(|
|`GeminiAICredentialStore._ensure_config_dir`|fn|priv|240-246|def _ensure_config_dir(self) -> None|
|`GeminiAICredentialStore.has_service_account`|fn|pub|247-255|def has_service_account(self) -> bool|
|`GeminiAICredentialStore.validate_service_account_payload`|fn|pub|256-280|def validate_service_account_payload(self, payload: dict[...|
|`GeminiAICredentialStore.save_service_account`|fn|pub|281-295|def save_service_account(self, payload: dict[str, Any]) -...|
|`GeminiAICredentialStore.load_service_account_project_id`|fn|pub|296-314|def load_service_account_project_id(self) -> str | None|
|`GeminiAICredentialStore.load_service_account_credentials`|fn|pub|315-317|def load_service_account_credentials(|
|`GeminiAIProvider`|class|pub|339-418|class GeminiAIProvider(BaseProvider)|
|`GeminiAIProvider.SERVICE_FILTER`|var|pub|349||
|`GeminiAIProvider.REQUEST_COUNT_FILTER`|var|pub|359||
|`GeminiAIProvider.LATENCY_FILTER`|var|pub|375||
|`GeminiAIProvider.ERROR_FILTER`|var|pub|378||
|`GeminiAIProvider.__init__`|fn|priv|384-387|def __init__(|
|`GeminiAIProvider.is_configured`|fn|pub|398-410|def is_configured(self) -> bool|
|`GeminiAIProvider.get_config_help`|fn|pub|411-418|def get_config_help(self) -> str|
|`fetch`|fn|pub|430-457|async def fetch(self, window: WindowPeriod = WindowPeriod...|
|`_load_fetch_credentials`|fn|priv|458-468|def _load_fetch_credentials(self) -> AuthCredentials | None|
|`_fetch_sync`|fn|priv|469-643|def _fetch_sync(self, window: WindowPeriod) -> ProviderRe...|
|`_build_window_range`|fn|priv|644-662|def _build_window_range(self, window: WindowPeriod) -> Ge...|
|`_resolve_project_id`|fn|priv|663-683|def _resolve_project_id(self) -> str | None|
|`_resolve_billing_dataset`|fn|priv|684-700|def _resolve_billing_dataset(self) -> str|
|`_build_monitoring_service`|fn|priv|701-708|def _build_monitoring_service(self, credentials: AuthCred...|
|`_build_bigquery_client`|fn|priv|709-712|def _build_bigquery_client(|
|`_discover_billing_table_id`|fn|priv|725-729|def _discover_billing_table_id(|
|`_query_current_month_billing_cost`|fn|priv|755-760|def _query_current_month_billing_cost(|
|`_coerce_float`|fn|priv|803-822|def _coerce_float(self, value: Any) -> float|
|`_query_monitoring_metric`|fn|priv|823-830|def _query_monitoring_metric(|
|`_sum_time_series_values`|fn|priv|869-921|def _sum_time_series_values(self, response: dict[str, Any...|
|`_build_metrics`|fn|priv|922-927|def _build_metrics(|


---

# openai_usage.py | Python | 246L | 12 symbols | 8 imports | 16 comments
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

### class `class OpenAIUsageProvider(BaseProvider)` : BaseProvider (L23-61)
- @brief Define open a i usage provider component.
- @details Encapsulates open a i usage provider state and operations for AIBar runtime flows with deterministic behavior and explicit interfaces.
- var `BASE_URL = "https://api.openai.com/v1/organization"` (L30)
  - @brief Define open a i usage provider component.
  - @details Encapsulates open a i usage provider state and operations for AIBar runtime flows with deterministic behavior and explicit interfaces.
- var `TOKEN_ENV_VAR = "OPENAI_ADMIN_KEY"  # nosec B105` (L31)
- fn `def __init__(self, api_key: str | None = None) -> None` `priv` (L33-45)
  - @brief Execute init.
  - @details Applies init logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
  - @param api_key {str | None} Input parameter `api_key`.
  - @return {None} Function return value.
- fn `def is_configured(self) -> bool` (L46-53)
  - @brief Execute is configured.
  - @details Applies is configured logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
  - @return {bool} Function return value.
- fn `def get_config_help(self) -> str` (L54-61)
  - @brief Execute get config help.
  - @details Applies get config help logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
  - @return {str} Function return value.

### fn `def _get_time_range(self, window: WindowPeriod) -> tuple[int, int]` `priv` (L68-79)
- @brief Execute get time range.
- @details Applies get time range logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
- @param window {WindowPeriod} Input parameter `window`.
- @return {tuple[int, int]} Function return value.

### fn `async def fetch(self, window: WindowPeriod = WindowPeriod.DAY_7) -> ProviderResult` (L80-119)
- @brief Execute fetch.
- @details Applies fetch logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
- @param window {WindowPeriod} Input parameter `window`.
- @return {ProviderResult} Function return value.
- @throws {Exception} Propagates explicit raised error states from internal validation or provider operations.

### fn `async def _fetch_usage(` `priv` (L120-125)

### fn `async def _fetch_costs(` `priv` (L148-153)
- @brief Execute fetch usage.
- @details Applies fetch usage logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
- @param client {httpx.AsyncClient} Input parameter `client`.
- @param headers {dict} Input parameter `headers`.
- @param start_time {int} Input parameter `start_time`.
- @param end_time {int} Input parameter `end_time`.
- @return {dict} Function return value.

### fn `def _check_response(self, response: httpx.Response) -> None` `priv` (L176-192)
- @brief Execute fetch costs.
- @brief Execute check response.
- @details Applies fetch costs logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
- @details Applies check response logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
- @param client {httpx.AsyncClient} Input parameter `client`.
- @param headers {dict} Input parameter `headers`.
- @param start_time {int} Input parameter `start_time`.
- @param end_time {int} Input parameter `end_time`.
- @param response {httpx.Response} Input parameter `response`.
- @return {dict} Function return value.
- @return {None} Function return value.
- @throws {Exception} Propagates explicit raised error states from internal validation or provider operations.

### fn `def _build_result(` `priv` (L193-194)

## Symbol Index
|Symbol|Kind|Vis|Lines|Sig|
|---|---|---|---|---|
|`OpenAIUsageProvider`|class|pub|23-61|class OpenAIUsageProvider(BaseProvider)|
|`OpenAIUsageProvider.BASE_URL`|var|pub|30||
|`OpenAIUsageProvider.TOKEN_ENV_VAR`|var|pub|31||
|`OpenAIUsageProvider.__init__`|fn|priv|33-45|def __init__(self, api_key: str | None = None) -> None|
|`OpenAIUsageProvider.is_configured`|fn|pub|46-53|def is_configured(self) -> bool|
|`OpenAIUsageProvider.get_config_help`|fn|pub|54-61|def get_config_help(self) -> str|
|`_get_time_range`|fn|priv|68-79|def _get_time_range(self, window: WindowPeriod) -> tuple[...|
|`fetch`|fn|pub|80-119|async def fetch(self, window: WindowPeriod = WindowPeriod...|
|`_fetch_usage`|fn|priv|120-125|async def _fetch_usage(|
|`_fetch_costs`|fn|priv|148-153|async def _fetch_costs(|
|`_check_response`|fn|priv|176-192|def _check_response(self, response: httpx.Response) -> None|
|`_build_result`|fn|priv|193-194|def _build_result(|


---

# openrouter.py | Python | 310L | 14 symbols | 6 imports | 13 comments
> Path: `src/aibar/aibar/providers/openrouter.py`
- @brief OpenRouter key usage and credit provider.
- @details Fetches key usage snapshots and credit limits, then transforms provider payloads into normalized cost and credit quota metrics. Exposes the all-time API usage total (`data.usage`) as `UsageMetrics.total_cost`; the key API exposes no per-key request/token counters so those metrics stay `None`.

## Imports
```
import math
import httpx
from aibar.providers.base import (
from aibar.config import config
from aibar.config import get_api_call_timeout_seconds
from aibar.config import resolve_currency_symbol
```

## Definitions

### class `class OpenRouterUsageProvider(BaseProvider)` : BaseProvider (L22-61)
- @brief Define open router usage provider component.
- @details Encapsulates open router usage provider state and operations for AIBar runtime flows with deterministic behavior and explicit interfaces. The provider issues one key-usage GET to `USAGE_URL` plus one non-fatal account-credits GET to `CREDITS_URL` whose `total_credits`/`total_usage`/`total_available` fields are normalized into `raw.openrouter_credits`.
- var `USAGE_URL = "https://openrouter.ai/api/v1/key"` (L29)
  - @brief Define open router usage provider component.
  - @details Encapsulates open router usage provider state and operations for AIBar runtime flows with deterministic behavior and explicit interfaces. The provider issues one key-usage GET to `USAGE_URL` plus one non-fatal account-credits GET to `CREDITS_URL` whose `total_credits`/`total_usage`/`total_available` fields are normalized into `raw.openrouter_credits`.
- var `CREDITS_URL = "https://openrouter.ai/api/v1/credits"` (L30)
- var `TOKEN_ENV_VAR = "OPENROUTER_API_KEY"  # nosec B105` (L31)
- fn `def __init__(self, api_key: str | None = None) -> None` `priv` (L33-45)
  - @brief Execute init.
  - @details Applies init logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
  - @param api_key {str | None} Input parameter `api_key`.
  - @return {None} Function return value.
- fn `def is_configured(self) -> bool` (L46-53)
  - @brief Execute is configured.
  - @details Applies is configured logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
  - @return {bool} Function return value.
- fn `def get_config_help(self) -> str` (L54-61)
  - @brief Execute get config help.
  - @details Applies get config help logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
  - @return {str} Function return value.

### fn `async def fetch(self, window: WindowPeriod = WindowPeriod.DAY_7) -> ProviderResult` (L67-149)
- @brief Execute fetch.
- @details Fetches the key-usage payload from `USAGE_URL`, then performs the non-fatal account-credits GET from `CREDITS_URL` (REQ-271) and stores the normalized `total_credits`/`total_usage`/`total_available` floats in `raw.openrouter_credits` (REQ-272); credits failures leave the key-usage result unchanged.
- @param window {WindowPeriod} Input parameter `window`.
- @return {ProviderResult} Function return value.
- @throws {Exception} Propagates explicit raised error states from internal validation or provider operations.
- @satisfies REQ-271
- @satisfies REQ-272

### fn `async def _fetch_credits(` `priv` (L150-151)

### fn `def _parse_response(self, data: dict, window: WindowPeriod) -> ProviderResult` `priv` (L186-248)
- @brief Fetch and normalize the OpenRouter account-credits payload non-fatally.
- @brief Normalize OpenRouter key-usage payload to ProviderResult with API credit quota.
- @details Issues one GET to `CREDITS_URL` (REQ-271), decodes the `data` object, and normalizes `total_credits`, `total_usage`, and `total_available` through `_to_optional_float` into one float record (REQ-272); when the API omits `total_available`, it is derived as `total_credits - total_usage` when both components are finite so the Pay-as-you-go balance surface stays populated. HTTP failures, non-JSON payloads, missing `data`, and transport errors return an empty record so the key-usage result stays unchanged.
- @details Derives current spend from `usage_monthly` via `_get_usage`, then projects that spend against the API key credit total `data.limit` so the normalized `metrics.limit` equals the total credit and `metrics.remaining` equals `limit - cost` residual credit (negative when spend exceeds purchased credits). `UsageMetrics.usage_percent` then resolves to `cost / (cost + remaining) * 100` (equivalent to `cost / limit * 100`), exceeding `100` when over-credit so the shared >100 over-limit progress-bar segment renders identically to Copilot over-quota bars. When `data.limit` is absent or zero (e.g. free-tier keys), `limit` and `remaining` normalize to `None` so `usage_percent` becomes `None` and renderers fall back to the zero-percent usage display. `metrics.total_cost` normalizes the all-time API usage total `data.usage` (raw `data` is preserved unmodified for `show --json` consumers); `requests`/`input_tokens`/`output_tokens` remain `None` because the key API exposes no per-key request/token counters (REQ-155).
- @param client {httpx.AsyncClient} Shared asynchronous client with the key timeout.
- @param headers {dict} Key-authentication request headers.
- @param data {dict} Raw OpenRouter API JSON payload.
- @param window {WindowPeriod} Effective window (`30d` for OpenRouter).
- @return {dict} Normalized credits record; empty when unavailable.
- @return {ProviderResult} Normalized provider result payload.
- @satisfies REQ-271
- @satisfies REQ-272
- @satisfies REQ-011
- @satisfies REQ-050
- @satisfies REQ-148
- @satisfies REQ-149
- @satisfies REQ-150
- @satisfies REQ-155
- @satisfies REQ-156

### fn `def _get_usage(self, payload: dict, window: WindowPeriod) -> float` `priv` (L249-262)
- @brief Execute get usage.
- @details Applies get usage logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
- @param payload {dict} Input parameter `payload`.
- @param window {WindowPeriod} Input parameter `window`.
- @return {float} Function return value.

### fn `def _get_byok_usage(self, payload: dict, window: WindowPeriod) -> float` `priv` (L263-276)
- @brief Execute get byok usage.
- @details Applies get byok usage logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
- @param payload {dict} Input parameter `payload`.
- @param window {WindowPeriod} Input parameter `window`.
- @return {float} Function return value.

### fn `def _to_float(self, value: float | None) -> float` `priv` (L277-290)
- @brief Execute to float.
- @details Applies to float logic for AIBar runtime behavior with explicit input/output contracts and deterministic side effects.
- @param value {float | int | None} Input parameter `value`.
- @return {float} Function return value.

### fn `def _to_optional_float(self, value: object) -> float | None` `priv` (L291-310)
- @brief Convert one API numeric field to float preserving missing values as None.
- @details Extracts `data.usage` (all-time API usage total) into a normalized `UsageMetrics.total_cost` value. Returns `None` for absent, non-numeric, and non-finite payload values so renderers can distinguish unavailable totals from exact zero usage.
- @param value {object} Raw candidate value from the OpenRouter key payload.
- @return {float | None} Parsed finite float total or None when unavailable.
- @satisfies REQ-156

## Symbol Index
|Symbol|Kind|Vis|Lines|Sig|
|---|---|---|---|---|
|`OpenRouterUsageProvider`|class|pub|22-61|class OpenRouterUsageProvider(BaseProvider)|
|`OpenRouterUsageProvider.USAGE_URL`|var|pub|29||
|`OpenRouterUsageProvider.CREDITS_URL`|var|pub|30||
|`OpenRouterUsageProvider.TOKEN_ENV_VAR`|var|pub|31||
|`OpenRouterUsageProvider.__init__`|fn|priv|33-45|def __init__(self, api_key: str | None = None) -> None|
|`OpenRouterUsageProvider.is_configured`|fn|pub|46-53|def is_configured(self) -> bool|
|`OpenRouterUsageProvider.get_config_help`|fn|pub|54-61|def get_config_help(self) -> str|
|`fetch`|fn|pub|67-149|async def fetch(self, window: WindowPeriod = WindowPeriod...|
|`_fetch_credits`|fn|priv|150-151|async def _fetch_credits(|
|`_parse_response`|fn|priv|186-248|def _parse_response(self, data: dict, window: WindowPerio...|
|`_get_usage`|fn|priv|249-262|def _get_usage(self, payload: dict, window: WindowPeriod)...|
|`_get_byok_usage`|fn|priv|263-276|def _get_byok_usage(self, payload: dict, window: WindowPe...|
|`_to_float`|fn|priv|277-290|def _to_float(self, value: float | None) -> float|
|`_to_optional_float`|fn|priv|291-310|def _to_optional_float(self, value: object) -> float | None|


---

# zai.py | Python | 400L | 15 symbols | 6 imports | 15 comments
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
from aibar.config import get_api_call_timeout_seconds
from aibar.config import resolve_currency_symbol
```

## Definitions

### class `class ZaiProvider(BaseProvider)` : BaseProvider (L27-78)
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
- fn `def __init__(self, api_key: str | None = None) -> None` `priv` (L47-63)
  - @brief Initialize Z.ai provider with optional explicit API key.
  - @details When `api_key` is provided it takes precedence; otherwise the key is resolved from `Config.get_token(ProviderName.ZAI)` using the `ZAI_API_KEY` env var -> `~/.config/aibar/env` precedence chain.
  - @param api_key {str | None} Optional explicit Z.ai API key.
  - @return {None} Function return value.
  - @satisfies REQ-135
- fn `def is_configured(self) -> bool` (L64-71)
  - @brief Report whether the Z.ai API key is available.
  - @return {bool} True when a non-empty API key is resolved.
  - @satisfies REQ-135
- fn `def get_config_help(self) -> str` (L72-78)
  - @brief Render Z.ai configuration guidance.
  - @return {str} Human-readable configuration help text.

### fn `async def fetch(self, window: WindowPeriod = WindowPeriod.DAY_7) -> ProviderResult` (L84-169)
- @brief Fetch Z.ai quota data from the monitor API.
- @details Ignores the requested window because Z.ai returns all quotas in one document and is treated as a fixed-window provider with effective window `30d`. Maps HTTP 401 to `AuthenticationError`, HTTP 429 to a rate-limit error result carrying normalized `retry_after_seconds`, and any other non-200 status to a provider error result.
- @param window {WindowPeriod} Requested window (ignored; effective window is `30d`).
- @return {ProviderResult} Normalized Z.ai quota result.
- @throws {AuthenticationError} When the API key is rejected (HTTP 401).
- @satisfies REQ-134
- @satisfies REQ-141
- @satisfies REQ-142

### fn `def _parse_response(` `priv` (L170-171)

### fn `def _extract_quotas(self, data: dict) -> list[dict]` `priv` (L214-258)
- @brief Map Z.ai `data.limits` entries into normalized quota records.
- @details Selects limit entries by `unit` value: `3`/`number=5` -> `5h` Quota, `6`/`number=1` -> `1w` Quota, `5`/`number=1` -> `1m` Quota. Each record carries `quota_key`, `label`, `percentage`, `reset_at_epoch_ms`, `reset_at` (UTC datetime), and (for the monthly web-search quota) `used`, `limit`, `remaining`, and `usage_details`. The identifier field is named `quota_key` (not `key`) because the cache sanitizer redacts values of dict fields named `key` (DES-004), which would otherwise corrupt the identifier on every cache round-trip consumed by the CLI renderer and the GNOME panel matcher.
- @param data {dict} Raw Z.ai API response document.
- @return {list[dict]} Ordered normalized quota records (5h, weekly, monthly).
- @satisfies REQ-136
- @satisfies REQ-137

### fn `def _build_quota(self, entry: dict, key: str, label: str) -> dict` `priv` (L259-306)
- @brief Build one normalized Z.ai quota record from a raw limit entry.
- @details Coerces `percentage` to a float, converts `nextResetTime` (epoch milliseconds) to a UTC datetime `reset_at`, derives the next UTC 5-hour boundary when `nextResetTime` is absent for the `5h` quota, and preserves monthly web-search usage counters (`usage`, `currentValue`, `remaining`, `usageDetails`) when present. The machine-readable quota identifier is stored under the record field `quota_key` so the value survives the `save_cli_cache` sanitizer round-trip; a field named `key` would be redacted to `[REDACTED]` by DES-004 and hide the Z.ai GNOME panel status labels on cached payloads.
- @param entry {dict} Raw Z.ai limit entry.
- @param key {str} Machine-readable quota key (`5h`, `weekly`, `monthly`), stored as the `quota_key` record field.
- @param label {str} Human-readable quota label.
- @return {dict} Normalized quota record.
- @satisfies REQ-136
- @satisfies REQ-137
- @satisfies REQ-147

### fn `def _max_percentage(self, quotas: list[dict]) -> float` `priv` (L307-322)
- @brief Compute the maximum quota percentage for status-bar aggregation.
- @param quotas {list[dict]} Normalized quota records.
- @return {float} Maximum percentage clamped to `>= 0`.
- @satisfies REQ-139

### fn `def _derive_five_hour_reset_epoch_ms(` `priv` `@staticmethod` (L324-325)

### fn `def _epoch_ms_to_datetime(value: object) -> datetime | None` `priv` `@staticmethod` (L356-373)
- @brief Convert an epoch-millisecond timestamp to a UTC datetime.
- @details Accepts both int and float epoch-millisecond values. Coerces float to int using ``int(round(value))`` so that the datetime conversion is deterministic. Returns None when the input is not a valid numeric type or when the timestamp is out of range.
- @param value {object} Epoch-millisecond numeric value or None.
- @return {datetime | None} UTC datetime or None when input is invalid.
- @satisfies REQ-146

### fn `def _to_float(value: float | None) -> float` `priv` `@staticmethod` (L375-387)
- @brief Coerce a numeric value to float with `0.0` fallback.
- @param value {float | int | None} Numeric or None value.
- @return {float} Coerced float value.

### fn `def _to_int(value: float | None) -> int | None` `priv` `@staticmethod` (L389-400)
- @brief Coerce a numeric value to int preserving None.
- @param value {int | float | None} Numeric or None value.
- @return {int | None} Coerced int value or None.

## Symbol Index
|Symbol|Kind|Vis|Lines|Sig|
|---|---|---|---|---|
|`ZaiProvider`|class|pub|27-78|class ZaiProvider(BaseProvider)|
|`ZaiProvider.QUOTA_URL`|var|pub|41||
|`ZaiProvider.TOKEN_ENV_VAR`|var|pub|42||
|`ZaiProvider.__init__`|fn|priv|47-63|def __init__(self, api_key: str | None = None) -> None|
|`ZaiProvider.is_configured`|fn|pub|64-71|def is_configured(self) -> bool|
|`ZaiProvider.get_config_help`|fn|pub|72-78|def get_config_help(self) -> str|
|`fetch`|fn|pub|84-169|async def fetch(self, window: WindowPeriod = WindowPeriod...|
|`_parse_response`|fn|priv|170-171|def _parse_response(|
|`_extract_quotas`|fn|priv|214-258|def _extract_quotas(self, data: dict) -> list[dict]|
|`_build_quota`|fn|priv|259-306|def _build_quota(self, entry: dict, key: str, label: str)...|
|`_max_percentage`|fn|priv|307-322|def _max_percentage(self, quotas: list[dict]) -> float|
|`_derive_five_hour_reset_epoch_ms`|fn|priv|324-325|def _derive_five_hour_reset_epoch_ms(|
|`_epoch_ms_to_datetime`|fn|priv|356-373|def _epoch_ms_to_datetime(value: object) -> datetime | None|
|`_to_float`|fn|priv|375-387|def _to_float(value: float | None) -> float|
|`_to_int`|fn|priv|389-400|def _to_int(value: float | None) -> int | None|

