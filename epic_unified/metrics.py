"""Reference evaluation of small, aligned vectors. No implicit subsampling."""

from collections import Counter
import math


def _dense(values):
    ranks = {value: rank for rank, value in enumerate(sorted(set(values)), 1)}
    return [ranks[value] for value in values]


def _correlation(x, y):
    if len(x) < 2:
        return None
    mx, my = sum(x) / len(x), sum(y) / len(y)
    xx = sum((v - mx) ** 2 for v in x)
    yy = sum((v - my) ** 2 for v in y)
    if not xx or not yy:
        return None
    xy = sum((a - mx) * (b - my) for a, b in zip(x, y, strict=True))
    return xy / math.sqrt(xx * yy)


def evaluate(counts, scores):
    """Average precision with ties and Pearson correlation of dense ranks.

    A count above zero is a detection. Only detections contribute to Q.
    Return None when the required observations or variance are absent.
    """
    if not len(counts) or len(counts) != len(scores):
        raise ValueError("two nonempty vectors of equal length required")
    if any(type(x) is not int or x < 0 for x in counts):
        raise ValueError("counts must be nonnegative integers")
    if any(type(x) not in (int, float) or not 0 <= x <= 1 for x in scores):
        raise ValueError("scores must be finite and in [0, 1]")
    all_counts = Counter(scores)
    positives = [(n, s) for n, s in zip(counts, scores, strict=True) if n > 0]
    hits = Counter(s for _, s in positives)
    true = seen = 0
    contributions = []
    for score in sorted(all_counts, reverse=True):
        true += hits[score]
        seen += all_counts[score]
        contributions.append(hits[score] * true / seen)
    ap = math.fsum(contributions) / len(positives) if positives else None
    q = _correlation(_dense([n for n, _ in positives]), _dense([s for _, s in positives]))
    return {"rows": seen, "positive": true, "ap": ap, "q": q}
