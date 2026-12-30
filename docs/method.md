# Startline | EPIC method

## Short description

We trained species-specific convolutional networks on EPIC DNA sequences and pooled csRNA-seq counts. Inputs encoded base identity, letter case and unknown bases. We adapted the multiscale CNN from the Claude Science Plodia example. We used the CNN score for octopus, a weighted combination of three readouts for oyster and milkweed bug, and an average of two multi-task models for moth and dogfish. We scored the forward sequence and its reverse complement, ranked both strands together within each assembly and converted rank r to r^(-0.6). We broke ties by template order, assigned zero to masked bases and rounded to five decimal places. We selected models using average precision and dense-rank correlation on held-out training records. Repeated use of these records for selection limits what the scores tell us about unseen data.

## Data and model choices

We used the [EPIC data release](https://doi.org/10.5281/zenodo.22285754) and its strand-specific templates. We split the provided training records into fitting and selection sets. We pooled counts across replicates at eligible positions. The v2.1 comparison reused fitted models and did not use leaderboard feedback.

The [Claude Science Plodia implementation](https://epic.autosome.org/news/claude-science-writeup) supplied the convolutional backbone and sequence encoding. The reference network takes 8,192 bases and scores the central 7,168. Both orientations share weights. For the reference CNN we reused the earlier Plodia fit and trained the other four species from scratch.

| Readout | Species in v2.1 | Score before ranking |
|:---|:---|:---|
| [CNN](../research/scores.py) | California two-spot octopus | Direct network output |
| [Bag](../research/scores.py) | Pacific oyster and large milkweed bug | 0.50 × depth (U0) + 0.25 × CNN + 0.25 × [wide readout](../research/oof.py) |
| [Deep](../research/deep.py) | Indianmeal moth and Pacific spiny dogfish | Mean of the `seed2` and `joint` predictions |

Deep combines detection, depth and count losses with count losses over windows of 32, 128, 512 and 1,024 bases. A low-rank interaction and a local spatial adjustment modify the score. For oyster we also tested the joint output alone.

## Why only dogfish changed

The [v2 selection](../research/decision.py) compared candidates with U0 in a fixed order. In v2.1 we reconsidered the two species that used Bag. We compared it with Deep and with two mixtures of Deep and Bag ranks. Each mixture sorted positions by `−w log(rDeep) − (1 − w) log(rBag)` in binary64, with `w` equal to 0.75 or 0.50. We then ranked the mixture again.

We evaluated the exported scores using the [EPIC metrics](https://epic.autosome.org/docs/performance-evaluation-metrics). AP is average precision for detecting nonzero counts, grouping tied scores. Q is the Pearson correlation of the dense ranks of observed counts and predictions at positions with nonzero counts.

A replacement had to improve **both** metrics over Bag at five decimal places and preserve both at four and six places. We also required no loss against Bag after omitting any one record or block, and no loss against U0 after omitting any one record. We fixed the scores before omissions. We used 20 equal-length blocks of the concatenated template, including masked positions, and removed the same block from both strands. A block could span records.

Among candidates on the Pareto frontier, we maximized the smaller relative gain over Bag. Ties favored Deep, then the 75% mixture, then the 50% mixture. No oyster candidate passed. All three dogfish candidates passed, but only Deep remained on the frontier. The [selection results](../README.md) describe sensitivity on reused records. The [official baseline](https://epic.autosome.org/docs/baseline-solutions) uses dinucleotides.

## From scores to rows

Within an assembly we sorted eligible positions by decreasing score, with rank 1 assigned to the highest score. Earlier rows won ties. Masked `N` positions consumed no rank. The inverse power transform preserves ordering up to ties introduced by rounding. Its values express relative rank rather than probability.

We wrote the entire plus strand before the minus strand in template order. Coordinates increase within each interval on both strands. The [worked example](reproduce.md) includes the exact rounding conventions. The [source map](sources.json) identifies the original files and the excerpts available here.

[Challenge paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC13621998/) · [Selection bias](https://www.jmlr.org/papers/v11/cawley10a.html) · [Data and code credits](../NOTICE.md)
