from qr.matrix import SIZE, DARK_MODULE_ROW, DARK_MODULE_COL

_EC_BITS = {'L': 0b01, 'M': 0b00, 'Q': 0b11, 'H': 0b10}

_FORMAT_MASK = 0b101010000010010

_BCH_GEN = 0b10100110111

_FORMAT_POS_1 = [
    (8, 0), (8, 1), (8, 2), (8, 3), (8, 4), (8, 5),  # bits 0-5
    (8, 7),                                             # bit 6  (col 6 = timing, skip to col 7)
    (8, 8),                                             # bit 7
    (7, 8),                                             # bit 8
    (5, 8),                                             # bit 9  (row 6 = timing, skip to row 5)
    (4, 8), (3, 8), (2, 8), (1, 8), (0, 8),            # bits 10-14
]

_FORMAT_POS_2 = [
    (SIZE - 1, 8), (SIZE - 2, 8), (SIZE - 3, 8),
    (SIZE - 4, 8), (SIZE - 5, 8), (SIZE - 6, 8), (SIZE - 7, 8),  # bits 0-6
    (8, SIZE - 8), (8, SIZE - 7), (8, SIZE - 6), (8, SIZE - 5),  # bits 7-10
    (8, SIZE - 4), (8, SIZE - 3), (8, SIZE - 2), (8, SIZE - 1),  # bits 11-14
]

def _bch_remainder(data5: int) -> int:

    remainder = data5 << 10
    for i in range(14, 9, -1):
        if remainder & (1 << i):
            remainder ^= (_BCH_GEN << (i - 10))
    return remainder & 0x3FF


def _format_word(ec_level: str, mask_num: int) -> int:

    data5 = (_EC_BITS[ec_level] << 3) | mask_num
    bch = _bch_remainder(data5)
    return ((data5 << 10) | bch) ^ _FORMAT_MASK


def place_format_info(matrix: list, ec_level: str, mask_num: int) -> None:
    fw = _format_word(ec_level, mask_num)
    bits = [(fw >> i) & 1 for i in range(15)]
    
    for i, (r, c) in enumerate(_FORMAT_POS_1):
        matrix[r][c] = bits[i]

    for i, (r, c) in enumerate(_FORMAT_POS_2):
        matrix[r][c] = bits[i]

    matrix[DARK_MODULE_ROW][DARK_MODULE_COL] = 1
