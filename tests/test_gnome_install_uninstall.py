"""
@file
@brief Unit tests for `aibar gnome-install` and `aibar gnome-uninstall` CLI commands.
@details Validates extension source resolution from package location, GNOME Shell
metadata contract enforcement, source directory validation, file copy to target,
extension enable/disable via subprocess, and non-zero exit on missing source or
missing target directory. The conftest autouse fixture redirects the installation
target so no test can mutate the developer's real GNOME extension installation.
@satisfies TST-009, REQ-025, REQ-026, REQ-027, REQ-028, REQ-029, REQ-030, REQ-032, REQ-099, REQ-080, REQ-081, REQ-082
"""

import shutil
import tempfile
from pathlib import Path
from typing import Any
from unittest import mock

from aibar.cli import (
    _EXT_UUID,
    _resolve_extension_source_dir,
    _resolve_extension_target_dir,
    _validate_extension_metadata,
    main,
)
from click.testing import CliRunner

PROJECT_ROOT = Path(__file__).resolve().parents[1]
EXT_SRC_DIR = PROJECT_ROOT / "src" / "aibar" / "aibar" / "gnome-extension" / "aibar@aibar.panel"


class TestResolveExtensionSourceDirAtomic:
    """
    @brief Level 0 atomic tests for _resolve_extension_source_dir.
    @details Validates source directory resolution returns expected path
    relative to the package location.
    """

    def test_returns_path_object(self) -> None:
        """
        @brief Verify _resolve_extension_source_dir returns a Path instance.
        @satisfies REQ-025
        """
        result = _resolve_extension_source_dir()
        assert isinstance(result, Path)  # nosec B101

    def test_path_ends_with_extension_uuid(self) -> None:
        """
        @brief Verify resolved path ends with the extension UUID directory.
        @satisfies REQ-025
        """
        result = _resolve_extension_source_dir()
        assert result.name == "aibar@aibar.panel"  # nosec B101

    def test_path_parent_is_gnome_extension(self) -> None:
        """
        @brief Verify resolved path parent is gnome-extension directory.
        @satisfies REQ-025
        """
        result = _resolve_extension_source_dir()
        assert result.parent.name == "gnome-extension"  # nosec B101

    def test_source_dir_exists_in_dev(self) -> None:
        """
        @brief Verify source directory exists in development layout.
        @satisfies REQ-025
        """
        result = _resolve_extension_source_dir()
        assert result.is_dir(), f"Extension source not found at: {result}"  # nosec B101

    def test_source_dir_contains_metadata_json(self) -> None:
        """
        @brief Verify source directory contains metadata.json.
        @satisfies REQ-027
        """
        result = _resolve_extension_source_dir()
        assert (result / "metadata.json").is_file()  # nosec B101


