"""Проверка признаков циклическими сдвигами и интервалы по пространственным блокам."""

import numpy as np
from sklearn.metrics import roc_auc_score

from .grid import ranks, raster


def shift_distribution(image, measure, draws=300, min_cells=20):
    rng = np.random.default_rng(0)
    nr, nc = image.shape
    if nr // 2 < min_cells and nc // 2 < min_cells:
        raise ValueError("Сетка слишком мала для сдвигов заданной величины")
    collected = []
    for _ in range(200000):
        dr, dc = rng.integers(nr), rng.integers(nc)
        if min(dr, nr - dr) < min_cells and min(dc, nc - dc) < min_cells:
            continue
        metric = measure(np.roll(image, (dr, dc), (0, 1)))
        if metric is not None:
            collected.append(metric)
            if len(collected) == draws:
                return np.asarray(collected)
    raise ValueError(f"Допустимых сдвигов {len(collected)} из {draws}")


def zone_test(values, mask, row, col, shape, selection):
    y = mask[selection]
    r, c = row[selection], col[selection]
    original = roc_auc_score(y, values[selection])

    def measure(shifted):
        v = shifted[r, c]
        valid = np.isfinite(v)
        if valid.mean() < .5 or y[valid].all() or not y[valid].any():
            return None
        return roc_auc_score(y[valid], v[valid])

    distribution = shift_distribution(raster(ranks(values), row, col, shape), measure)
    return {"auc": float(original), "at_least_observed": int((distribution >= original).sum()),
            "draws": len(distribution), "median": float(np.median(distribution)),
            "fraction": float((distribution >= original).mean())}, distribution


def grouped_interval(delta, groups):
    _, index = np.unique(groups, return_inverse=True)
    total = np.bincount(index, weights=delta)
    size = np.bincount(index)
    sample = np.random.default_rng(0).integers(len(total), size=(10000, len(total)))
    rate = total[sample].sum(1) / size[sample].sum(1)
    return dict(groups=len(size), change=delta.sum(), low=np.quantile(rate, .025),
                high=np.quantile(rate, .975))
