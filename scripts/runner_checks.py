"""Display the runner workspace and validate local PVER directories."""

import argparse
from pathlib import Path
import stat
import sys

from colorama import Fore, Style, just_fix_windows_console


def list_workspace():
    """
    Print the working directory and its immediate contents.
    """
    workspace = Path.cwd()
    print(f"{Fore.CYAN}Working directory: {workspace}{Style.RESET_ALL}")
    for entry in sorted(workspace.iterdir(), key=lambda item: item.name.casefold()):
        suffix = "/" if entry.is_dir() else ""
        print(f"  {entry.name}{suffix}")


def list_pvers(root):
    """
    Print PVER directories and check each for a workunit database.
    """
    pvers = sorted(
        (entry for entry in root.iterdir()
         if entry.name.casefold().startswith("pver_") and entry.is_dir()),
        key=lambda item: item.name.casefold(),
    )
    print(f"{Fore.CYAN}PVER environments in {root} ({len(pvers)}):{Style.RESET_ALL}")
    if not pvers:
        print("  (none)")
    for pver in pvers:
        try:
            is_valid = stat.S_ISREG((pver / "workunit.db3").stat().st_mode)
        except FileNotFoundError:
            is_valid = False
        if is_valid:
            print(f"  {pver.name}: {Fore.GREEN}valid{Style.RESET_ALL}")
        else:
            print(f"  {pver.name}: {Fore.RED}invalid (missing workunit.db3 file){Style.RESET_ALL}")


def main():
    """
    Run the selected runner check.
    """
    just_fix_windows_console()
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("workspace", help="List the current working directory")
    pvers = commands.add_parser("pvers", help="List local PVER directories")
    pvers.add_argument("root", type=Path, help="Directory containing PVERs")
    args = parser.parse_args()

    try:
        if args.command == "workspace":
            list_workspace()
        else:
            list_pvers(args.root)
    except OSError as error:
        print(f"{Fore.RED}Runner check failed: {error}{Style.RESET_ALL}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
