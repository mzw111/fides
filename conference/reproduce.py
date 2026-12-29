"""Reproduce the paper's selection experiments from frozen derived inputs."""
import argparse
import csv
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
POOLS = ("high_sierras", "ceb", "wabad_2024", "wabad_new_sites", "a2o")
CAPS = (0, 1, 2, 5, 10, 25, 50, 75, 100)
WEIGHTS = (.10, .25, .30, .40, .50, .60, .70, .75, .90)


def similarity(features):
    scale = features.std(axis=0)
    scale[scale == 0] = 1
    z = (features - features.mean(axis=0)) / scale
    d = ((z[:, None, :] - z[None, :, :]) ** 2).sum(axis=2)
    positive = d[np.triu_indices(len(z), 1)]
    positive = positive[positive > 0]
    bandwidth = float(np.median(positive)) if len(positive) else 1.0
    return np.exp(-d / (2 * bandwidth))


def greedy(names, costs, cap, profiles, sim, weight):
    n = len(names)
    denominator = np.max(profiles, axis=0).sum()
    if denominator <= 0:
        raise ValueError("Empty predicted coverage")
    covered = np.zeros(profiles.shape[1])
    acoustic = np.zeros(n)
    remaining = set(range(n))
    chosen = []
    while remaining:
        feasible = sorted((i for i in remaining if costs[i] <= cap), key=lambda i: names[i])
        if not feasible:
            break
        c = np.maximum(profiles[feasible] - covered, 0).sum(axis=1) / denominator
        a = np.maximum(sim[:, feasible] - acoustic[:, None], 0).sum(axis=0) / n
        i = feasible[int(np.argmax(((1-weight)*c + weight*a) / costs[feasible]))]
        chosen.append(i)
        remaining.remove(i)
        cap -= int(costs[i])
        covered = np.maximum(covered, profiles[i])
        acoustic = np.maximum(acoustic, sim[:, i])
    return chosen


def pack(order, costs, cap):
    result = []
    for i in order:
        if costs[i] <= cap:
            result.append(int(i))
            cap -= int(costs[i])
    return result


def load(pool):
    with np.load(ROOT / "inputs" / f"{pool}.npz", allow_pickle=False) as z:
        data = {k: z[k] for k in z.files}
    labels = json.loads((ROOT / "inputs" / f"{pool}_labels.json").read_text(encoding="utf-8"))
    vocabulary = sorted(set().union(*(set(v) for v in labels.values())))
    lookup = {s: i for i, s in enumerate(vocabulary)}
    # Expert labels are used only for scoring selections.
    data["truth"] = [sum(1 << lookup[s] for s in labels[str(n)]) for n in data["names"]]
    data["denominator"] = len(vocabulary)
    return data


def count(indices, truth):
    mask = 0
    for i in indices:
        mask |= truth[i]
    return mask.bit_count()


def run(out):
    out.mkdir(parents=True, exist_ok=False)
    metrics = []
    weights = []
    for pool in POOLS:
        d = load(pool)
        names, costs, p, sim = (d[k] for k in ("names", "costs", "profiles", "similarity"))
        n = len(names)
        for q in CAPS:
            cap = int(costs.sum()) * q // 100
            selections = {
                "hybrid": greedy(names, costs, cap, p, sim, .5),
                "predicted": greedy(names, costs, cap, p, sim, 0),
                "acoustic": greedy(names, costs, cap, p, sim, 1),
                "confidence": pack(sorted(range(n), key=lambda i: (-d["confidence"][i], names[i])), costs, cap),
                "smallest": pack(sorted(range(n), key=lambda i: (costs[i], names[i])), costs, cap),
            }
            if pool in ("wabad_new_sites", "a2o"):
                picks = []
                for site in sorted(set(d["sites"])):
                    ix = np.flatnonzero(d["sites"] == site)
                    b = int(costs[ix].sum()) * q // 100
                    local = greedy(names[ix], costs[ix], b, p[ix], sim[np.ix_(ix, ix)], .5)
                    picks.extend(int(ix[i]) for i in local)
                selections["site_hybrid"] = picks
            for policy, chosen in selections.items():
                metrics.append(dict(pool=pool, cap=q, policy=policy, species=count(chosen, d["truth"]),
                                    denominator=d["denominator"], bytes=int(costs[chosen].sum())))
            random_counts = []
            for seed in range(1000):
                chosen = pack(np.random.default_rng(seed).permutation(n), costs, cap)
                random_counts.append(count(chosen, d["truth"]))
            lo, hi = np.percentile(random_counts, [2.5, 97.5])
            metrics.append(dict(pool=pool, cap=q, policy="random_mean", species=float(np.mean(random_counts)),
                                denominator=d["denominator"], bytes="", p2_5=float(lo), p97_5=float(hi)))
            if pool in POOLS[:3]:
                for w in WEIGHTS:
                    chosen = greedy(names, costs, cap, p, sim, w)
                    weights.append(dict(pool=pool, cap=q, acoustic_weight=w,
                                        species=count(chosen, d["truth"]), bytes=int(costs[chosen].sum())))
    save(out / "metrics.csv", metrics)
    save(out / "weights.csv", weights)
    d = load("a2o")
    subs = []
    for seed in range(500):
        ix = np.sort(np.random.default_rng(seed).choice(len(d["names"]), size=124, replace=False))
        names, costs, p = (d[k][ix] for k in ("names", "costs", "profiles"))
        sim = similarity(d["features"][ix])
        cap = int(costs.sum()) // 10
        h = greedy(names, costs, cap, p, sim, .5)
        c = greedy(names, costs, cap, p, sim, 0)
        truth = [d["truth"][i] for i in ix]
        hc, cc = count(h, truth), count(c, truth)
        subs.append(dict(seed=seed, hybrid=hc, predicted=cc, gap=hc-cc))
    save(out / "a2o_subsamples.csv", subs)


def save(path, rows):
    fields = list(dict.fromkeys(k for r in rows for k in r))
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("reproduced_results"))
    run(parser.parse_args().output)
