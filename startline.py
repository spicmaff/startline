"""Startline command line. The legacy epic-unified entry point stays available."""

from epic_unified.__main__ import main as _main


def main(argv=None):
    return _main(argv, prog="startline")


if __name__ == "__main__":
    main()
