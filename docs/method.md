# Startline · Predicting transcription initiation in EPIC

[Project home](../README.md) · [Reproduction guide](reproduce.md) · [Source hashes](sources.json)

## Overview

We used public EPIC genomic sequences, sequence case information and
public training annotations to predict strand-specific transcription
initiation. Species-specific multiscale convolutional models were
combined with alternative readouts and multi-task learning.

We acknowledge the public Claude Science EPIC recipe and its accompanying
Plodia example as a methodological source. Our project evaluated
additional readouts, weighted combinations, joint prediction objectives,
species-specific model selection and rank-based output transformations.

The selected configuration uses Deep for ilPloInte3.2 and sSquSuc5.hap2,
a weighted ensemble for cgigas_uk_roslin_v1 and Ofas_2.0, and a CNN
for ASM119413v2.

Scores are ranked jointly across strands within each assembly, converted
to inverse-power rank scores and rounded to five decimal places.
Model selection used public held records and both detection and
quantitative ranking metrics. These records were examined repeatedly, so
the results describe the selection data. Generalization remains unmeasured.

The archived Zenodo record identifies 10.5281/zenodo.22285753 as the
concept DOI and 10.5281/zenodo.22285754 as the specific version.
We checked the five test template lengths against its genome metrics.

## Technical appendix

### 1. Task and materials

The objective is to predict the observed strand-specific initiation
signal from genomic sequence in the five EPIC assemblies.

The documented inputs were public EPIC sequences, the corresponding
templates, sequence case information and public training annotations.
Training used eligible positions and pooled positive training counts.

The historical protocol separates records used for fitting (FIT)
from public records used for comparison and selection (DEV).

The documented competition models do not incorporate the separate
physical modelling experiments. The historical method reports no
external annotation features, private evaluation labels or leaderboard
feedback in this analysis.

The follow-up selection reused previously fitted models. It did not
require another training run.

### 2. Attribution and methodological development

We acknowledge the Claude Science EPIC method write-up and the public
Plodia recipe accompanying it:

https://epic.autosome.org/news/claude-science-writeup

The public recipe is a methodological antecedent, not evidence that
our complete pipeline reproduces its results.

The following developments are documented in our own model comparisons:

- species-specific comparisons of convolutional and depth-based scores;
- extensions of the depth readout through weighted regression and a
  conditional histogram fitted using FIT records;
- a weighted combination of depth, CNN and wide-readout scores;
- multi-task models using detection, depth, count and window objectives;
- comparisons of direct model scores and logarithmic rank mixtures;
- selection based on both detection and quantitative ranking, including
  checks under record omission and changes in output precision.

These statements describe the project-specific implementation and
selection history, not claims of priority for the underlying techniques.

### 3. Model families

The documented reference architecture uses an 8,192-base-pair
multiscale convolutional network and a depth readout. The models use
sequence and case information.

The alternative end-to-end family uses masked multi-task objectives
for detection, depth, count and window prediction, with paired low-rank
features in the documented development of this family.

The weighted ensemble, denoted Bag, combines component scores as

    Bag = 0.50 × Depth + 0.25 × CNN + 0.25 × Wide.

The Deep family uses a joint readout with detection, depth, count and
window losses.

For ilPloInte3.2 and sSquSuc5.hap2, the Deep score averages the outputs
identified in the historical protocol as seed2 and joint.

The Deep comparison for cgigas_uk_roslin_v1 used the joint output alone.
It was evaluated but was not selected.

### 4. Assembly-specific selection

| Assembly | Primary configuration | Earlier configuration |
|---|---|---|
| ilPloInte3.2 | Deep | Deep |
| cgigas_uk_roslin_v1 | Bag | Bag |
| ASM119413v2 | CNN | CNN |
| Ofas_2.0 | Bag | Bag |
| sSquSuc5.hap2 | Deep | Bag |

The earlier configuration is the complete v2 set. The primary
configuration is v2.1.

The follow-up reconsidered the oyster and shark assemblies.
The other three configurations were retained.

For the oyster, none of the proposed replacements satisfied all
selection conditions. For the shark, Deep and both rank mixtures
qualified, with Deep alone on the eligible Pareto frontier.

### 5. Strand handling and output scores

Forward and reverse-complement inputs provide predictions for the
two strands.

For each assembly, eligible scores from both strands are ranked
together in descending order. Rank 1 denotes the highest score.
Original row order resolves equal input scores.

Masked N positions are excluded from ranking and assigned zero.

For a final rank r, the output before decimal quantization is

    score(r) = r^(-0.6).

This is a ranking score, not a calibrated probability.

The follow-up also evaluated logarithmic rank mixtures:

    M(w) = -w log(rDeep) - (1-w) log(rBag),

with w equal to 0.75 or 0.50.

The mixtures were calculated in binary64, ranked again and transformed
using the same inverse-power rule. Neither mixture was selected for
the primary configuration.

The historical protocol specifies five-place decimal quantization
using the original v2 implementation. Its documented checks include
exact integer thresholds and the original halfway conventions for
ranks 1,024 and 3,200,000.

Each assembly uses one gzip-compressed text stream with one number
in [0,1] per line. All plus-strand positions precede all minus-strand
positions. Both strands follow the template, with ascending coordinates
inside each interval, including minus-strand intervals.

### 6. Evaluation and selection

Average precision (AP) evaluates detection over all evaluated positions,
with equal exported scores grouped.

The quantitative metric (Q) is the Pearson correlation between the
dense ranks of observed positive counts and the dense ranks of
corresponding predictions, restricted to positive positions.

The earlier comparison evaluated the exported five-place scores and
required non-negative changes under informative record exclusions.

The follow-up used Bag as the immediate comparison model for the two
assemblies reconsidered. A replacement had to:

1. Improve both five-place metrics over Bag.
2. Preserve both metrics relative to Bag at four and six decimal places.
3. Preserve both metrics relative to Bag under every specified block
   and record omission.
4. Preserve both metrics relative to the internal reference U0 under
   every record omission.

Scores were fixed before omission checks.

The block analysis removed each of 20 equal-length blocks of the
concatenated public comparison template, synchronously on both strands.
Block construction included masked positions and could cross record
boundaries.

Among qualifying candidates on the Pareto frontier, the selection
criterion maximized the smaller relative gain over Bag. The documented
tie order was Deep, then the 75% mixture, then the 50% mixture.
Bag was retained if no candidate qualified.

U0 is an internal project reference. The official EPIC baseline requires a
separate comparison.

### 7. Interpretation

Model selection, including the follow-up comparison, used public
records that had already informed earlier decisions.

The precision and omission analyses test sensitivity within those
records. They are not independent replications, confidence intervals
or evidence of performance on hidden records.

The documented local results do not establish an official baseline
comparison, competition rank or external evaluation outcome.

### 8. Public references

EPIC data:
https://epic.autosome.org/docs/epic-data

EPIC general rules:
https://epic.autosome.org/docs/general-rules

EPIC submission format:
https://epic.autosome.org/docs/epic-submission-format

EPIC performance evaluation:
https://epic.autosome.org/docs/performance-evaluation-metrics

EPIC baseline solutions:
https://epic.autosome.org/docs/baseline-solutions

Claude Science EPIC method:
https://epic.autosome.org/news/claude-science-writeup

Vorontsov et al. EPIC preprint.
DOI: 10.64898/2026.09.16.752171
https://pubmed.ncbi.nlm.nih.gov/42817935/

Cawley GC, Talbot NLC. On Over-fitting in Model Selection and
Subsequent Selection Bias in Performance Evaluation. JMLR, 2010.
https://www.jmlr.org/papers/v11/cawley10a.html
