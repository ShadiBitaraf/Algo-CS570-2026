import sys
import time

#Input String Generator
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

#Info need to determine alignment cost for efficient and basic algorithms
gap_cost = 30
pair_cost = [
    (0, 110, 48, 94),
    (110, 0, 118, 48),
    (48, 118, 0, 110),
    (94, 48, 110, 0)
]
idx = {'A': 0, 'C': 1, 'G': 2, 'T': 3}

#Basic Alignment Algorithm
def basic_algo(s1:str, s2:str):

    rows = len(s1) + 1
    cols = len(s2) + 1
    opt = [[0 for _ in range(cols)] for _ in range(rows)]

    for i in range(rows):
        opt[i][0] = i * gap_cost
    for j in range(cols):
        opt[0][j] = j * gap_cost

    s2_idx = [idx[c] for c in s2]           # look up s2's letters once
    for i in range(1, rows):
        costs = pair_cost[idx[s1[i - 1]]]   # costs for this letter of s1
        prev = opt[i - 1]
        curr = opt[i]
        diag = prev[0]
        left = curr[0]
        for j, y in enumerate(s2_idx, 1):
            up = prev[j]
            best = diag + costs[y]          # match/mismatch
            if up + gap_cost < best:        # gap in s2
                best = up + gap_cost
            if left + gap_cost < best:      # gap in s1
                best = left + gap_cost
            curr[j] = best
            # moving one cell right: up becomes diag, this cell becomes left
            diag = up
            left = best

    cost = opt[rows - 1][cols - 1]

    # walk back from the bottom-right corner, at each cell taking whichever
    # move produced its value; this builds both alignments in reverse
    align1 = []
    align2 = []
    i = rows - 1
    j = cols - 1

    while i > 0 and j > 0:
        if opt[i][j] == opt[i - 1][j - 1] + pair_cost[idx[s1[i - 1]]][idx[s2[j - 1]]]:
            # s1[i - 1] is matched with s2[j - 1]
            align1.append(s1[i - 1])
            align2.append(s2[j - 1])
            i -= 1
            j -= 1
        elif opt[i][j] == opt[i - 1][j] + gap_cost:
            # s1[i - 1] is matched with a gap
            align1.append(s1[i - 1])
            align2.append('_')
            i -= 1
        else:
            # s2[j - 1] is matched with a gap
            align1.append('_')
            align2.append(s2[j - 1])
            j -= 1

    # one string is used up, so whatever is left of the other is all gaps
    while i > 0:
        align1.append(s1[i - 1])
        align2.append('_')
        i -= 1
    while j > 0:
        align1.append('_')
        align2.append(s2[j - 1])
        j -= 1

    return cost, ''.join(reversed(align1)), ''.join(reversed(align2))


#*********************************************************************************************************

#Functions needed for the Efficient Version
def mismatch(p, q):
    return pair_cost[idx[p]][idx[q]]

def last_row(X, Y):
    y_idx = [idx[c] for c in Y]             # look up Y's letters once
    prev = [j * gap_cost for j in range(len(Y) + 1)]
    for i in range(1, len(X) + 1):
        costs = pair_cost[idx[X[i - 1]]]    # costs for this letter of X
        diag = prev[0]
        left = i * gap_cost
        curr = [left]
        for j, y in enumerate(y_idx, 1):
            up = prev[j]
            best = diag + costs[y]          # match/mismatch
            if up + gap_cost < best:        # gap in Y
                best = up + gap_cost
            if left + gap_cost < best:      # gap in X
                best = left + gap_cost
            curr.append(best)
            # moving one cell right: up becomes diag, this cell becomes left
            diag = up
            left = best
        prev = curr
    return prev

#Efficient Algorithm

# Stop splitting and use basic_algo once either string is this short.
# Largest value we tested (1 to 1024) before memory started to rise.
THRESHOLD = 64

def efficient_align(X, Y):
    if len(X) <= THRESHOLD or len(Y) <= THRESHOLD:
        _, a,b = basic_algo(X, Y)
        return a,b
    
    mid = len(X)//2
    n = len(Y)
    
    left = last_row(X[:mid], Y)                   # left[j]  : X_left vs Y[:j]
    right = last_row(X[mid:][::-1], Y[::-1])      # right[k] : X_right vs last k chars of Y
    split = min(range(n + 1), key=lambda j: left[j] + right[n - j])
    
    a1, b1 = efficient_align(X[:mid], Y[:split])
    a2, b2 = efficient_align(X[mid:], Y[split:])
    return a1 + a2, b1 + b2

def alignment_cost(a, b):
    return sum(gap_cost if p == "_" or q == "_" else mismatch(p, q) for p, q in zip(a, b))

def process_memory():
    if sys.platform == "win32":
        import psutil
        process = psutil.Process()
        memory_info=process.memory_info()
        memory_consumed = int(memory_info.rss/1024)
        return float(memory_consumed)
    # peak memory of the whole run
    from resource import getrusage, RUSAGE_SELF
    memory_consumed = getrusage(RUSAGE_SELF).ru_maxrss
    # ru_maxrss is in KB on Linux, but in bytes on macOS
    if sys.platform == "darwin":
        memory_consumed /= 1024
    return float(memory_consumed)

def efficient(input_file, output_file):

    X,Y=generate_input_strings(input_file)
    
    start_time = time.perf_counter()
    a,b=efficient_align(X, Y)
    end_time = time.perf_counter()
    time_taken = (end_time - start_time)*1000
    memory_consumed = process_memory()

    with open(output_file, "w") as file:
        file.write(f"{alignment_cost(a,b)}\n")
        file.write(f"{a}\n")
        file.write(f"{b}\n" )
        file.write(f"{time_taken}\n")
        file.write(f"{memory_consumed}\n")

if __name__ == "__main__":
    efficient(sys.argv[1], sys.argv[2])