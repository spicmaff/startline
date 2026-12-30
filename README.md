![EPIC Unified v2.1 — transcription initiation across five assemblies](docs/banner.svg)

# EPIC Unified

[Русский](README.ru.md) · [Method](docs/method.md) · [Reproduction guide](docs/reproduce.md) · [Source map](docs/sources.json) · [Attribution](NOTICE.md)

**What changed in v2.1?** The shark assembly moved from Bag to Deep.
The other four output streams match v2 byte for byte. The primary set
covers **1,402,363,404 rows** across five assemblies.

This repository documents the selected method and provides a small,
offline implementation of component mixing, ranking, quantization,
metrics and release checks. The runnable examples use invented numbers.
The competition data, fitted models and prediction files stay outside Git.

## Try it in a minute

Run from the root with Python 3.10 or later. The reference commands use
only the standard library.

```sh
python -m epic_unified demo
python -m epic_unified.replay examples/strands.json
python -m epic_unified score examples/mini.json
python -m unittest discover -v
```

The six-row **score** example gives AP = 0.916667 and Q = 1.0.
These numbers check the arithmetic on a toy problem. The table below
uses the historical development results.

## What the public training holdouts show

| Assembly | v2.1 | AP | Δ AP vs U0 | Q | Δ Q vs U0 |
|:---|:---|---:|---:|---:|---:|
| `ilPloInte3.2` | Deep | 0.226610 | +0.026182 | 0.452094 | +0.016562 |
| `cgigas_uk_roslin_v1` | Bag | 0.036976 | +0.000110 | 0.327807 | +0.003470 |
| `ASM119413v2` | CNN | 0.066534 | +0.001072 | 0.379050 | +0.017337 |
| `Ofas_2.0` | Bag | 0.176219 | +0.000772 | 0.422099 | +0.004534 |
| `sSquSuc5.hap2` | Deep | 0.164259 | +0.056708 | 0.411638 | +0.045604 |

**Interpretation.** U0 is the internal depth readout. Both metrics rose
on all five reused holdouts. The smallest AP change was +0.000110 for
oyster. The records influenced model selection. An independent comparison
with the official EPIC baseline remains open.

AP measures detection across all evaluated rows. Q measures how well
the model orders positive counts. Higher is better for each metric.
Differences use unrounded numbers from the [release record](epic_unified/release.json).

## Follow one result

1. [Two synthetic strands](examples/strands.json) provide paired component scores.
2. [Replay](epic_unified/replay.py) selects the assembly recipe and combines the components.
3. [Ranking](epic_unified/ranking.py) breaks ties by source order, skips masked positions and produces five-decimal scores.
4. [Integrity checks](epic_unified/integrity.py) validate the stream, row count and optional digest.
5. [Evaluation](epic_unified/metrics.py) groups equal scores for AP and computes Q on positive rows.

## Release boundary

| Task | Available here |
|:---|:---|
| Run synthetic examples and tests | Yes, offline |
| Verify an authorized copy of a release | Yes, using the [manifest](epic_unified/release.json) |
| Inspect historical method code | [Selected, traceable excerpts](research/README.md) |
| Train and rebuild the full submission from this checkout | No. External inputs and the complete training environment are absent |
| Establish an official score | Requires evaluation by the organizers |

For the exact input contract, expected outputs and limitations, see
[Reproducing the checks](docs/reproduce.md). For external sources and
redistribution boundaries, read the [notice](NOTICE.md).