class TestGnomeInstallAtomic:
    """
    @brief Level 0 atomic tests for gnome-install command.
    @details Validates command registration, source validation error paths,
    and colored output formatting using Click test runner with mocked filesystem.
    """

    def test_command_registered_in_main_group(self) -> None:
        """
        @brief Verify gnome-install is registered as a subcommand of main.
        @satisfies PRJ-008
        """
        runner = CliRunner()
        result = runner.invoke(main, ["gnome-install", "--help"])
        assert result.exit_code == 0  # nosec B101
        assert "Install or update" in result.output  # nosec B101

    def test_exit_nonzero_missing_source_dir(self) -> None:
        """
        @brief Verify gnome-install exits non-zero when source directory is missing.
        @satisfies REQ-030
        """
        runner = CliRunner()
        missing_source_dir = Path("/tmp/nonexistent_aibar_ext_src")  # nosec B108
        with mock.patch(
            "aibar.cli._resolve_extension_source_dir",
            return_value=missing_source_dir,
        ):
            result = runner.invoke(main, ["gnome-install"])
        assert result.exit_code != 0  # nosec B101
        assert "FAIL" in result.output  # nosec B101

    def test_exit_nonzero_missing_metadata_json(self) -> None:
        """
        @brief Verify gnome-install exits non-zero when metadata.json is missing.
        @satisfies REQ-027, REQ-030
        """
        runner = CliRunner()
        with tempfile.TemporaryDirectory() as tmpdir:
            src_dir = Path(tmpdir) / "ext_src"
            src_dir.mkdir()
            (src_dir / "extension.js").write_text("// test")
            with mock.patch(
                "aibar.cli._resolve_extension_source_dir",
                return_value=src_dir,
            ):
                result = runner.invoke(main, ["gnome-install"])
        assert result.exit_code != 0  # nosec B101
        assert "metadata.json" in result.output  # nosec B101

    def test_exit_nonzero_empty_source_dir(self) -> None:
        """
        @brief Verify gnome-install rejects placeholder metadata before any mutation.
        @details A source directory holding only a `{}` metadata document MUST abort with
        non-zero status and a `FAIL` diagnostic, and MUST NOT create or write the target
        directory.
        expected_output: non-zero exit code, `FAIL` marker, absent target directory.
        @satisfies REQ-027, REQ-030
        """
        runner = CliRunner()
        with tempfile.TemporaryDirectory() as tmpdir:
            src_dir = Path(tmpdir) / "ext_src"
            src_dir.mkdir()
            (src_dir / "metadata.json").write_text("{}")
            target_dir = Path(tmpdir) / "target"
            with (
                mock.patch(
                    "aibar.cli._resolve_extension_source_dir",
                    return_value=src_dir,
                ),
                mock.patch(
                    "aibar.cli._resolve_extension_target_dir",
                    return_value=target_dir,
                ),
                mock.patch("shutil.which", return_value=None),
            ):
                result = runner.invoke(main, ["gnome-install"])
            assert result.exit_code != 0  # nosec B101
            assert "FAIL" in result.output  # nosec B101
            assert not target_dir.exists()  # nosec B101

    def test_extension_target_dir_is_isolated_from_user_home(self) -> None:
        """
        @brief Verify the suite never targets the real user extension directory.
        @details The autouse conftest fixture redirects the installation target, so no
        `gnome-install`/`gnome-uninstall` execution performed by the suite can mutate
        `~/.local/share/gnome-shell/extensions/aibar@aibar.panel`.
        expected_output: resolved target path outside the user GNOME extensions root.
        @satisfies TST-009
        @satisfies REQ-026
        @satisfies REQ-081
        """
        user_extensions_root = (
            Path.home() / ".local" / "share" / "gnome-shell" / "extensions"
        )
        resolved_target = _resolve_extension_target_dir()
        assert user_extensions_root not in resolved_target.parents  # nosec B101


