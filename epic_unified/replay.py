"""Replay a small pair of aligned, precomputed component tracks."""

import argparse
import gzip
import json
import math
from pathlib import Path
import struct

from .integrity import inspect_file
from .ranking import rank_scores, render


def release():
    return json.loads(Path(__file__).with_name("release.json").read_text(encoding="utf-8"))


COMPONENTS = {
    "CNN": ("cnn",),
    "bag": ("depth", "cnn", "wide"),
    "deep": ("seed2", "joint"),
}


def combine(model, row):
    """Combine one position. A null row masks that position on this strand."""
    if row is None:
        return None
    names = COMPONENTS[model]
    if not isinstance(row, dict) or set(row) != set(names):
        raise ValueError(f"{model} requires exactly {', '.join(names)}")
    if any(type(x) not in (int, float) or not math.isfinite(x) for x in row.values()):
        raise ValueError("expected finite component scores")
    if model == "CNN":
        result = row["cnn"]
    elif model == "bag":
        result = .5 * row["depth"] + .25 * row["cnn"] + .25 * row["wide"]
    else:
        result = .5 * (row["seed2"] + row["joint"])
    # The historical dense file stored one binary32 per row before sorting.
    value, = struct.unpack(">f", struct.pack(">f", result))
    if not math.isfinite(value):
        raise ValueError("score outside binary32 range")
    return value


def replay(payload, role="main"):
    if role not in ("main", "reserve"):
        raise ValueError("unknown role")
    if not isinstance(payload, dict) or set(payload) != {"assembly", "plus", "minus"}:
        raise ValueError("expected assembly, plus and minus")
    name = payload["assembly"]
    entries = release()["assemblies"]
    if not isinstance(name, str) or name not in entries:
        raise ValueError("unknown assembly")
    model = entries[name][role]["model"]
    plus, minus = payload["plus"], payload["minus"]
    if not isinstance(plus, list) or not isinstance(minus, list) or not plus or len(plus) != len(minus):
        raise ValueError("two nonempty strands of equal length required")
    if any((a is None) != (b is None) for a, b in zip(plus, minus, strict=True)):
        raise ValueError("strand masks disagree")
    levels = rank_scores([combine(model, row) for row in plus + minus])
    return {"assembly": name, "model": model, "role": role, "levels": levels}


def export(result, path):
    """Write a new file only. The output must be outside any frozen release."""
    levels = result["levels"]
    data = b"".join(render(levels))
    with Path(path).open("xb") as stream:
        with gzip.GzipFile(filename="", fileobj=stream, mode="wb", mtime=0, compresslevel=5) as gz:
            gz.write(data)
    return inspect_file(path, len(levels))


def add_arguments(cli):
    cli.add_argument("fixture", type=Path)
    cli.add_argument("--role", choices=["main", "reserve"], default="main")
    cli.add_argument("--output", type=Path, help="optional new .txt.gz file")


def run(args):
    result = replay(json.loads(args.fixture.read_text(encoding="utf-8")), args.role)
    if args.output:
        result["audit"] = export(result, args.output)
    return result


def main(argv=None):
    cli = argparse.ArgumentParser(description=__doc__)
    add_arguments(cli)
    args = cli.parse_args(argv)
    try:
        print(json.dumps(run(args), indent=2, allow_nan=False))
    except (OSError, ValueError, TypeError, OverflowError) as error:
        cli.error(str(error))


if __name__ == "__main__":
    main()
