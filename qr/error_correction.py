_EXP = [0] * 512   # antilog table (extended to avoid modular wrap in loops)
_LOG = [0] * 256   # log table

_x = 1
for _i in range(255):
    _EXP[_i] = _x
    _LOG[_x] = _i
    _x <<= 1
    if _x & 0x100:
        _x ^= 0x11D        # reduce by primitive polynomial
for _i in range(255, 512):
    _EXP[_i] = _EXP[_i - 255]


def _gf_mul(a: int, b: int) -> int:
    if a == 0 or b == 0:
        return 0
    return _EXP[(_LOG[a] + _LOG[b]) % 255]


def _poly_mul(p: list, q: list) -> list:
    # Multiply two polynomials over GF(256).
    result = [0] * (len(p) + len(q) - 1)
    for i, pi in enumerate(p):
        for j, qj in enumerate(q):
            result[i + j] ^= _gf_mul(pi, qj)
    return result

# Reed-Solomon primitives

def _rs_generator_poly(n: int) -> list:
    g = [1]
    for i in range(n):
        g = _poly_mul(g, [1, _EXP[i]])
    return g


def _rs_remainder(message: list, generator: list) -> list:
    msg = list(message) + [0] * len(generator)
    for i in range(len(message)):
        coeff = msg[i]
        if coeff != 0:
            for j, g in enumerate(generator):
                msg[i + j] ^= _gf_mul(g, coeff)
    return msg[len(message):]


VERSION4_BLOCKS = {
    'L': [(1, 20, 80)],   # 1 block:  80 data + 20 EC = 100 total
    'M': [(2, 18, 32)],   # 2 blocks: 32 data + 18 EC each
    'Q': [(2, 26, 24)],   # 2 blocks: 24 data + 26 EC each
    'H': [(4, 16,  9)],   # 4 blocks:  9 data + 16 EC each
}

# Public API

def generate_ec_codewords(data_codewords: list, ec_level: str):
    block_specs = VERSION4_BLOCKS[ec_level]
    data_blocks = []
    ec_blocks = []

    idx = 0
    for num_blocks, ec_per_block, data_per_block in block_specs:
        generator = _rs_generator_poly(ec_per_block)
        for _ in range(num_blocks):
            block = data_codewords[idx: idx + data_per_block]
            idx += data_per_block
            data_blocks.append(block)
            ec_blocks.append(_rs_remainder(block, generator))

    return data_blocks, ec_blocks


def interleave(data_blocks: list, ec_blocks: list) -> list:
    result = []

    # Interleave data codewords column-by-column across blocks
    max_data = max(len(b) for b in data_blocks)
    for i in range(max_data):
        for block in data_blocks:
            if i < len(block):
                result.append(block[i])

    # Interleave EC codewords column-by-column across blocks
    max_ec = max(len(b) for b in ec_blocks)
    for i in range(max_ec):
        for block in ec_blocks:
            if i < len(block):
                result.append(block[i])

    return result