class TestValidateExtensionMetadataAtomic:
    """
    @brief Level 0 atomic tests for _validate_extension_metadata.
    @details Validates the GNOME Shell load contract enforced before any
    target-directory mutation and confirms every rejection returns a diagnostic.
    """

    def test_accepts_valid_metadata(self, tmp_path: Path) -> None:
        """
        @brief Verify a metadata document with uuid and shell-version is accepted.
        expected_output: None.
        @satisfies REQ-027
        """
        metadata_path = tmp_path / "metadata.json"
        metadata_path.write_text(
            '{"uuid": "aibar@aibar.panel", "shell-version": ["50"]}'
        )
        assert _validate_extension_metadata(metadata_path) is None  # nosec B101

    def test_rejects_empty_json_object(self, tmp_path: Path) -> None:
        """
        @brief Verify the `{}` placeholder metadata document is rejected.
        expected_output: diagnostic naming the missing uuid property.
        @satisfies REQ-027
        @satisfies REQ-030
        """
        metadata_path = tmp_path / "metadata.json"
        metadata_path.write_text("{}")
        diagnostic = _validate_extension_metadata(metadata_path)
        assert diagnostic is not None  # nosec B101
        assert "uuid" in diagnostic  # nosec B101

    def test_rejects_missing_shell_version(self, tmp_path: Path) -> None:
        """
        @brief Verify metadata without shell-version is rejected.
        expected_output: diagnostic naming the missing shell-version array.
        @satisfies REQ-027
        """
        metadata_path = tmp_path / "metadata.json"
        metadata_path.write_text('{"uuid": "aibar@aibar.panel"}')
        diagnostic = _validate_extension_metadata(metadata_path)
        assert diagnostic is not None  # nosec B101
        assert "shell-version" in diagnostic  # nosec B101

    def test_rejects_invalid_json(self, tmp_path: Path) -> None:
        """
        @brief Verify non-JSON metadata content is rejected.
        expected_output: diagnostic reporting invalid JSON.
        @satisfies REQ-027
        """
        metadata_path = tmp_path / "metadata.json"
        metadata_path.write_text("not-json")
        diagnostic = _validate_extension_metadata(metadata_path)
        assert diagnostic is not None  # nosec B101
        assert "not valid JSON" in diagnostic  # nosec B101

    def test_rejects_missing_metadata_file(self, tmp_path: Path) -> None:
        """
        @brief Verify an absent metadata file is rejected with a diagnostic.
        expected_output: diagnostic naming metadata.json.
        @satisfies REQ-027
        """
        diagnostic = _validate_extension_metadata(tmp_path / "metadata.json")
        assert diagnostic is not None  # nosec B101
        assert "metadata.json" in diagnostic  # nosec B101


