MASK_CONDITIONS = [
    lambda r, c: (r + c) % 2 == 0,
    lambda r, c: r % 2 == 0,
    lambda r, c: c % 3 == 0,
    lambda r, c: (r + c) % 3 == 0,
    lambda r, c: (r // 2 + c // 3) % 2 == 0,
    lambda r, c: (r * c) % 2 + (r * c) % 3 == 0,
    lambda r, c: ((r * c) % 2 + (r * c) % 3) % 2 == 0,
    lambda r, c: ((r + c) % 2 + (r * c) % 3) % 2 == 0,
]

def apply_mask(matrix: list, func_mask: list, mask_num: int) -> list:

    size = len(matrix)
    masked = [row[:] for row in matrix]
    condition = MASK_CONDITIONS[mask_num]
    for r in range(size):
        for c in range(size):
            if not func_mask[r][c] and condition(r, c):
                masked[r][c] ^= 1
    return masked


def _rule1(matrix: list) -> int:

    size = len(matrix)
    penalty = 0

    def _score_run(run):
        return (3 + run - 5) if run >= 5 else 0

    # Rows
    for r in range(size):
        run = 1
        for c in range(1, size):
            if matrix[r][c] == matrix[r][c - 1]:
                run += 1
            else:
                penalty += _score_run(run)
                run = 1
        penalty += _score_run(run)

    # Columns
    for c in range(size):
        run = 1
        for r in range(1, size):
            if matrix[r][c] == matrix[r - 1][c]:
                run += 1
            else:
                penalty += _score_run(run)
                run = 1
        penalty += _score_run(run)

    return penalty


def _rule2(matrix: list) -> int:
    
    size = len(matrix)
    penalty = 0
    for r in range(size - 1):
        for c in range(size - 1):
            v = matrix[r][c]
            if v == matrix[r][c + 1] == matrix[r + 1][c] == matrix[r + 1][c + 1]:
                penalty += 3
    return penalty


# Pre-defined 11-module rule-3 patterns (and their reverses are both checked)
_PATTERN_A = [1, 0, 1, 1, 1, 0, 1, 0, 0, 0, 0]
_PATTERN_B = [0, 0, 0, 0, 1, 0, 1, 1, 1, 0, 1]


def _rule3(matrix: list) -> int:
    
    size = len(matrix)
    penalty = 0

    for r in range(size):
        for c in range(size - 10):
            row_slice = [matrix[r][c + i] for i in range(11)]
            if row_slice == _PATTERN_A or row_slice == _PATTERN_B:
                penalty += 40

    for c in range(size):
        for r in range(size - 10):
            col_slice = [matrix[r + i][c] for i in range(11)]
            if col_slice == _PATTERN_A or col_slice == _PATTERN_B:
                penalty += 40

    return penalty


def _rule4(matrix: list) -> int:
    
    size = len(matrix)
    total = size * size
    dark = sum(matrix[r][c] for r in range(size) for c in range(size))
    pct = dark * 100 // total
    prev5 = (pct // 5) * 5
    next5 = prev5 + 5
    prev_diff = abs(prev5 - 50) // 5
    next_diff = abs(next5 - 50) // 5
    return min(prev_diff, next_diff) * 10


def _penalty(matrix: list) -> int:
    return _rule1(matrix) + _rule2(matrix) + _rule3(matrix) + _rule4(matrix)


def choose_best_mask(matrix: list, func_mask: list):
   
    best_mask = 0
    best_score = float('inf')
    best_matrix = None

    for mask_num in range(8):
        candidate = apply_mask(matrix, func_mask, mask_num)
        score = _penalty(candidate)
        if score < best_score:
            best_score = score
            best_mask = mask_num
            best_matrix = candidate

    return best_mask, best_matrix
