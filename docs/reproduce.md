# Reproduce the checks

Python 3.10+ and the standard library are sufficient. Run from the repository root. The tools report version 2.1.1. The prediction set is v2.1.

## Two strands, three positions

```sh
python -m startline replay examples/strands.json
```

The command returns `levels` in units of 0.00001. The first three entries belong to the plus strand and the last three to the minus strand.

The [example](../examples/strands.json) contains synthetic dogfish scores. Each position holds two Deep outputs or `null` at a masked base. Startline averages the two outputs and stores the result as binary32 before ranking. Both strands must have the same mask.

| Row | Strand | Mean | Rank | Export |
|---:|:---:|---:|---:|---:|
| 1 | + | 2 | 1 | 1.00000 |
| 2 | + | masked | — | 0.00000 |
| 3 | + | 1 | 3 | 0.51728 |
| 4 | − | 2 | 2 | 0.65975 |
| 5 | − | masked | — | 0.00000 |
| 6 | − | −0.5 | 4 | 0.43528 |

Row 1 wins the tie with row 4 because it comes first. The [ranking code](../epic_unified/ranking.py) maps rank `r` to `r ** (-3/5)`. It compares integers at rounding boundaries. Two exact halfway cases follow the original export convention. Rank 1,024 maps to 0.01563 and rank 3,200,000 maps to 0.00012.

To inspect the encoded output, use a fresh filename. The exporter refuses to overwrite an existing file.

```sh
python -m startline replay examples/strands.json --output sample.txt.gz
python -m startline check sample.txt.gz --rows 6
```

The six lines occupy 48 bytes before compression. Each contains seven ASCII characters and a line feed. Without an expected digest, the checker returns `release_match: false` even when formatting passes. The gzip digest can vary across compression libraries.

## Average precision and rank correlation

```sh
python -m startline score examples/mini.json
```

In this [separate example](../examples/mini.json), the scores 0.9 and 0.7 each add a positive. The next score, 0.5, adds a positive and a negative together. Precision at the three thresholds is 1, 1 and 3/4. The mean is **11/12**. The positive counts and predictions have the same ordering, so **Q = 1**. The [metric code](../epic_unified/metrics.py) returns JSON `null` when a metric is undefined.

## Public leaderboard snapshot

The [CSV](leaderboard-2027-01-01.csv) records the Startline, Baseline (CNN) and Baseline (Dinuc) rows from [EPIC Overview](https://epic.autosome.org/leaderboard) on 1 January 2027. The overall table had 119 entries, including baselines. Each species has its own ranking.

The figure uses the reported overall rank directly. The signed difference is CNN rank minus Startline rank, so 54 − 42 gives a 12-place lead on dogfish. This comparison uses the [public half of the test set](https://epic.autosome.org/docs/epic-scoring). The development metrics in [release.json](../epic_unified/release.json) come from training holdouts.

To redraw both figures locally from the CSV, run the following command. It overwrites only [the English SVG](ranks.en.svg) and [the Russian SVG](ranks.ru.svg).

```sh
python tools/render_ranks.py
```

## Check the checkout

```sh
python -m startline --version
python -m startline demo
python -m startline manifest
python -m unittest discover
python tools/check_repo.py
```

The demo uses a temporary gzip file and deletes it on exit. The tests use artificial inputs. The repository check compares the documentation with [release.json](../epic_unified/release.json) and checks the fingerprints of the [research excerpts](../research/README.md).

Only the [gzip verifier](../epic_unified/integrity.py) streams full files. See the [submission checklist](submission.md) for whole-set validation. Ranking and scoring examples hold small arrays in memory.

The installed `startline` command and `python -m startline` share an interface. Existing scripts can still use `epic-unified` or `python -m epic_unified`. The standalone `python -m epic_unified.replay` entry point accepts the same arguments as `python -m startline replay`.
