# ![Startline · EPIC 2026](docs/banner.svg)

[Method](docs/method.md) · [Submission checklist](docs/submission.md) · [Run the examples](docs/reproduce.md) · [Русский](README.ru.md)

We predicted where transcription starts and how strong the signal is on each DNA strand for five species in [EPIC](https://epic.autosome.org/). Startline contains the **v2.1 model choices**, the code that turns component scores into ranked predictions, and checks for the five output files.

## Model selection

Only the Pacific spiny dogfish changed from v2 to v2.1. Switching from Bag to Deep raised average precision from **0.109602 to 0.164259** and rank correlation from **0.375358 to 0.411638** on the records used for selection. The other four files are byte-identical across versions.

| Species | Assembly | Model | AP | Δ AP vs U0 | Q | Δ Q vs U0 |
|:---|:---|:---|---:|---:|---:|---:|
| Moth | `ilPloInte3.2` | Deep | 0.226610 | +0.026182 | 0.452094 | +0.016562 |
| Oyster | `cgigas_uk_roslin_v1` | Bag | 0.036976 | +0.000110 | 0.327807 | +0.003470 |
| Octopus | `ASM119413v2` | CNN | 0.066534 | +0.001072 | 0.379050 | +0.017337 |
| Milkweed bug | `Ofas_2.0` | Bag | 0.176219 | +0.000772 | 0.422099 | +0.004534 |
| Dogfish | `sSquSuc5.hap2` | Deep | 0.164259 | +0.056708 | 0.411638 | +0.045604 |

**AP** measures detection. **Q** measures agreement between dense ranks at positions with positive counts. We computed both deltas against **U0**, our internal depth model, using [unrounded values](epic_unified/release.json). We reused training holdouts to select models. Performance against the [official dinucleotide baseline](https://epic.autosome.org/docs/baseline-solutions) on hidden data remains unknown.

## From the lab

[![DNA in motion · An illustrated research note](docs/mechanics/cover.svg)](docs/mechanics/README.md)

[**DNA in motion**](docs/mechanics/README.md) · In one experiment with the Indianmeal moth, our best result came from a row called `off`. Two moving angles explain what we switched off and why PS2 stayed out of v2.1.

## Run locally

From the repository root, use Python 3.10+ with the standard library.

```sh
python -m startline demo
python -m startline score examples/mini.json
python -m unittest discover
python tools/check_repo.py
```

The banner shows the [synthetic strand example](examples/strands.json). The middle position is masked on both strands. A separate [scoring example](examples/mini.json) gives AP = 11/12 and Q = 1.

The [reference tools](docs/reproduce.md) start from component scores. The [research excerpts](research/README.md) document model internals. Training data, fitted weights, prediction files and the full training pipeline stay outside this repository. See [sources and permissions](NOTICE.md).
