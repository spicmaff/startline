"""Read-only, bounded checks for the canonical eight-byte Unified format."""

import hashlib
from pathlib import Path
import zlib


def _check_block(block):
    rows, remainder = divmod(len(block), 8)
    if remainder or block[7::8].count(10) != rows or block[1::8].count(46) != rows:
        raise ValueError("expected x.xxxxx followed by LF")
    units = block[::8]
    if units.translate(None, b"01"):
        raise ValueError("invalid units digit")
    for pos in range(2, 7):
        if block[pos::8].translate(None, b"0123456789"):
            raise ValueError("invalid decimal digits")
    if b"1" in units and units.count(49) != block.count(b"1.00000\n"):
        raise ValueError("score above one")
    return rows


def inspect_file(path, rows, expected=None):
    """Require one complete gzip member and exactly rows records. Never extract."""
    if type(rows) is not int or rows < 1:
        raise ValueError("expected row count must be positive")
    path = Path(path)
    if path.is_symlink() or not path.is_file():
        raise ValueError("expected a regular file")
    digest, plain = hashlib.sha256(), hashlib.sha256()
    decoder = zlib.decompressobj(31)
    tail = b""
    total = 0
    with path.open("rb") as stream:
        while chunk := stream.read(256 * 1024):
            digest.update(chunk)
            while chunk:
                data = decoder.decompress(chunk, 1024 * 1024)
                if decoder.unused_data or (not data and len(decoder.unconsumed_tail) == len(chunk)):
                    raise ValueError("trailing bytes or stalled decoder")
                chunk = decoder.unconsumed_tail
                plain.update(data)
                block = tail + data
                end = len(block) // 8 * 8
                tail = block[end:]
                total += _check_block(block[:end])
                if total > rows:
                    raise ValueError("excess rows")
    if not decoder.eof or tail or total != rows:
        raise ValueError("truncated stream, partial line or row count mismatch")
    actual = digest.hexdigest()
    if expected is not None and actual != expected:
        raise ValueError("gzip SHA-256 differs from release manifest")
    return {"rows": total, "gzip_sha256": actual, "text_sha256": plain.hexdigest(),
            "release_match": expected is not None}


def verify_set(directory, manifest, role):
    """Require one directory containing precisely the five named assembly streams."""
    if role not in ("main", "reserve"):
        raise ValueError("unknown role")
    entries = manifest["assemblies"]
    if len(entries) != 5:
        raise ValueError("expected five assemblies")
    directory = Path(directory)
    expected = {key + ".txt.gz" for key in entries}
    if directory.is_symlink() or {p.name for p in directory.iterdir()} != expected:
        raise ValueError("directory must contain exactly the five assembly files")
    checked = {}
    for key, record in entries.items():
        path = directory / (key + ".txt.gz")
        if path.is_symlink() or not path.is_file():
            raise ValueError(f"{key} must be a regular file")
        if "size_bytes" in record[role] and path.stat().st_size != record[role]["size_bytes"]:
            raise ValueError(f"{key} compressed byte count differs from release manifest")
        checked[key] = inspect_file(path, record["rows"], record[role]["gzip_sha256"])
        if checked[key]["text_sha256"] != record[role]["text_sha256"]:
            raise ValueError("plaintext SHA-256 differs from release manifest")
    return checked
