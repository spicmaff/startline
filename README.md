# ![Startline · EPIC 2026](docs/banner.svg)

[Русский](README.ru.md) · [Method](docs/method.md) · [Examples](docs/reproduce.md) · [DNA in motion](docs/mechanics/README.md) · [Submission](docs/submission.md)

**Where does transcription start on each strand of DNA, and how strong is the signal?** For [EPIC](https://epic.autosome.org/) we trained convolutional networks for five species, from the Indianmeal moth to the Pacific spiny dogfish.

This repository documents **Startline v2.1**. You can replay the steps from component scores to ranked predictions, compute both metrics and verify exported files. The [model excerpts](research/README.md) show the output heads and training objectives. The full training pipeline, fitted weights, challenge data and submitted files remain outside this repository. [Sources and permissions](NOTICE.md)

## Public leaderboard · 1 January 2027

**51st of 119 entries.** Startline placed one spot ahead of the CNN baseline and 34 ahead of the dinucleotide baseline. The largest gap in our favour was on dogfish. Startline ranked 42nd and the CNN ranked 54th.

[![Ranks for five species. Startline led CNN on milkweed bug, dogfish and octopus, and trailed on moth and oyster.](docs/ranks.en.svg)](docs/leaderboard-2027-01-01.csv)

A positive gap means Startline ranked ahead of the CNN. These ranks capture the public half of the test set. EPIC uses the other half for the final ranking.

[Snapshot (CSV)](docs/leaderboard-2027-01-01.csv) · [Live leaderboard](https://epic.autosome.org/leaderboard) · [EPIC scoring](https://epic.autosome.org/docs/epic-scoring)

## Try the example on the banner

Run these commands from the repository root with Python 3.10+ and the standard library. The examples work offline on a CPU.

```sh
python -m startline replay examples/strands.json
python -m startline demo
```

`replay` combines [two synthetic model outputs](examples/strands.json) at each position. The two strands tie at the first position, so template order breaks the tie. The middle position is masked on both strands.

The expected `levels` are `[100000, 0, 51728, 65975, 0, 43528]`. Divide by 100,000 to recover the six scores on the banner, plus strand first. The `demo` command also checks a temporary gzip file and computes AP and Q. Expect `release_match: false` for this synthetic file because the demo checks its format without comparing it to a submission hash.

[Walk through the six rows](docs/reproduce.md) · [Check a full export](docs/submission.md)

## How we chose the models

We used one CNN for octopus, combined three outputs for oyster and milkweed bug (Bag), and averaged two multi-task networks for moth and dogfish (Deep).

Only the dogfish file changed from v2 to v2.1. On the records used for selection, switching from Bag to Deep raised average precision from **0.109602 to 0.164259** and rank correlation from **0.375358 to 0.411638**.

<details>
<summary><strong>Internal validation scores for all five species</strong></summary>

We reused held-out training records to select the models, so these estimates may be optimistic. **AP** measures detection. **Q** measures correlation between dense ranks at positions with positive counts. Both differences use [unrounded scores](epic_unified/release.json) relative to **U0**, our internal depth model. The public leaderboard uses separate data and [different baselines](https://epic.autosome.org/docs/baseline-solutions).

| Species | Assembly | Model | AP | Δ AP vs U0 | Q | Δ Q vs U0 |
|:---|:---|:---|---:|---:|---:|---:|
| Moth | `ilPloInte3.2` | Deep | 0.226610 | +0.026182 | 0.452094 | +0.016562 |
| Oyster | `cgigas_uk_roslin_v1` | Bag | 0.036976 | +0.000110 | 0.327807 | +0.003470 |
| Octopus | `ASM119413v2` | CNN | 0.066534 | +0.001072 | 0.379050 | +0.017337 |
| Milkweed bug | `Ofas_2.0` | Bag | 0.176219 | +0.000772 | 0.422099 | +0.004534 |
| Dogfish | `sSquSuc5.hap2` | Deep | 0.164259 | +0.056708 | 0.411638 | +0.045604 |

</details>

## Can DNA mechanics help?

[![DNA in motion · An illustrated research note](docs/mechanics/cover.svg)](docs/mechanics/README.md)

In one moth experiment we tried five ways to adjust a network’s predictions using DNA mechanics. A sixth option, `off`, left them untouched and scored highest on both metrics. [DNA in motion](docs/mechanics/README.md) shows how two neighbouring turns of DNA led to 90 features and why we left them out of v2.1.

## Verify the checkout

```sh
python -m unittest discover
python tools/check_repo.py
```

The checks compare both README figures to the same snapshot and validate the model selection tables, file hashes and local links.
