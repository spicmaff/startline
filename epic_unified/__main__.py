"""Replay, check and score EPIC transcription initiation predictions."""

import argparse
import gzip
import json
from pathlib import Path
import tempfile
import zlib

from . import __version__, replay
from .integrity import inspect_file, verify_set
from .metrics import evaluate
from .replay import release as manifest
from .ranking import rank_scores, render


def demo():
    # Two synthetic strands, with a tie and a masked position.
    scores = [2.4, None, 1.0, 2.4, None, -0.5]
    counts = [5, 0, 0, 2, 0, 1]
    levels = rank_scores(scores)
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp) / "fixture.txt.gz"
        path.write_bytes(gzip.compress(b"".join(render(levels)), mtime=0))
        audit = inspect_file(path, len(levels))
    return {"source": "synthetic", "levels": levels, "audit": audit,
            "metrics": evaluate(counts, [v / 100000 for v in levels])}


def main(argv=None, *, prog="epic-unified"):
    cli = argparse.ArgumentParser(prog=prog, description=__doc__)
    cli.add_argument("--version", action="version", version=__version__)
    sub = cli.add_subparsers(dest="cmd", required=True)
    sub.add_parser("demo", help="run a six-row synthetic example")
    replay.add_arguments(sub.add_parser(
        "replay", help="rank two strands of component scores from JSON",
        description="Combine and rank the plus and minus strands of a small JSON fixture.",
    ))
    sub.add_parser("manifest", help="show the frozen five-assembly record")
    check = sub.add_parser("check", help="stream one canonical EPIC gzip")
    check.add_argument("path", type=Path)
    check.add_argument("--rows", type=int, required=True)
    check.add_argument("--sha256")
    batch = sub.add_parser("verify", help="match a whole set against the frozen manifest")
    batch.add_argument("directory", type=Path)
    batch.add_argument("--role", required=True, choices=["main", "reserve"])
    score = sub.add_parser("score", help="score a small JSON file with counts and scores")
    score.add_argument("path", type=Path)
    args = cli.parse_args(argv)
    try:
        if args.cmd == "manifest":
            result = manifest()
        elif args.cmd == "replay":
            result = replay.run(args)
        elif args.cmd == "demo":
            result = demo()
        elif args.cmd == "check":
            result = inspect_file(args.path, args.rows, args.sha256)
        elif args.cmd == "verify":
            result = verify_set(args.directory, manifest(), args.role)
        else:
            payload = json.loads(args.path.read_text(encoding="utf-8"))
            result = evaluate(payload["counts"], payload["scores"])
        print(json.dumps(result, indent=2, sort_keys=True, allow_nan=False))
    except (OSError, EOFError, ValueError, OverflowError, TypeError, KeyError, zlib.error) as error:
        cli.error(str(error))


if __name__ == "__main__":
    main()
