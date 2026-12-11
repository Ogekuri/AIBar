> [!CAUTION]
> ### 🚨 STRICTLY EXPERIMENTAL — PROOF OF CONCEPT (PRE-ALPHA)
>
> ![Status: Proof of Concept](https://img.shields.io/badge/Status-Proof_of_Concept-red?style=flat-square) ![Stage: Pre-Alpha](https://img.shields.io/badge/Stage-Pre--Alpha-critical?style=flat-square) ![Maintenance: Personal Use Only](https://img.shields.io/badge/Scope-Personal_Use_Only-important?style=flat-square) ![Issues: Closed](https://img.shields.io/badge/Issues_%26_PRs-Not_Accepted-inactive?style=flat-square)
>
> **PLEASE READ CAREFULLY BEFORE USING THIS SOFTWARE:**
>
> * **Very Early Stage:** This project is currently a raw **Proof of Concept (PoC)** in a **pre-alpha** state. It is nowhere near production-ready and may contain severe bugs, breaking changes, or incomplete logic.
> * **Personal Use Only:** This repository is developed, maintained, and shared strictly for **personal use**.
> * **No Support or Feature Requests:** Please **do not** open issues, bug reports, or feature requests. They will not be addressed or accepted at this stage of development.
> * **No Warranty:** This software is provided **"AS IS"**, without warranty of any kind, express or implied. You may use it strictly for **testing and evaluation purposes** at your own sole risk.

# AIBar / aibar (0.61.11)

<p align="center">
  <img src="https://img.shields.io/badge/python-3.12%2B-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python 3.12+">
  <img src="https://img.shields.io/badge/license-GPL--3.0-491?style=flat-square" alt="License: GPL-3.0">
  <img src="https://img.shields.io/badge/platform-Windows%20%7C%20macOS%20%7C%20Linux-6A7EC2?style=flat-square&logo=terminal&logoColor=white" alt="Platforms">
<img src="https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/uv/main/assets/badge/v0.json" alt="uv">
</p>

<p align="center">
<strong>Monitor AI usage and quota in one CLI.</strong><br>
AIBar aggregates usage metrics for Antigravity (agy), OpenAI, OpenRouter, GitHub Copilot, Codex, GeminiAI, and Z.ai, and tracks the DeepSeek account balance, with colored terminal panels and a GNOME Shell panel extension.
It caches provider results locally, gates refreshes with idle-time windows, throttles provider API calls, and exposes both human-readable text output and a stable machine-readable JSON contract.
</p>

<p align="center">
  <a href="#feature-highlights">Feature Highlights</a> |
  <a href="#quick-start">Quick Start</a> |
  <a href="#users-guide">User's Guide</a> |
  <a href="#acknowledgments">Acknowledgments</a>
</p>

<p align="center">
<br>
🚧 <strong>DRAFT:</strong> Proof-of-Concept (PoC) Version 📝 - Work in Progress 🏗️ 🚧<br>
⚠️ <strong>IMPORTANT NOTICE</strong>: Created with <a href="https://www.npmjs.com/package/pi-usereq"><strong>PI-useReq/pi-usereq</strong></a> 🤖✨ ⚠️<br>
<br>
</p>

# Feature Highlights

AIBar brings every supported AI provider quota and cost into one place, on the terminal and in the GNOME panel.

- Unified `show` command for multiple providers (`agy`, `openai`, `openrouter`, `copilot`, `codex`, `geminiai`, `zai`, `deepseek`).
- Text output and machine output (`show --json`) with stable top-level sections (`payload`, `status`, `idle_time`, `freshness`, `extension`, `enabled_providers`).
- Per-run refresh override with `show --force` (bypasses idle-time gating for that execution).
- Direct configuration inspection and mutation with canonical colon-separated paths: `--print [PATH]`, `--info [PATH]`, `--print-raw`, `--get PATH`, `--set PATH VALUE`, `--unset PATH`.
- Interactive `setup` for provider enable/disable state, runtime throttling, Copilot overage pricing, provider currency symbols, provider API keys (including `DEEPSEEK_API_KEY`), GeminiAI service-account/project settings, and logging flags.
- DeepSeek account balance monitoring (`Balance`, `Topped up`, `Granted`) rendered without progress bars or fabricated usage counters.
- Built-in lifecycle and observability flags: `--version|--ver`, `--upgrade`, `--upgrade --develop|--dev`, `--upgrade --force` (forced full re-install), `--uninstall`, `--enable-log`, `--disable-log`, `--enable-debug`, `--disable-debug`.
- Startup release preflight that can emit update notices or fetch diagnostics before normal command output.
- GNOME Shell extension support via `gnome-install` / `gnome-uninstall`, popup `Refresh Now`, and JSON-driven refresh/window metadata.

# Quick Start

Bring-up follows four steps: install, configure, verify, run. AIBar is published on
[PyPI](https://pypi.org/project/aibar/). The primary installation method is
`pipx`; execution and live runs use [Astral uv](https://docs.astral.sh/uv/).

```bash
# 1) Primary installation via pipx
sudo apt install pipx
pipx ensurepath
pipx install aibar

# Optional alternative installation from PyPI (requires Python >= 3.12 and uv)
uv tool install aibar

# 2) Configure credentials and runtime settings
aibar setup

# 3) Verify provider configuration and connectivity
aibar doctor

# 4) Show usage
aibar show
aibar show --json
```

To place usage in the GNOME top panel, run `aibar gnome-install` and enable the
*AIBar Monitor* extension. All optional configuration (GitHub installs, provider
credentials details, throttling, currencies, logging, JSON contract) is covered
in the [User's Guide](#users-guide).

## Requirements

- Python >= 3.12; the repository pins the interpreter via `.python-version` and `uv run` resolves a Python 3.12+ interpreter automatically.
- [Astral uv](https://docs.astral.sh/uv/): `uv` for installation/removal and `uvx` for live execution; no external virtualenv bootstrap is required.
- Published package on [PyPI](https://pypi.org/project/aibar/) (project `aibar`) as the default distribution source.
- Network access to `pypi.org` and `api.github.com` for startup update checks and `--version` reporting, plus each provider's API endpoint.
- Linux for the lifecycle flags `--upgrade` and `--uninstall` (on non-Linux platforms AIBar prints the equivalent manual `uv` command).
- GNOME Shell `50` (validated on `50.1`) with the `gnome-extensions` CLI, for the panel extension.
- Provider-specific prerequisites:

| Provider | Prerequisite |
|---|---|
| `agy` (Antigravity) | Local `agy` CLI available on `PATH` (no API key required) |
| `openai` | `OPENAI_ADMIN_KEY` (organization admin API key) |
| `openrouter` | `OPENROUTER_API_KEY` |
| `copilot` | GitHub account for the device-flow login (`aibar login --provider copilot`) |
| `codex` | Existing Codex login read from `~/.codex/auth.json` |
| `geminiai` | Google Cloud project with a service-account key (JSON), Cloud Monitoring API, BigQuery API, and a billing export dataset (details in the User's Guide) |
| `zai` | `ZAI_API_KEY` |
| `deepseek` | `DEEPSEEK_API_KEY` (balance only; no aggregated per-key usage report) |

# User's Guide

## Installation

AIBar is published on [PyPI](https://pypi.org/project/aibar/) as `aibar`.
PyPI is the default source used by the program for version checks and self-upgrades (`aibar --upgrade`).
Intermediate and test releases are available on [GitHub](https://github.com/Ogekuri/AIBar).

### Install from PyPI with uv

Install AIBar as an isolated `uv` tool:

```bash
uv tool install aibar
```

After installation the `aibar` command is available system-wide:

```bash
aibar --help
aibar setup
aibar show
```

### Alternative installation with pip

Install AIBar with `pip` as an alternative to the primary `pipx` flow:

```bash
pip install aibar
```

### Live execution without installation

Run AIBar directly with `uvx`, without installing anything:

```bash
uvx aibar --help
uvx aibar show --json
```

### Install from GitHub (alternative: intermediate and test releases)

Stable releases are distributed through PyPI. Intermediate and test releases
are published on [GitHub](https://github.com/Ogekuri/AIBar).

Install the latest GitHub version with uv:

```bash
uv tool install --force git+https://github.com/Ogekuri/AIBar
```

Upgrade an existing installation to the latest GitHub release:

```bash
aibar --upgrade --develop
```

`aibar --upgrade --develop` and `aibar --upgrade --dev` are equivalent.

Force the full download and reinstallation of the GitHub package (requests a forced package download and full reinstallation for that run):

```bash
aibar --upgrade --develop --force
```

`aibar --version` reports the installed version plus the latest release
available on both PyPI and GitHub.

### Live Execution from GitHub (no install)

Run AIBar directly from the repository without a local clone using `uvx`:

```bash
uvx --from "git+https://github.com/Ogekuri/AIBar.git" aibar --help
uvx --from "git+https://github.com/Ogekuri/AIBar.git" aibar show --json
uvx --from "git+https://github.com/Ogekuri/AIBar.git" aibar doctor
```

### Export requirements.txt (optional)

```bash
uv export --format requirements-txt > requirements.txt
```

## Configuration

### Credentials

Credentials resolve in this order: environment variable, then
`~/.config/aibar/env`, then provider-specific local credential stores.

| Provider | Credential source |
|---|---|
| `agy` (Antigravity) | Local `agy` CLI available on `PATH` (no API key required) |
| `openai` | `OPENAI_ADMIN_KEY` (organization admin API key) |
| `openrouter` | `OPENROUTER_API_KEY` |
| `copilot` | `aibar login --provider copilot` (saves token to `~/.config/aibar/copilot.json`) |
| `codex` | Existing Codex login read from `~/.codex/auth.json` |
| `geminiai` | Google service-account key JSON configured during `aibar setup` (`file`/`paste`); `aibar login --provider geminiai` is informational only |
| `zai` | `ZAI_API_KEY` |
| `deepseek` | `DEEPSEEK_API_KEY` (account balance; no aggregated per-key usage report) |

API keys entered during `aibar setup` are stored in `~/.config/aibar/env`.

### Setup persistence and config schema

`aibar setup` writes:
- `~/.config/aibar/env`: credentials entered during setup.
- `~/.config/aibar/config.json`: runtime settings.

User-editable `config.json` keys surfaced by setup:
- `idle_delay_seconds` (default `300`)
- `api_call_delay_milliseconds` (default `100`)
- `api_call_timeout_milliseconds` (default `5000`)
- `default_retry_after_seconds` (default `3600`)
- `gnome_refresh_interval_seconds` (default `60`)
- `billing_data` (default `billing_data`)
- `enabled_providers` (missing provider keys default to enabled)
- `copilot_extra_premium_request_cost` (default `0.04`)
- `currency_symbols` (per-provider display symbol; setup choices `$`, `£`, `€`, default `$`)
- `log_enabled`
- `debug_enabled`
- `geminiai_project_id`

### Provider login

```bash
# Copilot GitHub device-flow login
aibar login --provider copilot

# GeminiAI authenticates through the service-account key configured in setup;
# this command only prints informational guidance (no browser authorization)
aibar login --provider geminiai

# Re-authenticate only providers currently in cached FAIL state
aibar login
```

### GeminiAI prerequisites

To enable GeminiAI features, configure Google Cloud before running `aibar setup`:

1. Create a **service-account key** (JSON) in the target Google Cloud project and download the key file (for example `gen-lang-client-<id>-<hash>.json`).
2. In `aibar setup`, provide the service-account key JSON through the GeminiAI credential source `file` (key file path) or `paste` (single-line JSON); setup validates `type=service_account` plus the `project_id`, `private_key`, and `client_email` fields and stores the key document verbatim in `~/.config/aibar/geminiai_service_account.json`.
3. The service-account credentials use the scopes:
   - `https://www.googleapis.com/auth/bigquery.readonly`
   - `https://www.googleapis.com/auth/monitoring.read`
   - `https://www.googleapis.com/auth/cloud-platform`
4. Configure the Gemini project id in setup (`geminiai project id`) or via `GEMINIAI_PROJECT_ID`; setup derives it automatically from the key `project_id` field.
5. Set setup field `billing_data` to the BigQuery dataset containing billing export tables (`gcp_billing_export_v1_*`, default dataset name: `billing_data`).
6. Ensure required Google APIs are enabled for the service-account project:
   - Cloud Monitoring API
   - BigQuery API

## Running the CLI

### Core commands

```bash
# Usage help (aibar without arguments prints the command list and examples)
aibar
aibar --help

# Show all configured providers
# (default flow renders dual windows for codex when --window is not set)
aibar show

# Provider selection
# allowed values: agy, openai, openrouter, copilot, codex, geminiai, zai, deepseek, all
aibar show --provider codex --window 5h
aibar show -p codex -w 5h

# JSON output for scripts/integrations
aibar show --json

# Force refresh for current execution (ignore idle-time gate)
aibar show --force

# Diagnostics and configuration
aibar doctor
aibar env
aibar setup

# GNOME extension lifecycle
aibar gnome-install
aibar gnome-uninstall
```

Providers disabled during `aibar setup` (stored under `enabled_providers`) are skipped by refresh/idle-time handling and omitted from `show` text and `show --json` output.

### Configuration CLI

Inspect or change `~/.config/aibar/config.json` without running `setup`:

```bash
# Print the whole configuration tree (current values)
aibar --print

# Print one parameter or one map entry
aibar --print idle_delay_seconds
aibar --print enabled_providers:openai

# Print the schema documentation (types, defaults, allowed values, commands)
aibar --info
aibar --info currency_symbols

# Print the raw on-disk config.json bytes
aibar --print-raw

# Read one value as JSON
aibar --get idle_delay_seconds

# Write one value (JSON input is type-checked; plain text is accepted for string fields)
aibar --set idle_delay_seconds 600
aibar --set enabled_providers:openai false
aibar --set currency_symbols:openai '"€"'

# Reset a field to its schema default or delete one map key
aibar --unset idle_delay_seconds
aibar --unset enabled_providers:openai
```

- Paths are case-sensitive colon-separated tokens: `<Field>` or `<Field>:<MapKey>`; `Application_Configuration`, `append`, `+`, and `insert` are rejected tokens.
- Success output goes to stdout and diagnostics go to stderr with exit status `1`.
- `--set` and `--unset` print nothing on success and update the file through an atomic replace.
- A missing `config.json` is created from schema defaults; a file with invalid JSON is rejected and never rewritten.

### Global lifecycle and logging options

```bash
# Version
# aibar --version and aibar --ver are equivalent
aibar --version

# Package lifecycle helpers (Linux: executed directly; non-Linux: prints manual command)
aibar --upgrade
# aibar --upgrade --develop and aibar --upgrade --dev are equivalent
aibar --upgrade --develop
# --force forces the full package download and reinstallation (adds --reinstall --refresh to the uv command)
aibar --upgrade --force
aibar --upgrade --develop --force
aibar --uninstall

# Runtime logging flags
# execution log path: ~/.cache/aibar/aibar.log
aibar --enable-log
aibar --disable-log
aibar --enable-debug
aibar --disable-debug
```

- Startup behavior: every CLI invocation runs a latest-release preflight (PyPI) before command parsing. Notices and fetch diagnostics are idle-cached for about `300` seconds; `aibar --version` and `aibar --ver` still force one online check.
- `--version`/`--ver` print the installed version and the latest releases available on PyPI and GitHub.
- `--upgrade` upgrades from PyPI; `--upgrade --develop` (or `--dev`) upgrades from the latest GitHub release instead. Adding `--force` (`aibar --upgrade --force`, `aibar --upgrade --develop --force`) requests the forced full download and reinstallation mode (`--reinstall --refresh` added to the `uv tool install ... --force` command); without `--force` the standard upgrade command runs unchanged. Both execute only on Linux; on non-Linux platforms, AIBar prints the equivalent manual `uv` command.
- `--uninstall` executes only on Linux. On non-Linux platforms, AIBar prints the equivalent manual `uv` command.
- Debug rows are emitted only when execution logging is enabled. For verbose API diagnostics, enable both `--enable-log` and `--enable-debug`.

### `show` window behavior

- Allowed windows: `5h`, `7d`, `30d`.
- `codex` supports dual-window rendering (`5h` and `7d`) in default text output when `--window` is not explicitly set.
- For `agy`, `copilot`, `openrouter`, `openai`, `geminiai`, `zai`, and `deepseek`, the effective window is fixed to `30d` even if another `--window` is provided.

### Text output layout

- Each provider renders one colored panel in the canonical order `agy`, `openrouter`, `copilot`, `codex`, `openai`, `geminiai`, `zai`, `deepseek`; all panels share the same width.
- `Status` is the first line on successful panels, and every panel ends with a right-aligned `Updated: <datetime>, Next: <datetime>` freshness line.
- Usage rows use `Usage: <window> <progress_bar> <percent>%` for `agy`, `openrouter`, `copilot`, `codex`, and `zai`; `openai` and `geminiai` render `Usage: <window> <percent>%` without a bar, and `deepseek` renders monetary `Balance:` rows only.
- `Remaining credits: <remaining> / <limit>` is printed for `codex` and `copilot` when the status is `OK`.
- Percentages above 100% render the over-limit segment with the 100% boundary marker.
- Failed providers render `Status: FAIL`, the failure `Reason:`, and the `Updated/Next` freshness line instead of usage statistics.
- Enabled providers that are not configured render `Status: NOT CONFIGURED` with a missing environment-variable hint, or a missing `agy` CLI hint for Antigravity.

### Antigravity (agy)

- Provider key `agy`; reads quota data from the local Antigravity CLI (`agy -p /usage`), so the `agy` executable must be installed and available on `PATH`.
- One CLI call returns all quotas; the effective window is fixed to `30d`.
- Text output renders one progress bar per quota with the labels `G 7d`, `G 5h`, `CG 7d`, `CG 5h`, and `A 7d`.
- No monetary metrics are exposed: `agy` renders no cost rows and is excluded from setup currency-symbol prompts.
- In the GNOME extension and CLI panels, `agy` renders as the first provider (red accent), and the panel status bar shows the `G 5h` quota percentage followed by the `G 7d` quota percentage.

### OpenRouter

- The OpenRouter usage view is driven by the **API key credit total** returned by OpenRouter: `100%` on the progress bar corresponds to the total credits on the key (current spend + remaining credit), and the bar shows current spend relative to that total.
- No monthly budget needs to be configured. Spending beyond purchased credits renders the over-credit bar (`>100%`) with the same over-limit marker used by other quota providers.
- `aibar setup` does not prompt for an OpenRouter budget, and no budget key is stored in `config.json`.
- CLI and GNOME views also render `Total cost: <currency_symbol><total_cost>` from the all-time API usage reported for the key (exposed as `metrics.total_cost` in `show --json`).
- `Requests` and `Tokens` rows are not rendered for OpenRouter: the key API exposes no per-key request/token counters.

### Z.ai

- Provider key `zai`; the API key is read from `ZAI_API_KEY` (environment variable or `~/.config/aibar/env`) and can be entered during `aibar setup`.
- One quota request returns all quotas; the effective window is fixed to `30d`.
- Text output renders one progress bar per quota with the short labels `5h`, `1w`, and `1m` (5-hour quota, weekly quota, and total monthly Web Search/Reader quota), each followed by its own `Resets in: <duration>` countdown.
- Usage above 100% on any quota renders the shared over-limit bar segment with the 100% boundary marker.
- In the GNOME extension, Z.ai renders as the last provider tab/card before DeepSeek (cyan accent): one progress bar per quota with `Reset in: <duration>`, and the panel status bar shows the `5h` quota percentage followed by the bold `1w` quota percentage.

### DeepSeek

- Provider key `deepseek`; the API key is read from `DEEPSEEK_API_KEY` (environment variable or `~/.config/aibar/env`) and can be entered during `aibar setup`.
- The key authorizes `GET https://api.deepseek.com/user/balance` only. Aggregated per-key usage, request, and token reporting is available exclusively in the DeepSeek web console, so AIBar renders account balance rows and MUST NOT fabricate usage counters.
- One balance request returns all `balance_infos[]` entries; the effective window is fixed to `30d`.
- Text output renders `Balance: <currency_symbol><remaining>`, `Topped up: <currency_symbol><topped_up_balance>`, and `Granted: <currency_symbol><granted_balance>` from the preferred balance record (plus one `Balance (<currency>): ...` row per additional currency bucket), with no progress bar, `Usage:` row, `Requests`, `Tokens`, `Spent`, or `Cost` row because the endpoint exposes no spend or usage field.
- `aibar setup` prompts `DEEPSEEK_API_KEY` and states that the key authorizes the account balance endpoint only; `deepseek` is part of the provider activation toggles and the per-provider currency-symbol prompts (the symbol only affects balance display).
- `show --json` exposes `raw.is_available` and the normalized `raw.deepseek_balance_infos` records (currency code, resolved currency symbol, `total_balance`, `granted_balance`, `topped_up_balance`); `metrics.remaining` carries the preferred record balance while `limit`, `cost`, `total_cost`, `reset_at`, and every usage counter stay `null`.
- An HTTP `401` with a rejected key renders `Status: FAIL` with the invalid-key reason, and an HTTP `429` renders `Status: FAIL` with the rate-limit reason while extending the idle gate by the reported retry delay (falling back to `default_retry_after_seconds`); other non-200 responses surface the HTTP status in the failure reason.
- DeepSeek has no login flow: `aibar login` (with or without `--provider`) targets only login-capable providers (`copilot`, `geminiai`).
- In the GNOME extension, DeepSeek renders as the last provider tab/card (rose accent `#FF375F`) with the same `Balance`, `Topped up`, and `Granted` card rows and a panel balance token that shows only the balance.

## GNOME Shell extension

Install, update, or remove the panel extension with the dedicated commands:

```bash
aibar gnome-install      # install or update, then enable aibar@aibar.panel
aibar gnome-uninstall    # disable the extension and remove its files
```

- Installed path: `~/.local/share/gnome-shell/extensions/aibar@aibar.panel/`.
- Supported GNOME Shell versions: `50` (validated on `50.1`; later major versions require compatibility verification).
- Scheduled refreshes run `aibar show --json`.
- Popup `Refresh Now` runs `aibar show --json --force`.
- Disabled providers from `aibar setup` are hidden from panel labels, tabs, and cards.
- Provider cards show `Updated: ..., Next: ...` freshness labels.
- Auto-refresh interval follows `gnome_refresh_interval_seconds` from `aibar setup` / `config.json`.

## Uninstall

```bash
uv tool uninstall aibar
```

Equivalent self-removal (Linux only; also clears cached runtime data
under `~/.cache/aibar/`):

```bash
aibar --uninstall
```

## Repository helper scripts

```bash
# Repository launcher (delegates to uv run --project ... python -m aibar.cli)
scripts/aibar.sh --help

# GNOME nested-shell test helper
# requires Ubuntu 26.04 with gnome-shell, dbus-daemon, and mutter-dev-bin;
# runs gnome-install, then opens a windowed GNOME Shell Devkit session
# (nested Wayland shell + interactive debug shell on a shared D-Bus session;
# no screenshots are captured)
scripts/test-gnome-extension.sh

# Release artifact builder (sdist, wheel, GNOME extension zip)
# default destination: dist/; override with --dist-dir <Path>
scripts/build.sh

# Authoritative pre-release pipeline (dirty-tree gate with --allow-dirty opt-out,
# locked dependency sync, pytest, temporary-directory build, artifact verification,
# trap cleanup, repository-integrity check)
scripts/pre-release-check.sh
```

# Documentation

## Architecture overview

- `aibar` runs as a single CLI process exposing the subcommands `show`, `doctor`, `env`, `setup`, `login`, `gnome-install`, and `gnome-uninstall`.
- The GNOME extension (`aibar@aibar.panel`) runs inside the GNOME Shell process and spawns `aibar show --json` as a subprocess (and `aibar show --json --force` for popup `Refresh Now`), injecting variables from `~/.config/aibar/env` into the child environment.
- The extension parses the JSON output sections `payload`, `status`, `freshness`, `extension`, and `enabled_providers` to render provider tabs, cards, and panel status labels; the auto-refresh interval is read from `extension.gnome_refresh_interval_seconds`.
- The extension resolves the `aibar` executable from `PATH`, with an `AIBAR_PATH` override accepted in `~/.config/aibar/env`.

## Runtime data layout

| Path | Purpose |
|---|---|
| `~/.config/aibar/env` | Provider credentials written by `aibar setup`; loaded by the CLI and the GNOME extension |
| `~/.config/aibar/config.json` | Runtime settings persisted by `aibar setup` (schema above) |
| `~/.config/aibar/copilot.json` | Copilot device-flow token |
| `~/.config/aibar/geminiai_service_account.json` | GeminiAI service-account key JSON (stored verbatim by `aibar setup`) |
| `~/.cache/aibar/cache.json` | Per-provider, per-window last-success payload snapshots and last-attempt status (`OK`/`FAIL`) |
| `~/.cache/aibar/idle-time.json` | Provider refresh-gating timestamps (`Updated`/`Next`) |
| `~/.cache/aibar/check_version_idle-time.json` | Startup update-check gate |
| `~/.cache/aibar/aibar.log` | Execution log (written when `log_enabled` is `true`) |

## Caching and refresh model

- `show` refreshes only providers whose idle-time gate has expired; all other providers are served from `~/.cache/aibar/cache.json` (single cache read per execution).
- `show --force` deletes `idle-time.json`, bypasses the gate for that execution, refreshes providers, and regenerates the idle-time metadata.
- Successful fetches overwrite the cached payload; failed fetches (including HTTP `429`) preserve the previous payload and are surfaced as `Status: FAIL` with `Reason:` and the `Updated/Next` line.
- Consecutive provider API calls are spaced by `api_call_delay_milliseconds` (default `100` ms); each provider HTTP call uses the `api_call_timeout_milliseconds` timeout (default `5000` ms).
- Concurrent executions are coordinated with lock files; a lock blocked for more than 5 seconds fails with an explicit error.

## `show --json` integration contract

Top-level keys:
- `payload`: normalized provider results keyed by provider id.
- `status`: per-provider, per-window fetch outcomes (`OK` / `FAIL`) and cached error metadata.
- `idle_time`: provider idle-time timestamps used for refresh gating.
- `freshness`: provider `Updated` / `Next` timestamps used by CLI and GNOME views.
- `extension`: GNOME-facing metadata (`gnome_refresh_interval_seconds`, `idle_delay_seconds`, `copilot_extra_premium_request_cost`, `window_labels`).
- `enabled_providers`: normalized provider enable/disable map consumed by CLI and GNOME surfaces.

## Startup update preflight

- Every CLI invocation runs a latest-release check against `https://pypi.org/pypi/aibar/json` before argument validation and command dispatch.
- Results are idle-cached for about `300` seconds in `check_version_idle-time.json`; invocations containing `--version` or `--ver` force one online check regardless of the gate.
- A newer PyPI release prints a bright-green update notice; failed checks print bright-red diagnostics, and HTTP `429` responses extend the idle gate using the reported retry delay.

## Logging and diagnostics

- `--enable-log` / `--disable-log` toggle append-only execution logging to `~/.cache/aibar/aibar.log`; each entry line starts with a `%Y-%m-%d %H:%M:%S` timestamp, and execution blocks are separated by a blank line.
- `--enable-debug` / `--disable-debug` toggle API debug rows; debug rows are emitted only when both `log_enabled` and `debug_enabled` are `true`, and failed API calls log the unmodified JSON response payload.
- Both flags persist in `~/.config/aibar/config.json` (`log_enabled`, `debug_enabled`) until reconfigured.

## Screenshots

[![Screenshot10](https://raw.githubusercontent.com/Ogekuri/AIBar/refs/heads/master/images/Screenshot10.png)](https://raw.githubusercontent.com/Ogekuri/AIBar/refs/heads/master/images/Screenshot10.png)

# License

- This program is licensed under the terms in [`LICENSE`](./LICENSE) (GPL-3.0).
- This project includes modified files from **GnomeCodexBar**; those files are covered by the license provided in `LICENSE_GnomeCodexBar`, as required by the original license terms.

# Acknowledgments

- Thanks to **Shobhit Narayanan** for creating [GnomeCodexBar](https://github.com/shenron0101/GnomeCodexBar), the project AIBar derives its GNOME panel styling and layout from.
