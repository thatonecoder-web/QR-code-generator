"""Data encoding functionality for QR Code generation.

Supports:
- Automatic mode selection
- Numeric mode
- Alphanumeric mode
- Byte mode

Includes terminator bits, byte alignment, and padding
to fill the data capacity of a selected QR version.
"""

from qr_generator import version_info


# QR Code mode indicators
NUMERIC_MODE = "0001"
ALPHANUMERIC_MODE = "0010"
BYTE_MODE = "0100"

TERMINATOR = "0000"

_PAD_BYTES = ("11101100", "00010001")  # 0xEC, 0x11

ALPHANUMERIC_CHARSET = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ $%*+-./:"

MODE_INDICATORS = {
    "numeric": NUMERIC_MODE,
    "alphanumeric": ALPHANUMERIC_MODE,
    "byte": BYTE_MODE,
}


def _validate_mode(mode: str) -> None:
    """Validate the requested encoding mode."""
    if mode not in MODE_INDICATORS:
        raise ValueError(
            "mode must be one of "
            f"{tuple(MODE_INDICATORS.keys())}"
        )


def select_mode(data: str) -> str:
    """Select the most efficient supported encoding mode for the input.

    Numeric mode is preferred for ASCII digits.
    Alphanumeric mode is used when every character is supported.
    Byte mode handles everything else.
    """
    if not isinstance(data, str):
        raise TypeError("data must be a string")

    if data and data.isascii() and data.isdigit():
        return "numeric"

    if all(char in ALPHANUMERIC_CHARSET for char in data):
        return "alphanumeric"

    return "byte"


def _character_count_bits(mode: str, version: int) -> int:
    """Return the character count indicator width.

    Versions 1-9 use the following widths:
    Numeric: 10 bits
    Alphanumeric: 9 bits
    Byte: 8 bits
    """
    if not isinstance(version, int) or isinstance(version, bool):
        raise TypeError("version must be an integer")

    if not version_info.MIN_VERSION <= version <= version_info.MAX_VERSION:
        raise ValueError(
            f"version must be between "
            f"{version_info.MIN_VERSION} and "
            f"{version_info.MAX_VERSION}"
        )

    return {
        "numeric": 10,
        "alphanumeric": 9,
        "byte": 8,
    }[mode]


def _encode_numeric(data: str) -> str:
    """Encode numeric data into binary groups."""
    if data and (not data.isascii() or not data.isdigit()):
        raise ValueError(
            "Numeric mode only supports ASCII digits (0-9)"
        )

    bits = []

    for index in range(0, len(data), 3):
        group = data[index:index + 3]
        value = int(group)

        if len(group) == 3:
            width = 10
        elif len(group) == 2:
            width = 7
        else:
            width = 4

        bits.append(format(value, f"0{width}b"))

    return "".join(bits)


def _encode_alphanumeric(data: str) -> str:
    """Encode alphanumeric data into binary groups."""
    if any(char not in ALPHANUMERIC_CHARSET for char in data):
        raise ValueError(
            "Alphanumeric mode supports only: "
            f"{ALPHANUMERIC_CHARSET!r}"
        )

    bits = []
    index = 0

    while index + 1 < len(data):
        first = ALPHANUMERIC_CHARSET.index(data[index])
        second = ALPHANUMERIC_CHARSET.index(data[index + 1])

        value = first * 45 + second
        bits.append(format(value, "011b"))

        index += 2

    if index < len(data):
        value = ALPHANUMERIC_CHARSET.index(data[index])
        bits.append(format(value, "06b"))

    return "".join(bits)


def _encode_byte(data: str) -> str:
    """Encode UTF-8 data into binary bytes."""
    encoded = data.encode("utf-8")

    return "".join(
        format(byte, "08b")
        for byte in encoded
    )


def encode(
    data: str,
    mode: str = "byte",
    version: int = 1,
) -> str:
    """Encode text into a QR Code bitstream.

    Args:
        data: Text to encode.
        mode: Automatic, numeric, alphanumeric, or byte.
        version: QR Code version (1-4).

    Returns:
        A binary string containing the mode indicator,
        character count indicator, and encoded data.
    """
    if not isinstance(data, str):
        raise TypeError("data must be a string")

    if mode == "auto":
        mode = select_mode(data)

    _validate_mode(mode)

    count_width = _character_count_bits(mode, version)

    if mode == "byte":
        character_count = len(data.encode("utf-8"))
        data_bits = _encode_byte(data)

    elif mode == "numeric":
        character_count = len(data)
        data_bits = _encode_numeric(data)

    else:
        character_count = len(data)
        data_bits = _encode_alphanumeric(data)

    if character_count >= (1 << count_width):
        raise ValueError(
            f"Data exceeds the character count limit for {mode} mode"
        )

    count_bits = format(character_count, f"0{count_width}b")

    return (
        MODE_INDICATORS[mode]
        + count_bits
        + data_bits
    )


def encode_and_pad(
    data: str,
    version: int,
    level: str,
    mode: str = "byte",
) -> str:
    """Encode and pad data to the exact capacity of a QR Code.

    Adds:
    1. Terminator bits.
    2. Zero bits for byte alignment.
    3. Alternating 0xEC and 0x11 padding codewords.

    Args:
        data: Text to encode.
        version: QR Code version.
        level: Error correction level (L, M, Q, H).
        mode: Encoding mode.

    Returns:
        A binary string filling the exact data capacity.
    """
    capacity_bits = version_info.total_data_codewords(
        version,
        level,
    ) * 8

    bits = encode(data, mode, version)

    if len(bits) > capacity_bits:
        raise ValueError(
            f"Data does not fit in version {version} "
            f"(error correction level {level})"
        )

    # Add up to four terminator bits.
    terminator_length = min(
        len(TERMINATOR),
        capacity_bits - len(bits),
    )

    bits += TERMINATOR[:terminator_length]

    # Align to the next byte boundary.
    alignment_length = (-len(bits)) % 8

    bits += "0" * min(
        alignment_length,
        capacity_bits - len(bits),
    )

    # Fill remaining capacity with alternating pad codewords.
    pad_index = 0

    while len(bits) + 8 <= capacity_bits:
        bits += _PAD_BYTES[pad_index % 2]
        pad_index += 1

    return bits