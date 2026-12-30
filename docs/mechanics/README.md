# ![DNA in motion · Startline](cover.svg)

<p align="center"><a href="../../README.md">Startline</a>　·　<a href="angles.html">Two angles · interactive</a>　·　<a href="README.ru.md">Русский</a></p>

**The winning row in our moth experiment was called `off`.** It was the only row where we had switched off the correction for DNA mechanics.

The story starts with three consecutive base pairs.

## Two turns

Picture three treads of a spiral staircase. Hold the middle one still. Now follow the turns from the first tread to the second, then from the second to the third. Call the small deviations from the usual turn at each step α and β.

<p align="center">
  <img src="same.svg" width="49%" alt="On the left, both angles increase and decrease together.">
  <img src="opposite.svg" width="49%" alt="On the right, one angle increases as the other decreases.">
</p>

*On the left the second turn reinforces the first. On the right it cancels it out. Both animations are schematic and show a single angular coordinate per step.*

Track α alone over a cycle and you get the same distribution in both panels. The same goes for β. Each angle has the same mean and the same spread in both panels. The difference only appears when you look at the angles **together**.

[Two angles · interactive](angles.html) · Choose **Download raw file** on GitHub and open the file in a browser. Move the slider to shift one wave relative to the other. At 90° the correlation over a full cycle is zero, even though the waves are still linked.

## From two angles to 90 numbers

Our task in EPIC was to locate the start of transcription. For the Indianmeal moth, *Plodia interpunctella*, we wondered whether a different description of the same letters could help. A mechanical model can estimate which shapes a stretch of DNA is likely to take at equilibrium, including how deviations at neighbouring steps vary together. Those patterns might make a start site easier to spot.

We took a fragment of 65 base pairs and focused on the two steps at its centre. **PS2**, a mechanical model in the [cgNA+](https://cgdnaweb.epfl.ch/) family, gave us equilibrium statistics. We had no time trajectories. The motion in the drawings is a way to visualise covariance.

<details>
<summary><strong>Inside the 90 features</strong>　12 + 42 + 36</summary>

Each step has three translations and three rotations. Across two steps that gives 12 means. Each step also has a symmetric 6 × 6 covariance matrix. Its upper triangle, including the diagonal, holds 21 numbers, or 42 across both steps.

That leaves 36 cross-step covariances. Each of the six coordinates of the first step can be paired with any of the six coordinates of the second. This is where the relationship between α and β belongs.

</details>

## The first experiment · A dot to the right of zero

We started with ridge regression. We fitted the models on 600,000 positions and compared them on a separate panel of 400,000 positions, considering both strands. After writing the predictions to disk and reading them back, average precision (AP) rose from **0.004434** for sequence alone to **0.005185** with all 90 features.

![The estimated gain in AP was 0.000750. The interval from −0.001821 to +0.003322 includes zero and the +0.001 threshold.](interval.svg)

*The dot marks the estimated gain in AP. The white line marks zero. The dashed line marks +0.001, the smallest gain we had decided in advance would matter.*

The interval spans both a small loss and a useful gain. We also isolated the relationship between steps. Adding the last 36 features to the first 54 gave an estimated gain of **+0.000303**. That interval crossed zero too.

<details>
<summary>Reading the intervals in experiment R02</summary>

S uses sequence alone. W adds the means and within-step covariances. J adds the cross-step terms to W. The simultaneous intervals were [−0.001821, +0.003322] for J − S and [−0.001377, +0.001983] for J − W. We computed the differences before rounding.

We used 1,999 paired resamples with fitted coefficients held fixed. The intervals reflect uncertainty on a reused evaluation panel and exclude variation from refitting.

</details>

## The second experiment · The row called off

This time we already had a neural network prediction. Across 512 tiles of 256 positions each, on both strands, we tried five ways to adjust it. A sixth option left the prediction untouched.

| Variant | AP | Q |
|:---|---:|---:|
| `off` | **0.10690998** | **0.36560993** |
| `marginal` | 0.10623167 | 0.36507125 |
| `fixed` | 0.10620010 | 0.36402437 |
| `scalar` | 0.10615686 | 0.36246502 |
| `bilinear` | 0.10617035 | 0.36247243 |
| `letters` | 0.10635904 | 0.36285210 |

*AP measures detection. Q measures agreement between the ranks of the predictions and the signal at positions with positive counts. The `letters` variant combines a fixed correction with a sequence interaction.*

The `off` row led on both measures. The numbers in this table belong to a different model and a different set of positions. Only comparisons within each experiment are meaningful.

**We left PS2 out of [Startline v2.1](../method.md).** For the moth we averaged the predictions of two multi-task models. We still want to know when coupled deviations help locate a transcription start. The evidence here was too weak to change our predictions.

---

[cgNA+ · J. Mol. Biol., 2023](https://doi.org/10.1016/j.jmb.2023.167978) · [EPIC metrics](https://epic.autosome.org/docs/performance-evaluation-metrics) · [Results for all five species](../../README.md)
