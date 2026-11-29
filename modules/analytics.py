"""Shared statistics: sums, means, variability, trends and dry spells."""

from __future__ import annotations

import math
from typing import Iterable, Sequence


def _clean(xs: Iterable[float | None]) -> list[float]:
    out = []
    for x in xs:
        if x is None:
            continue
        try:
            f = float(x)
        except (TypeError, ValueError):
            continue
        if not math.isnan(f):
            out.append(f)
    return out


def total(xs: Iterable[float | None]) -> float:
    return float(sum(_clean(xs)))


def mean(xs: Iterable[float | None]) -> float:
    v = _clean(xs)
    return sum(v) / len(v) if v else 0.0


def maximum(xs: Iterable[float | None]) -> float:
    v = _clean(xs)
    return max(v) if v else 0.0


def minimum(xs: Iterable[float | None]) -> float:
    v = _clean(xs)
    return min(v) if v else 0.0


def std(xs: Iterable[float | None]) -> float:
    """Sample standard deviation."""
    v = _clean(xs)
    if len(v) < 2:
        return 0.0
    m = sum(v) / len(v)
    return math.sqrt(sum((x - m) ** 2 for x in v) / (len(v) - 1))


def cv(xs: Iterable[float | None]) -> float:
    """Coefficient of variation in percent."""
    v = _clean(xs)
    m = mean(v)
    return 0.0 if m == 0 else std(v) / m * 100


def linear_trend(xs: Sequence[float], ys: Sequence[float]) -> tuple[float, float]:
    """Least-squares (slope, intercept) of y over x."""
    n = min(len(xs), len(ys))
    if n < 2:
        return 0.0, (float(ys[0]) if ys else 0.0)
    mx = sum(xs[:n]) / n
    my = sum(ys[:n]) / n
    num = sum((xs[i] - mx) * (ys[i] - my) for i in range(n))
    den = sum((xs[i] - mx) ** 2 for i in range(n))
    slope = 0.0 if den == 0 else num / den
    return slope, my - slope * mx


def longest_dry_spell(rain: Iterable[float | None], threshold: float = 1.0) -> int:
    """Longest run of consecutive days with rain below the threshold (missing values count as 0 mm)."""
    best = run = 0
    for r in rain:
        value = 0.0 if r is None or (isinstance(r, float) and math.isnan(r)) else float(r)
        run = run + 1 if value < threshold else 0
        best = max(best, run)
    return best
