"""Display the runner workspace and available local PVER directories."""

import argparse
from pathlib import Path
import sys


def list_workspace():
    """Print the working directory and its immediate contents."""
    workspace = Path.cwd()
    print(f"Working directory: {workspace}")
    for entry in sorted(workspace.iterdir(), key=lambda item: item.name.casefold()):
        suffix = "/" if entry.is_dir() else ""
        print(f"  {entry.name}{suffix}")


def list_pvers(root):
    """Print the immediate PVER directories and their count."""
    pvers = sorted(
        (entry for entry in root.iterdir()
         if entry.name.casefold().startswith("pver_") and entry.is_dir()),
        key=lambda item: item.name.casefold(),
    )
    print(f"PVER environments in {root} ({len(pvers)}):")
    if not pvers:
        print("  (none)")
    for pver in pvers:
        print(f"  {pver.name}")


def main():
    """Run the selected runner check."""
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
        print(f"Runner check failed: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
