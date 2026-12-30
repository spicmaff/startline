# Reproducing the Startline checks

[Project home](../README.md) · [Method](method.md) · [Sources](sources.json)

## 1. Run from a fresh checkout

Python 3.10+ and the standard library are enough for every command in
this guide. No installation, account, network access or accelerator is
required. Start in the repository root.

```sh
python -m unittest discover -v
python -m startline --version
python -m startline demo
python -m startline manifest
python tools/check_repo.py
```

The tools report `2.1.1`. The model selection remains v2.1. The demo
writes a temporary gzip, reads it back
and removes it on exit. Its data is synthetic. A successful format check
without an expected digest reports `release_match: false`.

### Command names

From a checkout, use `python -m startline`. After installation, the
`startline` command provides the same interface. The package keeps its
original distribution name `epic-unified`, and the `epic_unified` module
continues to support existing scripts and the separate replay command.

## 2. Trace the six-row fixture

```sh
python -m epic_unified.replay examples/strands.json
```

The [fixture](../examples/strands.json) contains three positions on each
strand. Both strands follow ascending coordinate order. Each position
is a dictionary of finite component values, or `null` at a masked base.
Both masks must match. Scores need no coordinates or sequence inputs.

| Model | Input keys | Combined score |
|:---|:---|:---|
| CNN | `cnn` | CNN |
| Bag | `depth`, `cnn`, `wide` | 0.50 depth + 0.25 CNN + 0.25 wide |
| Deep | `seed2`, `joint` | (seed2 + joint) / 2 |

The selected Deep models both use the two-output average. The oyster
experiment using a single joint readout was excluded from the release.
The replay uses Python arithmetic and casts the combined value to
binary32 before ranking. It cannot reconstruct upstream rounding in a
neural network or a matrix product.

| Row | Strand | Combined | Rank | Output |
|---:|:---:|---:|---:|---:|
| 1 | + | 2 | 1 | 1.00000 |
| 2 | + | masked | — | 0.00000 |
| 3 | + | 1 | 3 | 0.51728 |
| 4 | − | 2 | 2 | 0.65975 |
| 5 | − | masked | — | 0.00000 |
| 6 | − | −0.5 | 4 | 0.43528 |

Rank globally across the two strands. Row 1 wins the tie with row 4.
The transform is `rank ** (-3/5)`. The reference compares integers
at rounding boundaries. Historical rank 1,024 maps to 0.01563 and
rank 3,200,000 maps to 0.00012. A masked row never consumes a rank.

To test serialization, choose a **new** output filename. Existing files
are preserved and cause an error.

```sh
python -m epic_unified.replay examples/strands.json --output sample.txt.gz
python -m startline check sample.txt.gz --rows 6
```

Each line contains seven ASCII characters and one LF. The uncompressed
example is exactly 48 bytes. The local convention uses one gzip member,
no stored filename and a zero modification time. Compression library
versions can affect the gzip digest even if plaintext matches.

## 3. Evaluate a separate fixture

```sh
python -m startline score examples/mini.json
```

The [score fixture](../examples/mini.json) pairs nonnegative integer
counts with finite scores between zero and one. For detection, all
rows at the same score enter together. The three positive observations
contribute precision values 1, 1 and 3/4. The resulting AP is 11/12.
For Q the positive counts and predictions have the same ordering, so
their dense ranks correlate perfectly. The reference returns JSON
`null` for undefined metrics. Use the organizer's implementation for
official decisions.

## 4. Verify an existing release locally

Only for an authorized holder of the original files. The directory
must contain exactly five regular files named `<assembly>.txt.gz`.
The assembly keys, role-specific hashes, sizes and row counts are in
[release.json](../epic_unified/release.json).

```sh
python -m startline verify --role main /path/to/main
python -m startline verify --role reserve /path/to/reserve
```

The verifier reads bounded chunks and checks gzip integrity, the
canonical decimal layout, byte and row counts, and both SHA-256 digests. It
rejects concatenated members, symlinks, extra files and altered bytes.
The manifest identifies a specific release. Matching its bytes cannot
validate model quality, correct template interpretation or challenge
acceptance. This strict format is a project convention.

## 5. Scope of reproduction

The ranking, component and metric examples hold vectors in memory.
They are designed for small fixtures. Only the gzip checker streams
full files. The [research notes](../research/README.md) connect the
historical implementation to the [method](method.md). Rebuilding the
competition outputs requires separate access to the authorized inputs,
the original backbone, fitted parameters and the training pipeline.
No such files are fetched by the tools.