class TestGnomeInstallComposed:
    """
    @brief Level 1 composed tests for gnome-install command.
    @details Validates full install flow with mocked target directory and
    gnome-extensions subprocess.
    """

    def test_copies_files_to_target(self) -> None:
        """
        @brief Verify gnome-install copies all source files to target directory.
        @satisfies REQ-026, REQ-029
        """
        runner = CliRunner()
        with tempfile.TemporaryDirectory() as tmpdir:
            src_dir = Path(tmpdir) / "ext_src"
            src_dir.mkdir()
            (src_dir / "metadata.json").write_text('{"uuid": "test", "shell-version": ["50"]}')
            (src_dir / "extension.js").write_text("// ext")
            (src_dir / "stylesheet.css").write_text("/* css */")

            target_dir = Path(tmpdir) / "target"

            with (
                mock.patch(
                    "aibar.cli._resolve_extension_source_dir",
                    return_value=src_dir,
                ),
                mock.patch("aibar.cli._resolve_extension_target_dir", return_value=target_dir),
                mock.patch("shutil.which", return_value=None),
            ):
                result = runner.invoke(main, ["gnome-install"])

            assert result.exit_code == 0, f"Unexpected exit: {result.output}"  # nosec B101
            assert target_dir.is_dir()  # nosec B101
            assert (target_dir / "metadata.json").is_file()  # nosec B101
            assert (target_dir / "extension.js").is_file()  # nosec B101
            assert (target_dir / "stylesheet.css").is_file()  # nosec B101

    def test_replaces_existing_files(self) -> None:
        """
        @brief Verify gnome-install replaces existing files in target directory.
        @satisfies REQ-029
        """
        runner = CliRunner()
        with tempfile.TemporaryDirectory() as tmpdir:
            src_dir = Path(tmpdir) / "ext_src"
            src_dir.mkdir()
            (src_dir / "metadata.json").write_text('{"uuid": "new", "shell-version": ["50"]}')

            target_dir = Path(tmpdir) / "target"
            target_dir.mkdir()
            (target_dir / "metadata.json").write_text('{"uuid": "old"}')

            with (
                mock.patch(
                    "aibar.cli._resolve_extension_source_dir",
                    return_value=src_dir,
                ),
                mock.patch("aibar.cli._resolve_extension_target_dir", return_value=target_dir),
                mock.patch("shutil.which", return_value=None),
            ):
                result = runner.invoke(main, ["gnome-install"])

            assert result.exit_code == 0, f"Unexpected exit: {result.output}"  # nosec B101
            content = (target_dir / "metadata.json").read_text()
            assert '"new"' in content  # nosec B101

    def test_enables_extension_via_gnome_extensions(self) -> None:
        """
        @brief Verify install-mode gnome-install calls gnome-extensions enable after copy.
        @satisfies REQ-032
        """
        runner = CliRunner()
        with tempfile.TemporaryDirectory() as tmpdir:
            src_dir = Path(tmpdir) / "ext_src"
            src_dir.mkdir()
            (src_dir / "metadata.json").write_text('{"uuid": "test", "shell-version": ["50"]}')

            target_dir = Path(tmpdir) / "target"

            with (
                mock.patch(
                    "aibar.cli._resolve_extension_source_dir",
                    return_value=src_dir,
                ),
                mock.patch("aibar.cli._resolve_extension_target_dir", return_value=target_dir),
                mock.patch("shutil.which", return_value="/usr/bin/gnome-extensions"),
                mock.patch("subprocess.run") as mock_run,
            ):
                mock_run.return_value = mock.MagicMock(returncode=0)
                result = runner.invoke(main, ["gnome-install"])

            assert result.exit_code == 0, f"Unexpected exit: {result.output}"  # nosec B101
            mock_run.assert_called_once_with(
                ["gnome-extensions", "enable", _EXT_UUID],
                check=False,
                capture_output=True,
            )

    def test_update_mode_executes_disable_copy_enable_order(self) -> None:
        """
        @brief Verify update-mode gnome-install performs disable -> copy -> enable order.
        @satisfies REQ-032
        @satisfies TST-009
        """
        runner = CliRunner()
        operation_sequence: list[str] = []
        original_copy2 = shutil.copy2

        def tracking_run(
            args: list[str], check: bool, capture_output: bool
        ) -> mock.MagicMock:
            operation_sequence.append(args[1])
            return mock.MagicMock(returncode=0)

        def tracking_copy2(src: str, dst: str) -> str:
            operation_sequence.append("copy")
            return original_copy2(src, dst)

        with tempfile.TemporaryDirectory() as tmpdir:
            src_dir = Path(tmpdir) / "ext_src"
            src_dir.mkdir()
            (src_dir / "metadata.json").write_text('{"uuid": "test", "shell-version": ["50"]}')
            (src_dir / "extension.js").write_text("// ext")

            target_dir = Path(tmpdir) / "target"
            target_dir.mkdir()
            (target_dir / "metadata.json").write_text('{"uuid": "old"}')

            with (
                mock.patch(
                    "aibar.cli._resolve_extension_source_dir",
                    return_value=src_dir,
                ),
                mock.patch("aibar.cli._resolve_extension_target_dir", return_value=target_dir),
                mock.patch("shutil.which", return_value="/usr/bin/gnome-extensions"),
                mock.patch("subprocess.run", side_effect=tracking_run),
                mock.patch("shutil.copy2", side_effect=tracking_copy2),
            ):
                result = runner.invoke(main, ["gnome-install"])

            assert result.exit_code == 0, f"Unexpected exit: {result.output}"  # nosec B101
            assert operation_sequence[0] == "disable"  # nosec B101
            assert operation_sequence[-1] == "enable"  # nosec B101
            assert "copy" in operation_sequence[1:-1]  # nosec B101

    def test_update_mode_waits_for_state_settlement_before_enable(self) -> None:
        """
        @brief Verify update-mode gnome-install probes Shell state before enable.
        @details `gnome-extensions disable` completes asynchronously inside GNOME Shell
        (the CLI reply precedes the Shell-side unload), so an immediate enable can
        arrive while the extension is still DISABLING and be dropped, leaving the
        extension unloaded after `--upgrade`. Reproducer: with a successful disable,
        the update flow MUST poll `gnome-extensions info` and MUST issue `enable`
        only after the state probe reports a non-ACTIVE state.
        expected_output: exit code 0 and subprocess argv sequence exactly
        `["disable", "info", "enable"]`.
        @satisfies REQ-032
        @satisfies REQ-099
        @satisfies TST-009
        """
        runner = CliRunner()
        operation_sequence: list[str] = []

        def sequencing_run(
            args: list[str], check: bool, capture_output: bool
        ) -> mock.MagicMock:
            operation_sequence.append(args[1])
            if args[1] == "disable":
                return mock.MagicMock(returncode=0)
            if args[1] == "info":
                return mock.MagicMock(returncode=0, stdout=b"  State: INACTIVE\n")
            return mock.MagicMock(returncode=0)

        with tempfile.TemporaryDirectory() as tmpdir:
            src_dir = Path(tmpdir) / "ext_src"
            src_dir.mkdir()
            (src_dir / "metadata.json").write_text(
                '{"uuid": "test", "shell-version": ["50"]}'
            )
            (src_dir / "extension.js").write_text("// ext")

            target_dir = Path(tmpdir) / "target"
            target_dir.mkdir()
            (target_dir / "metadata.json").write_text('{"uuid": "old"}')

            with (
                mock.patch(
                    "aibar.cli._resolve_extension_source_dir",
                    return_value=src_dir,
                ),
                mock.patch(
                    "aibar.cli._resolve_extension_target_dir", return_value=target_dir
                ),
                mock.patch("shutil.which", return_value="/usr/bin/gnome-extensions"),
                mock.patch("subprocess.run", side_effect=sequencing_run),
                mock.patch("aibar.cli.time.sleep"),
            ):
                result = runner.invoke(main, ["gnome-install"])

            assert result.exit_code == 0, f"Unexpected exit: {result.output}"  # nosec B101
            assert operation_sequence == ["disable", "info", "enable"]  # nosec B101

    def test_update_mode_masks_missing_extension_disable_error_and_continues(self) -> None:
        """
        @brief Verify update-mode gnome-install masks missing-extension disable failures.
        @details Simulates non-zero disable result, then verifies command continues to copy
        files and execute enable path without exposing raw subprocess error text.
        @satisfies REQ-099
        @satisfies TST-009
        """
        runner = CliRunner()
        with tempfile.TemporaryDirectory() as tmpdir:
            src_dir = Path(tmpdir) / "ext_src"
            src_dir.mkdir()
            (src_dir / "metadata.json").write_text('{"uuid": "test", "shell-version": ["50"]}')

            target_dir = Path(tmpdir) / "target"
            target_dir.mkdir()
            (target_dir / "metadata.json").write_text('{"uuid": "old"}')

            disable_result = mock.MagicMock(returncode=1, stderr=b"No such extension")
            enable_result = mock.MagicMock(returncode=0)
            with (
                mock.patch(
                    "aibar.cli._resolve_extension_source_dir",
                    return_value=src_dir,
                ),
                mock.patch("aibar.cli._resolve_extension_target_dir", return_value=target_dir),
                mock.patch("shutil.which", return_value="/usr/bin/gnome-extensions"),
                mock.patch("subprocess.run", side_effect=[disable_result, enable_result]) as mock_run,
            ):
                result = runner.invoke(main, ["gnome-install"])

            assert result.exit_code == 0, f"Unexpected exit: {result.output}"  # nosec B101
            assert "Disable returned non-zero; extension may be absent. Continuing update." in result.output  # nosec B101
            assert "No such extension" not in result.output  # nosec B101
            assert mock_run.call_count == 2  # nosec B101
            assert mock_run.call_args_list[0].args[0] == ["gnome-extensions", "disable", _EXT_UUID]  # nosec B101
            assert mock_run.call_args_list[1].args[0] == ["gnome-extensions", "enable", _EXT_UUID]  # nosec B101

    def test_colored_output_contains_status_markers(self) -> None:
        """
        @brief Verify gnome-install produces colored formatted output with status markers.
        @satisfies REQ-028
        """
        runner = CliRunner()
        with tempfile.TemporaryDirectory() as tmpdir:
            src_dir = Path(tmpdir) / "ext_src"
            src_dir.mkdir()
            (src_dir / "metadata.json").write_text('{"uuid": "test", "shell-version": ["50"]}')

            target_dir = Path(tmpdir) / "target"

            with (
                mock.patch(
                    "aibar.cli._resolve_extension_source_dir",
                    return_value=src_dir,
                ),
                mock.patch("aibar.cli._resolve_extension_target_dir", return_value=target_dir),
                mock.patch("shutil.which", return_value=None),
            ):
                result = runner.invoke(main, ["gnome-install"])

            assert result.exit_code == 0  # nosec B101
            assert "OK" in result.output  # nosec B101
            assert "Installation complete" in result.output  # nosec B101

    def test_invalid_metadata_preserves_existing_install(self) -> None:
        """
        @brief Verify invalid source metadata never overwrites a valid installation.
        @details Reproducer for the production corruption defect: a source tree whose
        `metadata.json` is the `{}` placeholder must abort before the update flow runs, so
        the installed metadata document stays byte-identical and no
        `gnome-extensions disable`/`enable` subprocess executes. The assertion proves the
        defect cannot recur even when a caller omits target-directory isolation.
        expected_output: non-zero exit, `FAIL` marker, unchanged target metadata, zero
        subprocess executions.
        @satisfies REQ-027
        @satisfies REQ-029
        @satisfies REQ-030
        @satisfies TST-009
        """
        runner = CliRunner()
        installed_metadata = '{"uuid": "aibar@aibar.panel", "shell-version": ["50"]}'
        with tempfile.TemporaryDirectory() as tmpdir:
            src_dir = Path(tmpdir) / "ext_src"
            src_dir.mkdir()
            (src_dir / "metadata.json").write_text("{}")
            (src_dir / "extension.js").write_text("// placeholder")

            target_dir = Path(tmpdir) / "target"
            target_dir.mkdir()
            (target_dir / "metadata.json").write_text(installed_metadata)

            with (
                mock.patch(
                    "aibar.cli._resolve_extension_source_dir",
                    return_value=src_dir,
                ),
                mock.patch(
                    "aibar.cli._resolve_extension_target_dir",
                    return_value=target_dir,
                ),
                mock.patch("shutil.which", return_value="/usr/bin/gnome-extensions"),
                mock.patch("subprocess.run") as mock_run,
            ):
                result = runner.invoke(main, ["gnome-install"])

            assert result.exit_code != 0  # nosec B101
            assert "FAIL" in result.output  # nosec B101
            assert (target_dir / "metadata.json").read_text() == installed_metadata  # nosec B101
            assert not (target_dir / "extension.js").exists()  # nosec B101
            mock_run.assert_not_called()

    def test_default_target_isolation_confines_install_to_fixture_directory(self) -> None:
        """
        @brief Verify the autouse isolation fixture confines a real install to a temp path.
        @details Invokes `gnome-install` with the real package extension source and without
        any target-directory mock, so the resolved target comes exclusively from the
        conftest isolation fixture. No user-home extension directory may be touched.
        expected_output: exit 0 plus copied extension files inside the isolated target.
        @satisfies TST-009
        @satisfies REQ-026
        @satisfies REQ-029
        """
        runner = CliRunner()
        isolated_target = _resolve_extension_target_dir()
        with mock.patch("shutil.which", return_value=None):
            result = runner.invoke(main, ["gnome-install"])
        assert result.exit_code == 0, f"Unexpected exit: {result.output}"  # nosec B101
        assert (isolated_target / "metadata.json").is_file()  # nosec B101
        assert (isolated_target / "extension.js").is_file()  # nosec B101


