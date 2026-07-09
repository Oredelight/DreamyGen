VERSION = 4
SIZE = 4 * VERSION + 17  # = 33

# Finder pattern (7×7), row-major, 1=dark 0=light
FINDER_PATTERN = [
    [1, 1, 1, 1, 1, 1, 1],
    [1, 0, 0, 0, 0, 0, 1],
    [1, 0, 1, 1, 1, 0, 1],
    [1, 0, 1, 1, 1, 0, 1],
    [1, 0, 1, 1, 1, 0, 1],
    [1, 0, 0, 0, 0, 0, 1],
    [1, 1, 1, 1, 1, 1, 1],
]

# Alignment pattern (5×5), 1=dark 0=light
ALIGNMENT_PATTERN = [
    [1, 1, 1, 1, 1],
    [1, 0, 0, 0, 1],
    [1, 0, 1, 0, 1],
    [1, 0, 0, 0, 1],
    [1, 1, 1, 1, 1],
]

ALIGNMENT_CENTER = (26, 26)

DARK_MODULE_ROW = 4 * VERSION + 9 
DARK_MODULE_COL = 8

REMAINDER_BITS = 7


def _new_matrix():
    return [[-1] * SIZE for _ in range(SIZE)]


def _new_func_mask():
    return [[False] * SIZE for _ in range(SIZE)]


def _place_finder(matrix, func_mask, top_row, top_col):

    for r in range(7):
        for c in range(7):
            matrix[top_row + r][top_col + c] = FINDER_PATTERN[r][c]
            func_mask[top_row + r][top_col + c] = True


def _place_separators(matrix, func_mask):
    
    for c in range(8):              
        matrix[7][c] = 0
        func_mask[7][c] = True
    for r in range(7):              
        matrix[r][7] = 0
        func_mask[r][7] = True
    matrix[7][7] = 0                
    func_mask[7][7] = True

    for c in range(SIZE - 8, SIZE): 
        matrix[7][c] = 0
        func_mask[7][c] = True
    for r in range(7):             
        matrix[r][SIZE - 8] = 0
        func_mask[r][SIZE - 8] = True
    matrix[7][SIZE - 8] = 0        
    func_mask[7][SIZE - 8] = True

    for c in range(8):              
        matrix[SIZE - 8][c] = 0
        func_mask[SIZE - 8][c] = True
    for r in range(SIZE - 7, SIZE): 
        matrix[r][7] = 0
        func_mask[r][7] = True
    matrix[SIZE - 8][7] = 0         
    func_mask[SIZE - 8][7] = True


def _place_alignment(matrix, func_mask):
    cr, cc = ALIGNMENT_CENTER
    for r in range(-2, 3):
        for c in range(-2, 3):
            matrix[cr + r][cc + c] = ALIGNMENT_PATTERN[r + 2][c + 2]
            func_mask[cr + r][cc + c] = True


def _place_timing(matrix, func_mask):

    for i in range(8, SIZE - 8):
        val = 1 if i % 2 == 0 else 0
        matrix[6][i] = val
        func_mask[6][i] = True
        matrix[i][6] = val
        func_mask[i][6] = True


def _place_dark_module(matrix, func_mask):

    matrix[DARK_MODULE_ROW][DARK_MODULE_COL] = 1
    func_mask[DARK_MODULE_ROW][DARK_MODULE_COL] = True


def _reserve_format_areas(matrix, func_mask):
    for c in range(9):
        if not func_mask[8][c]:
            matrix[8][c] = 0
            func_mask[8][c] = True

    for r in range(9):
        if not func_mask[r][8]:
            matrix[r][8] = 0
            func_mask[r][8] = True

    for c in range(SIZE - 8, SIZE):
        matrix[8][c] = 0
        func_mask[8][c] = True

    for r in range(SIZE - 7, SIZE):
        matrix[r][8] = 0
        func_mask[r][8] = True

    # Ensure the dark module stays set (it sits at (25,8) between the strips)
    matrix[DARK_MODULE_ROW][DARK_MODULE_COL] = 1
    func_mask[DARK_MODULE_ROW][DARK_MODULE_COL] = True


def _place_data_bits(matrix, func_mask, bit_string: str):
    bit_idx = 0
    going_up = True
    col = SIZE - 1 

    while col >= 1:
        if col == 6:
            col -= 1
            continue

        row_range = range(SIZE - 1, -1, -1) if going_up else range(SIZE)

        for row in row_range:
            for dc in [0, 1]:         
                c = col - dc
                if 0 <= c < SIZE and not func_mask[row][c]:
                    matrix[row][c] = int(bit_string[bit_idx]) if bit_idx < len(bit_string) else 0
                    bit_idx += 1

        going_up = not going_up
        col -= 2


def build_matrix(bit_string: str):
    matrix = _new_matrix()
    func_mask = _new_func_mask()

    _place_finder(matrix, func_mask, 0, 0)              # top-left
    _place_finder(matrix, func_mask, 0, SIZE - 7)       # top-right
    _place_finder(matrix, func_mask, SIZE - 7, 0)       # bottom-left

    _place_separators(matrix, func_mask)
    _place_alignment(matrix, func_mask)
    _place_timing(matrix, func_mask)
    _place_dark_module(matrix, func_mask)
    _reserve_format_areas(matrix, func_mask)

    # Place data + EC bits
    _place_data_bits(matrix, func_mask, bit_string)

    return matrix, func_mask
