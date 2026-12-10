import csv
import sys
import subprocess
import random
import shutil
import statistics
from datetime import datetime
from pathlib import Path

import matplotlib.pyplot as plt

# Read two base strings and expand each using its insertion indices.
def generate_input_strings(file_path):
    with open(file_path, encoding="utf-8") as file:
        lines = [line.strip() for line in file]

    second_start = next(
        i for i in range(1, len(lines))
        if not lines[i].isdigit()
    )

    def expand(base, indices):
        for index in indices:
            split = int(index) + 1
            base = base[:split] + base + base[split:]
        return base

    s_j = expand(lines[0], lines[1:second_start])
    t_k = expand(lines[second_start], lines[second_start + 1:])

    return s_j, t_k

def main():
    root = Path(__file__).resolve().parent
    results = root / "results"
    results.mkdir(exist_ok=True)
    repeats = 7
    seed = 570

    # Preserve the previous graphs, CSVs, and alignment outputs before replacing them.
    previous = [path for path in results.iterdir() if path.is_file()]
    if previous:
        archive = results / "archive" / datetime.now().strftime("%Y%m%d-%H%M%S-%f")
        archive.mkdir(parents=True)
        for path in previous:
            shutil.copy2(path, archive / path.name)
        print(f"Previous results preserved in {archive}", flush=True)

    sources = sorted(
        (root / "Datapoints").glob("in*.txt"),
        key=lambda p: int(p.stem[2:]),
    )
    if not sources:
        raise ValueError("No benchmark inputs found")
    dimensions = {}
    for source in sources:
        s1, s2 = generate_input_strings(source)
        m, n = len(s1), len(s2)
        dimensions[source.name] = {"m": m, "n": n, "size": m + n, "cells": m * n}

    # Run sequentially to avoid benchmark processes competing with each other.
    jobs = [(source, algorithm, repeat)
            for source in sources
            for algorithm in ("basic", "efficient")
            for repeat in range(1, repeats + 1)]
    random.Random(seed).shuffle(jobs)
    measurements = {}
    expected_costs = {}
    fields = ["order", "input", "m", "n", "size", "cells", "algorithm",
              "repeat", "seed", "cost", "ms", "kb"]
    with (results / "raw_measurements.csv").open("w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        for order, (source, algorithm, repeat) in enumerate(jobs, 1):
            output = results / f"{algorithm}_{source.name}"
            # Each sample gets its own process and independent peak-memory measurement.
            subprocess.run(
                [sys.executable, str(root / f"{algorithm}.py"), str(source), str(output)],
                check=True,
            )
            lines = output.read_text().splitlines()
            cost = int(lines[0])
            expected = expected_costs.setdefault(source.name, cost)
            if cost != expected:
                raise ValueError(f"Cost mismatch: {source.name}, {algorithm}, run {repeat}: "
                                 f"{cost} != {expected}")
            sample = {"order": order, "input": source.name, **dimensions[source.name],
                      "algorithm": algorithm, "repeat": repeat, "seed": seed,
                      "cost": cost, "ms": float(lines[3]), "kb": float(lines[4])}
            writer.writerow(sample)
            file.flush()
            measurements.setdefault((source.name, algorithm), []).append(sample)
            if order % 15 == 0 or order == len(jobs):
                print(f"Completed {order}/{len(jobs)} measurements", flush=True)

    rows = []
    for source in sources:
        row = {"input": source.name, **dimensions[source.name], "runs": repeats}
        for algorithm in ("basic", "efficient"):
            for metric in ("ms", "kb"):
                values = [sample[metric] for sample in measurements[source.name, algorithm]]
                # Inclusive quartiles interpolate within the observed sample range.
                q1, _, q3 = statistics.quantiles(values, n=4, method="inclusive")
                key = f"{algorithm}_{metric}"
                row[key] = statistics.median(values)
                row[f"{key}_q1"] = q1
                row[f"{key}_q3"] = q3
        rows.append(row)
    rows.sort(key=lambda row: row["size"])

    # Existing metric column names now contain medians; raw samples are stored separately.
    with (results / "datapoints.csv").open("w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)

    for metric, ylabel, filename in (
        ("ms", "Alignment time (milliseconds)", "time.png"),
        ("kb", "Peak process memory (KiB)", "memory.png"),
    ):
        fig, ax = plt.subplots(figsize=(8, 5))
        for algorithm in ("basic", "efficient"):
            key = f"{algorithm}_{metric}"
            medians = [row[key] for row in rows]
            ax.errorbar(
                [row["size"] for row in rows], medians,
                yerr=[[row[key] - row[f"{key}_q1"] for row in rows],
                      [row[f"{key}_q3"] - row[key] for row in rows]],
                marker="o", capsize=4, label=algorithm.capitalize(),
            )
        ax.set_xlabel("Problem size (m + n)")
        ax.set_ylabel(ylabel)
        ax.set_title(f"{ylabel} vs. problem size\n"
                     f"Median of {repeats} runs; error bars show middle 50% (IQR)")
        ax.legend()
        ax.grid(True, alpha=0.3)
        fig.tight_layout()
        fig.savefig(results / filename, dpi=300)
        plt.close(fig)
    print("Saved raw measurements, median/quartile summary, and graphs.", flush=True)


if __name__ == "__main__":
    main()
