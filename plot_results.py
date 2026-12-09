import csv
import sys
import subprocess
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

root = Path(__file__).resolve().parent
results = root / "results"
results.mkdir(exist_ok=True)
rows = []

# run both basic and efficient.py on each input file and collect the results
for source in sorted(
    (root / "Datapoints").glob("in*.txt"),
    key=lambda p: int(p.stem[2:]),
):
    s1, s2 = generate_input_strings(source)
    row = {"input": source.name, "size": len(s1) + len(s2)}
    costs = []

    for algorithm in ("basic", "efficient"):
        output = results / f"{algorithm}_{source.name}"

        # A fresh process gives each run its own peak-memory measurement.
        subprocess.run(
            [sys.executable, str(root / f"{algorithm}.py"),
             str(source), str(output)],
            check=True,
        )

        lines = output.read_text().splitlines()
        costs.append(int(lines[0]))
        row[f"{algorithm}_ms"] = float(lines[3])
        row[f"{algorithm}_kb"] = float(lines[4])

    assert costs[0] == costs[1], f"Cost mismatch: {source.name}"
    rows.append(row)
    print(f"Completed {source.name}: m + n = {row['size']}")

rows.sort(key=lambda row: row["size"])

# Keep the measurements for the Summary's datapoints table in "datapoints.csv"
with (results / "datapoints.csv").open("w", newline="") as file:
    writer = csv.DictWriter(file, fieldnames=list(rows[0]))
    writer.writeheader()
    writer.writerows(rows)

# create the 2 graphs time and memory
for metric, ylabel, filename in (
    ("ms", "Time (milliseconds)", "time.png"),
    ("kb", "Memory (KB)", "memory.png"),
):
    fig, ax = plt.subplots(figsize=(8, 5))

    for algorithm in ("basic", "efficient"):
        ax.plot(
            [row["size"] for row in rows],
            [row[f"{algorithm}_{metric}"] for row in rows],
            marker="o",
            label=algorithm.capitalize(),
        )

    ax.set_xlabel("Problem size (m + n)")
    ax.set_ylabel(ylabel)
    ax.set_title(f"{ylabel} vs. problem size")
    ax.legend()
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(results / filename, dpi=300)
    plt.close(fig)