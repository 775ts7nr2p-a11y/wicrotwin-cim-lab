"""Small, reproducible behavioral model of a differential analog CIM array."""
import argparse
import csv
from pathlib import Path

import numpy as np

HEIGHTS = (64, 128, 256)
BITS = (4, 6, 8)
SIGMAS = (0.0, 0.02, 0.05)
SEEDS = (11, 22, 33, 44, 55)
POLICIES = ("reuse64", "retune")
OUT = Path(__file__).resolve().parent / "results"


def workload(seed, sigma):
    """Return weights, two input sets, and one static realization per device."""
    if not np.isfinite(sigma) or sigma < 0:
        raise ValueError("sigma must be finite and nonnegative")
    rng = np.random.default_rng(seed)
    w = rng.integers(-7, 8, size=(256, 64)) / 7.0
    cal = rng.integers(-127, 128, size=(128, 256)) / 127.0
    test = rng.integers(-127, 128, size=(256, 256)) / 127.0
    swing = 0.8
    gp = 0.1 + swing * np.maximum(w, 0)
    gn = 0.1 + swing * np.maximum(-w, 0)
    gp = np.clip(gp + sigma * swing * rng.standard_normal(w.shape), 0, 1)
    gn = np.clip(gn + sigma * swing * rng.standard_normal(w.shape), 0, 1)
    return dict(w=w, cal=cal, test=test, gp=gp, gn=gn, written=(gp-gn)/swing)


def partials(x, w, rows):
    """One partial sum per row tile, input vector and output column."""
    if x.ndim != 2 or w.ndim != 2 or x.shape[1] != w.shape[0]:
        raise ValueError("incompatible matrix shapes")
    if not isinstance(rows, int) or rows <= 0:
        raise ValueError("rows must be a positive integer")
    return np.stack([x[:, i:i+rows] @ w[i:i+rows]
                     for i in range(0, w.shape[0], rows)])


def adc(z, bits, bound):
    """Symmetric signed uniform rounding with an exact zero and one spare code."""
    if not isinstance(bits, int) or not 2 <= bits <= 24:
        raise ValueError("bits must be an integer in [2,24]")
    if not np.isfinite(bound) or bound <= 0:
        raise ValueError("bound must be positive and finite")
    k = 2 ** (bits-1) - 1
    return (np.rint(np.clip(z/bound, -1, 1) * k) / k) * bound


def calibrate(x_cal, written, rows, percentile=99.9):
    """One magnitude bound shared across all tiles and columns for this height."""
    if not 0 < percentile <= 100:
        raise ValueError("percentile must lie in (0,100]")
    samples = partials(x_cal, written, rows)
    return float(np.percentile(np.abs(samples), percentile))


def relative_error(y, ref):
    denom = np.linalg.norm(ref)
    if denom == 0:
        raise ValueError("relative error requires a nonzero reference")
    return float(100 * np.linalg.norm(y - ref) / denom)


def sweep(seed, sigma):
    data = workload(seed, sigma)
    x, w, written = data["test"], data["w"], data["written"]
    ref = x @ w
    write_err = relative_error(x @ written, ref)
    bounds = {n: calibrate(data["cal"], written, n) for n in HEIGHTS}
    for rows in HEIGHTS:
        z = partials(x, written, rows)
        for policy in POLICIES:
            bound = bounds[64 if policy == "reuse64" else rows]
            clipped = float(100 * np.mean(np.abs(z) > bound))
            for bits in BITS:
                pred = adc(z, bits, bound).sum(axis=0)
                yield dict(seed=seed, sigma_pct=100*sigma, rows=rows, bits=bits,
                           policy=policy, bound=bound, reads_per_output=len(z),
                           clipped_pct=clipped, write_only_error_pct=write_err,
                           error_pct=relative_error(pred, ref))


def aggregate(runs):
    keys = ("sigma_pct", "rows", "bits", "policy", "reads_per_output")
    groups = {}
    for row in runs:
        groups.setdefault(tuple(row[k] for k in keys), []).append(row)
    for key, items in groups.items():
        result = dict(zip(keys, key))
        result["n_seeds"] = len(items)
        for metric in ("error_pct", "clipped_pct", "write_only_error_pct", "bound"):
            values = [r[metric] for r in items]
            result[metric] = float(np.mean(values))
            result[metric + "_sd"] = float(np.std(values, ddof=1)) if len(values)>1 else None
        yield result


def write_csv(path, records):
    with path.open("w", encoding="utf8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(records[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(records)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=OUT)
    parser.add_argument("--export-fixture", action="store_true",
                        help="Save one synthetic realization for an independent implementation")
    args = parser.parse_args()
    args.out.mkdir(exist_ok=True, parents=True)
    runs = [row for seed in SEEDS for sigma in SIGMAS for row in sweep(seed, sigma)]
    stats = list(aggregate(runs))
    write_csv(args.out / "runs.csv", runs)
    write_csv(args.out / "summary.csv", stats)
    if args.export_fixture:
        data = workload(SEEDS[0], 0.02)
        np.savez_compressed(args.out / "fixture.npz", **data,
                            reference=data["test"] @ data["w"], seed=SEEDS[0], sigma=0.02)
    print(f"{len(runs)} trials | {len(stats)} settings | {len(SEEDS)} paired seeds")
    print("256 rows | 2% programming sigma | mean of per-seed metrics")
    for row in stats:
        if row["rows"] == 256 and row["sigma_pct"] == 2:
            print(f"{row['bits']}b  {row['policy']:8}  error {row['error_pct']:6.2f}%"
                  f"   clipped {row['clipped_pct']:6.2f}%")


if __name__ == "__main__":
    main()
