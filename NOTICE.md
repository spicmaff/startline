# Sources and permissions

Startline is an independent entry for the [EPIC challenge](https://epic.autosome.org/). Earlier releases used the name EPIC Unified.

- **Data.** [EPIC dataset](https://doi.org/10.5281/zenodo.22285753), [version used](https://doi.org/10.5281/zenodo.22285754). The [data agreement](https://epic.autosome.org/docs/data-usage-agreement) requires permission before distributing challenge data outside the team.
- **Model.** We adapted the convolutional backbone and sequence encoder from the Plodia example published by the [EPIC organizers on 14 September 2026](https://epic.autosome.org/news). The [source map](docs/sources.json) records the SHA-256 of the original `model.py`. The [method](docs/method.md) describes our readouts, selection and ranking.
- **Evaluation.** The organizers maintain [EPIC_scoring](https://github.com/autosome-ru/EPIC_scoring). The small-vector [metric implementation](epic_unified/metrics.py) here follows the [published definitions](https://epic.autosome.org/docs/performance-evaluation-metrics).
- **Provenance.** The [file hashes](docs/sources.json) identify the source versions. The upstream backbone, official scorer, competition data, weights, prediction streams and private logs are excluded.

This repository has no public license. Third-party code and data remain subject to their respective terms.
