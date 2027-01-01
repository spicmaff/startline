"""Render the two README figures from one dated EPIC Overview snapshot."""

import csv
from pathlib import Path
from xml.sax.saxutils import escape

DOCS = Path(__file__).resolve().parents[1] / "docs"
SOURCE = DOCS / "leaderboard-2027-01-01.csv"
TRACKS = {
    "Overall": "Общий зачёт",
    "Moth": "Огнёвка",
    "Oyster": "Устрица",
    "Milkweed bug": "Клоп",
    "Dogfish": "Акула",
    "Octopus": "Осьминог",
}


def read_ranks():
    with SOURCE.open(encoding="utf-8", newline="") as stream:
        reader = csv.reader(stream)
        if next(reader) != ["Track", "Startline", "CNN", "Dinuc"]:
            raise ValueError("unexpected leaderboard columns")
        rows = [(name, int(rank), int(cnn), int(dinuc)) for name, rank, cnn, dinuc in reader]
    if [row[0] for row in rows] != list(TRACKS) or any(min(row[1:]) < 1 for row in rows):
        raise ValueError("invalid EPIC Overview snapshot")
    return rows


def render(rows, *, russian):
    """The middle rule is zero. Positive bars mean Startline ranked higher."""
    title = "Места в публичном рейтинге" if russian else "Public leaderboard ranks"
    heading = "Места" if russian else "Rank"
    comparison = "Разница с CNN" if russian else "Gap vs CNN"

    def label(name):
        return TRACKS[name] if russian else name

    desc = "Startline / CNN / Dinuc. " + ". ".join(
        f"{label(name)} {rank} / {cnn} / {dinuc}" for name, rank, cnn, dinuc in rows
    )
    out = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="960" height="368" '
        'viewBox="0 0 960 368" role="img" aria-labelledby="title summary">',
        f'<title id="title">{title} · {SOURCE.stem[-10:]}</title>',
        f'<desc id="summary">{escape(desc)}</desc>',
        '<rect x="1" y="1" width="958" height="366" rx="14" fill="#f5f8fa" stroke="#cfdae2"/>',
        '<rect x="12" y="56" width="936" height="48" rx="8" fill="#dbeeea"/>',
        '<path d="M578 20V346 M688 57V346" stroke="#b3c5ce"/>',
        '<g font-family="DejaVu Sans, Arial, sans-serif" font-size="21" fill="#16293a">',
    ]

    def text(x, y, value, anchor="middle", color="#16293a", weight="normal"):
        out.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-weight="{weight}" '
                   f'fill="{color}">{escape(str(value))}</text>')

    text(32, 37, heading, "start", weight="bold")
    for x, name in [(278, "Startline"), (404, "CNN"), (516, "Dinuc"), (760, comparison)]:
        text(x, 37, name, weight="bold")
    # Keep one scale on both sides, reserving room for signed labels.
    step = min(
        66 / max(1, max(r - c for _, r, c, _ in rows)),
        185 / max(1, max(c - r for _, r, c, _ in rows)),
    )
    for index, (name, rank, cnn, dinuc) in enumerate(rows):
        y = 80 + index * 50
        weight = "bold" if index == 0 else "normal"
        text(32, y + 7, label(name), "start", weight=weight)
        text(278, y + 7, rank, color="#006959", weight="bold")
        text(404, y + 7, cnn, weight=weight)
        text(516, y + 7, dinuc, weight=weight)
        delta = cnn - rank
        color = "#006959" if delta >= 0 else "#ad421f"
        end = 688 + round(step * delta)
        if delta:
            out.append(f'<rect x="{min(688, end)}" y="{y-7}" width="{abs(end-688)}" '
                       f'height="14" rx="3" fill="{color}"/>')
        pos = end + 10 if delta >= 0 else end - 10
        text(pos, y + 7, f"{delta:+d}" if delta else "0",
             "start" if delta >= 0 else "end", color, "bold")
    return "\n".join(out + ["</g>", "</svg>", ""])


if __name__ == "__main__":
    data = read_ranks()
    for lang in ("en", "ru"):
        (DOCS / f"ranks.{lang}.svg").write_bytes(render(data, russian=lang == "ru").encode())