class TestGnomeUninstallAtomic:
    """
    @brief Level 0 atomic tests for gnome-uninstall command.
    @details Validates command registration and error path for missing extension directory.
    """

    def test_command_registered_in_main_group(self) -> None:
        """
        @brief Verify gnome-uninstall is registered as a subcommand of main.
        """
        runner = CliRunner()
        result = runner.invoke(main, ["gnome-uninstall", "--help"])
        assert result.exit_code == 0  # nosec B101
        assert "Remove" in result.output  # nosec B101

    def test_exit_nonzero_missing_extension_dir(self) -> None:
        """
        @brief Verify gnome-uninstall exits non-zero when extension directory is missing.
        @satisfies REQ-082
        """
        runner = CliRunner()
        missing_target_dir = Path("/tmp/nonexistent_aibar_ext_target")  # nosec B108
        with mock.patch(
            "aibar.cli._resolve_extension_target_dir",
            return_value=missing_target_dir,
        ):
            result = runner.invoke(main, ["gnome-uninstall"])
        assert result.exit_code != 0  # nosec B101
        assert "FAIL" in result.output  # nosec B101


class TestGnomeUninstallComposed:
    """
    @brief Level 1 composed tests for gnome-uninstall command.
    @details Validates full uninstall flow with mocked target directory and
    gnome-extensions subprocess.
    """

    def test_removes_extension_directory(self) -> None:
        """
        @brief Verify gnome-uninstall removes the entire extension directory.
        @satisfies REQ-081
        """
        runner = CliRunner()
        with tempfile.TemporaryDirectory() as tmpdir:
            target_dir = Path(tmpdir) / "ext_target"
            target_dir.mkdir()
            (target_dir / "metadata.json").write_text('{"uuid": "test"}')
            (target_dir / "extension.js").write_text("// ext")

            with (
                mock.patch("aibar.cli._resolve_extension_target_dir", return_value=target_dir),
                mock.patch("shutil.which", return_value=None),
            ):
                result = runner.invoke(main, ["gnome-uninstall"])

            assert result.exit_code == 0, f"Unexpected exit: {result.output}"  # nosec B101
            assert not target_dir.exists()  # nosec B101

    def test_disables_extension_before_removal(self) -> None:
        """
        @brief Verify gnome-uninstall calls gnome-extensions disable before removing files.
        @satisfies REQ-080
        """
        runner = CliRunner()
        call_order: list[str] = []

        original_rmtree = shutil.rmtree

        def tracking_rmtree(*args: Any, **kwargs: Any) -> None:
            call_order.append("rmtree")
            original_rmtree(*args, **kwargs)

        def tracking_run(*args: Any, **kwargs: Any) -> mock.MagicMock:
            call_order.append("disable")
            return mock.MagicMock(returncode=0)

        with tempfile.TemporaryDirectory() as tmpdir:
            target_dir = Path(tmpdir) / "ext_target"
            target_dir.mkdir()
            (target_dir / "metadata.json").write_text('{"uuid": "test"}')

            with (
                mock.patch("aibar.cli._resolve_extension_target_dir", return_value=target_dir),
                mock.patch("shutil.which", return_value="/usr/bin/gnome-extensions"),
                mock.patch("subprocess.run", side_effect=tracking_run),
                mock.patch("shutil.rmtree", side_effect=tracking_rmtree),
            ):
                result = runner.invoke(main, ["gnome-uninstall"])

            assert result.exit_code == 0, f"Unexpected exit: {result.output}"  # nosec B101
            assert call_order == ["disable", "rmtree"], (  # nosec B101
                f"Expected disable before rmtree, got: {call_order}"
            )

    def test_colored_output_contains_status_markers(self) -> None:
        """
        @brief Verify gnome-uninstall produces colored formatted output with status markers.
        @satisfies REQ-028
        """
        runner = CliRunner()
        with tempfile.TemporaryDirectory() as tmpdir:
            target_dir = Path(tmpdir) / "ext_target"
            target_dir.mkdir()
            (target_dir / "metadata.json").write_text('{"uuid": "test"}')

            with (
                mock.patch("aibar.cli._resolve_extension_target_dir", return_value=target_dir),
                mock.patch("shutil.which", return_value=None),
            ):
                result = runner.invoke(main, ["gnome-uninstall"])

            assert result.exit_code == 0  # nosec B101
            assert "OK" in result.output  # nosec B101
            assert "Uninstallation complete" in result.output  # nosec B101
