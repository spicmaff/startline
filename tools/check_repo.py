"""Static release checks. Run with Python 3.10+ in a clean source tree."""

import ast
import hashlib
import json
from pathlib import Path
import re
from xml.etree import ElementTree

if __package__:
    from . import render_ranks
else:
    import render_ranks

ROOT = Path(__file__).resolve().parents[1]
FILES = frozenset("""
.gitattributes
.github/workflows/checks.yml
.gitignore
NOTICE.md
README.md
README.ru.md
docs/banner.svg
docs/leaderboard-2027-01-01.csv
docs/mark.svg
docs/mechanics/README.md
docs/mechanics/README.ru.md
docs/mechanics/angles.html
docs/mechanics/cover.svg
docs/mechanics/interval.svg
docs/mechanics/opposite.svg
docs/mechanics/same.svg
docs/method.md
docs/ranks.en.svg
docs/ranks.ru.svg
docs/reproduce.md
docs/sources.json
docs/submission.md
epic_unified/__init__.py
epic_unified/__main__.py
epic_unified/integrity.py
epic_unified/metrics.py
epic_unified/ranking.py
epic_unified/release.json
epic_unified/replay.py
examples/mini.json
examples/strands.json
pyproject.toml
research/README.md
research/decision.py
research/deep.py
research/judge.py
research/oof.py
research/scores.py
startline.py
tests/__init__.py
tests/test_interface.py
tests/test_reference.py
tests/test_replay.py
tools/check_repo.py
tools/render_ranks.py
""".split())


def require(test, message):
    if not test:
        raise ValueError(message)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check_file(name):
    p = ROOT / name
    require(not p.is_symlink() and p.resolve() == p and p.is_file(), name)
    data = p.read_bytes()
    require(len(data) < 256_000 and b"\0" not in data and b"\r" not in data, name)
    require(not data or data.endswith(b"\n"), name + " missing LF")
    body = data.decode("utf-8")
    require(not re.search(r"[ \t]+$", body, flags=re.M), name + " trailing spaces")
    require(not re.search(r"(?i)(?:/home/[\w.-]+/|[A-Z]:\\Users\\|-----BEGIN [\w ]*PRIVATE KEY|github_pat_[\w]{20,}|gh[pousr]_[\w]{20,}|sk-[\w-]{25,})", body), name)
    if name.endswith(".py"):
        ast.parse(body, filename=name)
    if name.endswith(".json"):
        json.loads(body)
    if name.endswith(".md"):
        links = re.findall(r"\]\(([^)]+)\)", body)
        links.extend(re.findall(r'(?:href|src)="([^"]+)"', body))
        for link in links:
            if link.startswith("https://"):
                continue
            target = (p.parent / link.split("#", 1)[0]).resolve()
            require(target.is_relative_to(ROOT) and target.relative_to(ROOT).as_posix() in FILES, link)
    if name.endswith(".svg"):
        svg = ElementTree.fromstring(body)
        ids = {node.attrib["id"] for node in svg.iter() if "id" in node.attrib}
        require("@import" not in body.lower(), name)
        for ref in re.findall(r"url\(([^)]*)\)", body, flags=re.I):
            require(ref.startswith("#") and ref[1:] in ids, name)
        for node in svg.iter():
            require(node.tag.split("}")[-1] in {"svg", "title", "desc", "defs", "linearGradient",
                    "stop", "pattern", "path", "g", "rect", "text", "radialGradient",
                    "circle", "use", "style"}, node.tag)
            for key, value in node.attrib.items():
                attr = key.split("}")[-1].lower()
                require(not attr.startswith("on"), name)
                if attr == "href":
                    require(node.tag.endswith("}use") and value.startswith("#") and value[1:] in ids, name)


def check_submission(assemblies):
    """Match the five human-readable upload choices to the frozen main set."""
    name = "docs/submission.md"
    text = (ROOT / name).read_text(encoding="utf-8")
    rows = [line for line in text.splitlines() if line.startswith("| `")]
    require(len(rows) == len(assemblies) == 5, name + " file count")
    for key, row in assemblies.items():
        main = row["main"]
        model = main["model"]
        label = "CNN" if model == "CNN" else model.title()
        expected = (f"| `{key}.txt.gz` | {label} | {row['rows']:,} | "
                    f"{main['size_bytes']:,} | `{main['gzip_sha256'][:12]}` |")
        require(rows.count(expected) == 1, name + " " + key)
        if main != row["reserve"]:
            prefix = row["reserve"]["gzip_sha256"][:12]
            require(f"`{prefix}`" in text, name + " reserve " + key)
    loop = re.findall(r"^  for assembly in (.+)$", text, flags=re.M)
    require(len(loop) == 1 and sorted(loop[0].split()) == sorted(assemblies),
            name + " validator assembly list")


def check():
    for name in sorted(FILES):
        check_file(name)
    sources = json.loads((ROOT / "docs/sources.json").read_text(encoding="utf-8"))
    for ref, rec in sources["sources"].items():
        require(re.fullmatch(r"[a-f0-9]{64}", rec["sha256"]), ref)
        if "excerpt" in rec:
            require(rec["excerpt"] in FILES, ref)
            require(digest(ROOT / rec["excerpt"]) == rec["excerpt_sha256"], ref)
    record = ROOT / "epic_unified/release.json"
    require(digest(record) == sources["release_sha256"], "release digest")
    assemblies = json.loads(record.read_text(encoding="utf-8"))["assemblies"]
    check_submission(assemblies)
    ranks = render_ranks.read_ranks()
    for doc, lang in (("README.md", "en"), ("README.ru.md", "ru")):
        text = (ROOT / doc).read_text(encoding="utf-8")
        require(text.startswith("# ![Startline") and "](docs/banner.svg)" in text, doc)
        require("python -m startline demo" in text, doc)
        require("python -m startline replay examples/strands.json" in text, doc)
        chart = f"docs/ranks.{lang}.svg"
        require(f"]({chart})" in text and f"](docs/{render_ranks.SOURCE.name})" in text, doc)
        expected = render_ranks.render(ranks, russian=lang == "ru")
        require((ROOT / chart).read_text(encoding="utf-8") == expected,
                f"{chart} is stale. Run python tools/render_ranks.py")
        for key, row in assemblies.items():
            a = row["development"]["v21"]
            u = row["development"]["u0"]
            model = row["main"]["model"]
            label = "CNN" if model == "CNN" else model.title()
            cells = [f"`{key}`", label]
            for metric in ("ap", "q"):
                cells += [f"{a[metric]:.6f}", f"{a[metric] - u[metric]:+.6f}"]
            require(text.count("| " + " | ".join(cells) + " |") == 1, doc + " " + key)
    print(f"PASS: {len(FILES)} files, local links, source digests, release manifest, "
          "upload checklist, README charts and result tables")


if __name__ == "__main__":
    check()
