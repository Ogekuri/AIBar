"""
@file
@brief CLI usage/help output regression tests.
@details Verifies top-level and command-specific help output is human-readable,
contains command and option coverage, and excludes Doxygen tag leakage.
@satisfies REQ-068
"""

from aibar.cli import main
from click.testing import CliRunner


def test_main_invocation_without_subcommand_prints_human_usage() -> None:
    """
    @brief Verify bare `aibar` invocation prints human-readable help text with all example commands.
    @return {None} Function return value.
    @satisfies REQ-068
    """
    runner = CliRunner()
    result = runner.invoke(main, [])
    assert result.exit_code == 0  # nosec B101
    assert "Usage:" in result.output  # nosec B101
    assert "show --json" in result.output  # nosec B101
    assert "show --force" in result.output  # nosec B101
    assert "gnome-install" in result.output  # nosec B101
    assert "gnome-uninstall" in result.output  # nosec B101
    assert "--version" in result.output  # nosec B101
    assert "--upgrade" in result.output  # nosec B101
    assert "--uninstall" in result.output  # nosec B101
    assert "--enable-log" in result.output  # nosec B101
    assert "--disable-log" in result.output  # nosec B101
    assert "--enable-debug" in result.output  # nosec B101
    assert "--disable-debug" in result.output  # nosec B101
    assert "@brief" not in result.output  # nosec B101
    assert "@details" not in result.output  # nosec B101


def test_top_level_help_lists_commands_without_doxygen_fragments() -> None:
    """
    @brief Verify `aibar --help` lists commands including gnome-install/gnome-uninstall and excludes Doxygen fragments.
    @return {None} Function return value.
    @satisfies REQ-068
    """
    runner = CliRunner()
    result = runner.invoke(main, ["--help"])
    assert result.exit_code == 0  # nosec B101
    assert "Commands:" in result.output  # nosec B101
    assert "doctor" in result.output  # nosec B101
    assert "show" in result.output  # nosec B101
    assert "setup" in result.output  # nosec B101
    assert "gnome-install" in result.output  # nosec B101
    assert "gnome-uninstall" in result.output  # nosec B101
    assert "--version" in result.output  # nosec B101
    assert "--upgrade" in result.output  # nosec B101
    assert "--uninstall" in result.output  # nosec B101
    assert "--enable-log" in result.output  # nosec B101
    assert "--disable-log" in result.output  # nosec B101
    assert "--enable-debug" in result.output  # nosec B101
    assert "--disable-debug" in result.output  # nosec B101
    assert "@return" not in result.output  # nosec B101


def test_show_help_lists_force_and_json_options() -> None:
    """
    @brief Verify `aibar show --help` lists refresh and output options.
    @return {None} Function return value.
    @satisfies REQ-068
    """
    runner = CliRunner()
    result = runner.invoke(main, ["show", "--help"])
    assert result.exit_code == 0  # nosec B101
    assert "--json" in result.output  # nosec B101
    assert "--force" in result.output  # nosec B101
    assert "--provider" in result.output  # nosec B101
    assert "--window" in result.output  # nosec B101
