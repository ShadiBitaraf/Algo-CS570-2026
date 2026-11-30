def generate_input_strings(file_path):
    """
    Read two base strings and expand each using its insertion indices.
    """

    with open(file_path, encoding="utf-8") as file:
        lines = [line.strip() for line in file]

    # get the line index of the second string t_0 in the file
    second_start = next(
        i for i in range(1, len(lines))
        if not lines[i].isdigit()
    )

    # apply insertion indices in order, doubling the string each time
    def expand(base, indices):
        for index in indices:
            split = int(index) + 1
            base = base[:split] + base + base[split:]
        return base

    # Each base string uses only the numeric lines that follow it.
    s_j = expand(lines[0], lines[1:second_start])
    t_k = expand(lines[second_start], lines[second_start + 1:])

    return s_j, t_k

gap_cost = 30
pair_cost = [
    (0, 110, 48, 94),
    (110, 0, 118, 48),
    (48, 118, 0, 110),
    (94, 48, 110, 0)
]

def nw_score(X, Y, gap_cost):
    """Last row of the DP table, using O(len(Y)) space."""
    prev = [j * gap_cost for j in range(len(Y) + 1)]
    for i in range(1, len(X) + 1):
        curr = [i * gap_cost] + [0] * len(Y)
        for j in range(1, len(Y) + 1):
            curr[j] = min(
                prev[j - 1] + gap_cost(X[i - 1], Y[j - 1]),  # match/mismatch
                prev[j] + gap_cost,                            # gap in Y
                curr[j - 1] + gap_cost,                        # gap in X
            )
        prev = curr
    return prev


def hberg(X, Y, gap_cost):
    if len(X) == 0:
        return "_" * len(Y), Y
    if len(Y) == 0:
        return X, "_" * len(X)
    if len(X) == 1 or len(Y) == 1:
        return basic(X, Y)   # basic full-table version

    mid = len(X) // 2
    left = nw_score(X[:mid], Y, gap_cost)
    right = nw_score(X[mid:][::-1], Y[::-1], gap_cost)

    n = len(Y)
    k = min(range(n + 1), key=lambda j: left[j] + right[n - j])

    a1, b1 = hberg(X[:mid], Y[:k], gap_cost)
    a2, b2 = hberg(X[mid:], Y[k:], gap_cost)
    return a1 + a2, b1 + b2