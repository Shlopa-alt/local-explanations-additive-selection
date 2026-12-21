"""Запуск: py -m pine_creek [--data каталог] [--out каталог]

1. AUC составных показателей СЗ и СВ относительно полос вдоль разломов и 300 циклических сдвигов.
2. Попадания ячеек с уран-золотыми проявлениями в верхний дециль карты по геологическим слоям
   и той же карты с показателем СЗ.
3. Доля попаданий при 500 циклических сдвигах каждой карты и интервалы разности по блокам.
"""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score
from threadpoolctl import threadpool_limits

from pine_creek import INPUTS, RESULTS
from xai_selection import model as P, validation as V, zones
from xai_selection.grid import closeness, raster, top_decile


def load(directory, name):
    with np.load(directory / f"{name}.npz") as arrays:
        return dict(arrays)


def csv(path, data):
    pd.DataFrame(data).to_csv(path, index=False, encoding="utf-8-sig")


def zone_check(a, ref, out):
    row, col, shape = (a[k] for k in ("row", "col", "shape"))
    selected = np.ones(len(row), dtype=bool)
    r, c = a["field_row"], a["field_col"]
    scores, parts, lines = zones.calculate(a["magnetic"], a["gravity"], a["dykes"], r, c, row, col)
    results, shifts = [], []
    tests = {"nw": "nw", "ne": "ne", "ne_gravity": "ne",
             **dict.fromkeys(zones.NW, "nw"), **dict.fromkeys(zones.NE, "ne")}
    for name, direction in tests.items():
        values = scores[name] if name in scores else parts[name]
        mask = ref[f"zone_{direction}"]
        record = {"indicator": name, "zone": direction,
                  "auc": roc_auc_score(mask[selected], values[selected])}
        if name in ("nw", "ne"):
            result, null = V.zone_test(values, mask, row, col, shape, selected)
            record.update(result)
            shifts.extend({"indicator": name, "draw": i, "auc": x} for i, x in enumerate(null, 1))
        results.append(record)
    line_stats = []
    for direction, line in lines.items():
        hit = line[r, c]
        matching, overall = ref[f"zone_{direction}"], ref["zone_any"]
        line_stats.append({"direction": direction, "line_cells": int(hit.sum()),
                           "enrichment_matching_strike": float(matching[hit].mean() / matching.mean()),
                           "enrichment_any_fault": float(overall[hit].mean() / overall.mean())})
    csv(out / "zone_validation.csv", results)
    csv(out / "zone_shifts.csv", shifts)
    csv(out / "line_enrichment.csv", line_stats)
    return scores["nw"], {x["indicator"]: x["auc"] for x in results if x["indicator"] in ("nw", "ne")}


def hits(a, ref, nw, out):
    c = closeness(a["distances"])
    chosen = ref["uau"]
    row, col, shape = a["row"], a["col"], a["shape"]
    r, s = row[chosen], col[chosen]
    rows, per_cell, shift_rows = [], [], []
    for name, values in (("geology", c), ("geology_nw", np.column_stack((c, nw)))):
        score = values @ P.ensemble(P.estimate(values, row, col, shape)[0])
        score += np.random.default_rng(1).random(len(score)) * 1e-9
        hit = top_decile(score)[chosen]
        rows.append({"variant": name, "uau_cells": len(chosen), "top10": int(hit.sum()),
                     "fraction": hit.mean()})
        cutoff = np.quantile(score, .9)
        per_cell.append((score[chosen] >= cutoff).astype(int))
        image = raster(score, row, col, shape)

        def measure(moved):
            v = moved[r, s]
            ok = np.isfinite(v)
            return (v[ok] >= cutoff).mean() if ok.mean() >= .7 else None

        with threadpool_limits(limits=1):
            null = V.shift_distribution(image, measure, draws=500)
        shift_rows.append({"variant": name, "hits": int(per_cell[-1].sum()),
                           "shifts_at_least_observed": int((null >= per_cell[-1].mean()).sum())})
    intervals = []
    for width in (1, 20, 50, 100):  # отдельные ячейки и блоки 10, 25 и 50 км
        block = (r // width) * shape[1] + s // width
        intervals.append({"block_cells": width, "block_km": width * 0.5,
                          **V.grouped_interval(per_cell[1] - per_cell[0], block)})
    csv(out / "uau_hits.csv", rows)
    csv(out / "uau_shifts.csv", shift_rows)
    csv(out / "uau_intervals.csv", intervals)
    return rows, shift_rows, intervals


def main():
    parser = argparse.ArgumentParser(prog="py -m pine_creek")
    parser.add_argument("--data", type=Path, default=INPUTS)
    parser.add_argument("--out", type=Path, default=RESULTS)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    a, ref = load(args.data, "pine"), load(args.data, "pine_reference")
    nw, auc = zone_check(a, ref, args.out)
    rows, shift_rows, intervals = hits(a, ref, nw, args.out)
    summary = {"auc": auc, "uau": rows, "shifts": shift_rows, "intervals": intervals}
    (args.out / "summary.json").write_text(json.dumps(summary, indent=1, ensure_ascii=False, default=float),
                                           encoding="utf-8")
    print(f"AUC СЗ {auc['nw']:.3f}, СВ {auc['ne']:.3f}, попаданий " +
          " → ".join(f"{x['top10']}/{x['uau_cells']}" for x in rows))


if __name__ == "__main__":
    main()
