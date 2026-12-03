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
def basic(s1:str, s2:str):

    rows = len(s1) + 1
    cols = len(s2) + 1
    opt = [[0 for _ in range(cols)] for _ in range(rows)]

    for i in range(rows):
        opt[i][0] = i * gap_cost
    for j in range(cols):
        opt[0][j] = j * gap_cost

    for i in range(1, rows):
        for j in range(1, cols):
            
            opt[i][j] = min (
                opt[i - 1][j - 1] + pair_cost[idx[s1[i - 1]]][idx[s2[j - 1]]],
                opt[i - 1][j] + gap_cost,
                opt[i][j - 1] + gap_cost
            )

    return opt[rows - 1][cols - 1]

#Functions needed for the Efficient Version
def mismatch(p, q):
    return pair_cost[idx[p]][idx[q]]

def last_row(X, Y):
    prev = [j * gap_cost for j in range(len(Y) + 1)]
    for i in range(1, len(X)+ 1):
        curr = [i * gap_cost] + [0] * len(Y)
        for j in range(1, len(Y) + 1):
            curr[j] = min(
                prev[j - 1] + mismatch(X[i - 1], Y[j - 1]),  # match/mismatch
                prev[j] + gap_cost,                              # gap in Y
                curr[j - 1] + gap_cost,                          # gap in X
            )
        prev = curr
    return prev

#Efficient Algorithm
def efficient_align(X, Y):
    if len(X) < 2 or len(Y) < 2:
        return basic(X, Y)
    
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

def efficient(input_file, output_file):

    X,Y=generate_input_strings(input_file)
    
    a,b=efficient_align(X, Y)
    #Calulations go here

    with open(output_file, "w") as file:
        file.write("Cost of alignment:" + alignment_cost(a,b))
        file.write("First string alignment:" + X)
        file.write("Second string alignment:" + Y)
        file.write("Time in miliseconds:"+ m_time)
        file.write("Memory in Kilobytes:"+ kilobytes)