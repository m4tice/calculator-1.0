"""
Tests for the self-hosted runner checks.
"""

from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from colorama import Fore, Style


# Resolve the script relative to this test file, regardless of the current directory.
SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "runner_checks.py"


class TestRunnerChecks(unittest.TestCase):
    """
    Exercise the runner checks through their command-line interface.
    """

    def test_workspace_lists_hidden_and_regular_entries(self):
        """
        Verify that the workspace command lists both hidden and regular entries.
        """
        # TemporaryDirectory cleans up the test files when the block exits.
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / ".hidden").touch()
            (root / "folder").mkdir()
            # Run the real CLI with this temporary folder as its working directory.
            # Use the test's Python interpreter, capture text output, and require success.
            result = subprocess.run(
                [sys.executable, str(SCRIPT), "workspace"],
                cwd=root, capture_output=True, text=True, check=True,
            )
            self.assertIn(f"{Fore.CYAN}Working directory: {root}{Style.RESET_ALL}", result.stdout)
            self.assertIn("  .hidden\n", result.stdout)
            self.assertIn("  folder/\n", result.stdout)

    def test_pvers_lists_only_matching_directories(self):
        """
        Verify that the pvers command lists only directories matching the PVER pattern.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            # Include non-matching entries and
            # create PVERs out of order
            # to check filtering and sorting.
            (root / "PVER_2").mkdir()
            (root / "PVER_1").mkdir()
            (root / "PVER_1" / "workunit.db3").touch()
            (root / "PVER_2" / "workunit.db3").touch()
            (root / "other").mkdir()
            (root / "PVER_file").touch()
            result = subprocess.run(
                [sys.executable, str(SCRIPT), "pvers", str(root)],
                capture_output=True, text=True, check=True,
            )
            self.assertEqual(
                result.stdout,
                f"{Fore.CYAN}PVER environments in {root} (2):{Style.RESET_ALL}\n"
                f"  PVER_1: {Fore.GREEN}valid{Style.RESET_ALL}\n"
                f"  PVER_2: {Fore.GREEN}valid{Style.RESET_ALL}\n",
            )

    def test_pvers_reports_all_invalid_environments(self):
        """
        Verify that the pvers command reports all invalid environments.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "PVER_1").mkdir()
            (root / "PVER_1" / "workunit.db3").touch()
            (root / "PVER_2").mkdir()
            (root / "PVER_3" / "workunit.db3").mkdir(parents=True)

            # Report missing files and directories named workunit.db3 as invalid without failing.
            result = subprocess.run(
                [sys.executable, str(SCRIPT), "pvers", str(root)],
                capture_output=True, text=True, check=True,
            )
            self.assertEqual(
                result.stdout,
                f"{Fore.CYAN}PVER environments in {root} (3):{Style.RESET_ALL}\n"
                f"  PVER_1: {Fore.GREEN}valid{Style.RESET_ALL}\n"
                f"  PVER_2: {Fore.RED}invalid (missing workunit.db3 file){Style.RESET_ALL}\n"
                f"  PVER_3: {Fore.RED}invalid (missing workunit.db3 file){Style.RESET_ALL}\n",
            )
            self.assertEqual(result.stderr, "")

    def test_empty_and_missing_pver_root(self):
        """
        Verify that the pvers command handles empty and missing PVER root directories correctly.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            # An existing empty directory should succeed and report zero environments.
            empty = subprocess.run(
                [sys.executable, str(SCRIPT), "pvers", str(root)],
                capture_output=True, text=True, check=True,
            )
            self.assertEqual(
                empty.stdout,
                f"{Fore.CYAN}PVER environments in {root} (0):{Style.RESET_ALL}\n  (none)\n",
            )

            # A missing directory should fail; check=False lets us inspect the error.
            missing = subprocess.run(
                [sys.executable, str(SCRIPT), "pvers", str(root / "missing")],
                capture_output=True, text=True, check=False,
            )
            self.assertNotEqual(missing.returncode, 0)
            self.assertIn("Runner check failed:", missing.stderr)


if __name__ == "__main__":
    unittest.main()
