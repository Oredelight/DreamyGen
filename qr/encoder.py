ALPHANUMERIC_CHARS = set('0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ $%*+-./:')

ALPHANUMERIC_VALUES = {
    '0': 0,  '1': 1,  '2': 2,  '3': 3,  '4': 4,  '5': 5,  '6': 6,
    '7': 7,  '8': 8,  '9': 9,  'A': 10, 'B': 11, 'C': 12, 'D': 13,
    'E': 14, 'F': 15, 'G': 16, 'H': 17, 'I': 18, 'J': 19, 'K': 20,
    'L': 21, 'M': 22, 'N': 23, 'O': 24, 'P': 25, 'Q': 26, 'R': 27,
    'S': 28, 'T': 29, 'U': 30, 'V': 31, 'W': 32, 'X': 33, 'Y': 34,
    'Z': 35, ' ': 36, '$': 37, '%': 38, '*': 39, '+': 40, '-': 41,
    '.': 42, '/': 43, ':': 44,
}

MODE_INDICATORS = {
    'numeric':      '0001',
    'alphanumeric': '0010',
    'byte':         '0100',
    'kanji':        '1000',
}

# Character count indicator bit-widths for versions 1–9
CHAR_COUNT_BITS = {
    'numeric':      10,
    'alphanumeric': 9,
    'byte':         8,
    'kanji':        8,
}

# Version 4 character capacity per EC level and mode
VERSION4_CAPACITY = {
    'L': {'numeric': 187, 'alphanumeric': 114, 'byte': 78, 'kanji': 48},
    'M': {'numeric': 149, 'alphanumeric': 90,  'byte': 62, 'kanji': 38},
    'Q': {'numeric': 111, 'alphanumeric': 67,  'byte': 46, 'kanji': 28},
    'H': {'numeric': 82,  'alphanumeric': 50,  'byte': 34, 'kanji': 21},
}

# Version 4 total data codewords per EC level
VERSION4_DATA_CODEWORDS = {
    'L': 80,
    'M': 64,
    'Q': 48,
    'H': 36,
}

VERSION4_REMAINDER_BITS = 7

# Padding bytes (alternating)
PAD_BYTES = [0xEC, 0x11]

def detect_mode(data: str) -> str:
    # Determine the minimum encoding mode for the input string.Returns one of: 'numeric', 'alphanumeric', 'byte', 'kanji'
    if not data:
        return 'byte'

    if all(c in '0123456789' for c in data):
        return 'numeric'

    if all(c in ALPHANUMERIC_CHARS for c in data):
        return 'alphanumeric'

    try:
        data.encode('iso-8859-1')
        return 'byte'
    except (UnicodeEncodeError, UnicodeDecodeError):
        return 'kanji'


def _encode_numeric(data: str) -> str:
    # Encode numeric string as bit string.
    bits = ''
    for i in range(0, len(data), 3):
        chunk = data[i:i + 3]
        if len(chunk) == 3:
            bits += format(int(chunk), '010b')
        elif len(chunk) == 2:
            bits += format(int(chunk), '07b')
        else:
            bits += format(int(chunk), '04b')
    return bits


def _encode_alphanumeric(data: str) -> str:
    # Encode alphanumeric string as bit string.
    bits = ''
    for i in range(0, len(data), 2):
        if i + 1 < len(data):
            val = 45 * ALPHANUMERIC_VALUES[data[i]] + ALPHANUMERIC_VALUES[data[i + 1]]
            bits += format(val, '011b')
        else:
            bits += format(ALPHANUMERIC_VALUES[data[i]], '06b')
    return bits


def _encode_byte(data: str) -> str:
    # Encode ISO-8859-1 string as bit string.
    return ''.join(format(b, '08b') for b in data.encode('iso-8859-1'))


def encode_data(data: str, mode: str, ec_level: str) -> list:
    # Encode the input string for QR Code Version 4 at the given EC level.
    # Returns a list of integer data codewords (each 0–255) ready for Reed-Solomon processing.
    # Raises ValueError if the input exceeds the version 4 capacity.
    capacity = VERSION4_CAPACITY[ec_level][mode]
    if len(data) > capacity:
        raise ValueError(
            f"Input is {len(data)} characters, but version 4 {ec_level}-level "
            f"{mode} mode only supports up to {capacity} characters."
        )

    total_codewords = VERSION4_DATA_CODEWORDS[ec_level]
    total_bits = total_codewords * 8

    bits = MODE_INDICATORS[mode]

    bits += format(len(data), f'0{CHAR_COUNT_BITS[mode]}b')

    if mode == 'numeric':
        bits += _encode_numeric(data)
    elif mode == 'alphanumeric':
        bits += _encode_alphanumeric(data)
    elif mode == 'byte':
        bits += _encode_byte(data)
    else:
        raise ValueError(
            "Kanji mode is not supported. "
            "Please ensure your input only contains ISO-8859-1 characters."
        )

    remaining = total_bits - len(bits)
    bits += '0' * min(4, remaining)

    while len(bits) % 8 != 0:
        bits += '0'

    pad_idx = 0
    while len(bits) < total_bits:
        bits += format(PAD_BYTES[pad_idx % 2], '08b')
        pad_idx += 1

    return [int(bits[i:i + 8], 2) for i in range(0, len(bits), 8)]
