"""Export the paper's 1,000 random-order outcomes per pool and cap."""
import argparse
import numpy as np
from reproduce import POOLS, CAPS, load, pack, count, save


def run(output):
    rows = []
    for pool in POOLS:
        data = load(pool)
        costs = data["costs"]
        for q in CAPS:
            cap = int(costs.sum()) * q // 100
            for seed in range(1000):
                chosen = pack(np.random.default_rng(seed).permutation(len(costs)), costs, cap)
                rows.append(dict(pool=pool, cap=q, seed=seed,
                                 species=count(chosen, data["truth"]),
                                 bytes=int(costs[chosen].sum())))
    save(output, rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True)
    from pathlib import Path
    run(Path(parser.parse_args().output))
