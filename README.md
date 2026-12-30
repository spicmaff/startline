# ![Startline · EPIC 2.1](docs/banner.svg)

[Русский](README.ru.md)  ·  [Method](docs/method.md)  ·  [Reproduce the checks](docs/reproduce.md)  ·  [Source files](research/README.md)

**Where does transcription begin?** For the EPIC challenge, we ranked potential start sites on both DNA strands across five genomes. Startline shows how we combined model scores, handled ties and checked the final files.

## Try six positions

Run from the repository root with **Python 3.10+**. The examples work offline with the standard library.

```sh
python -m startline demo
python -m startline score examples/mini.json
```

The [score example](examples/mini.json) has three positive observations. Two scores tie, so they enter the precision calculation together. The expected results are **AP = 0.916667** and **Q = 1.0**. These six synthetic rows let you check the arithmetic by hand.

[Walk through the two strands](docs/reproduce.md) · [See the ranking code](epic_unified/ranking.py) · [Check a gzip file](epic_unified/integrity.py)

## What changed in v2.1

For the shark genome, we switched from Bag to Deep. The four other prediction files are byte-for-byte identical to v2. Together the five files contain **1,402,363,404 rows**.

### Results on public training holdouts

The table compares the selected models with **U0**, our internal depth readout. AP measures detection. Q measures how well predictions rank positive counts. Higher is better for both.

| Assembly | v2.1 | AP | Δ AP vs U0 | Q | Δ Q vs U0 |
|:---|:---|---:|---:|---:|---:|
| `ilPloInte3.2` | Deep | 0.226610 | +0.026182 | 0.452094 | +0.016562 |
| `cgigas_uk_roslin_v1` | Bag | 0.036976 | +0.000110 | 0.327807 | +0.003470 |
| `ASM119413v2` | CNN | 0.066534 | +0.001072 | 0.379050 | +0.017337 |
| `Ofas_2.0` | Bag | 0.176219 | +0.000772 | 0.422099 | +0.004534 |
| `sSquSuc5.hap2` | Deep | 0.164259 | +0.056708 | 0.411638 | +0.045604 |

The largest AP gain was on shark (**+0.056708**), the smallest on oyster (**+0.000110**). We calculated the differences before rounding. The [release record](epic_unified/release.json) includes the underlying values.

> We used these same records to select the models. Performance against the official EPIC baseline on hidden data remains unknown.

## What you can reproduce

- **Combine and rank scores** with the [synthetic strand example](examples/strands.json).
- **Check a release** against the recorded file names, row counts and SHA-256 digests using the [verification guide](docs/reproduce.md).
- **Trace the method** through [selected historical definitions](research/README.md) and their [source hashes](docs/sources.json).

The competition data, fitted weights and full training pipeline are outside this repository. A complete rebuild of the competition submission requires those materials. See [sources and permissions](NOTICE.md).

## Run the checks

```sh
python -m unittest discover -v
python tools/check_repo.py
```

The Python module `epic_unified` and the installed command `epic-unified` remain available for existing scripts.
