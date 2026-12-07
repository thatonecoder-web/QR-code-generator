import pytest

from qr_generator.encoder import encode, encode_and_pad
from qr_generator import version_info
from qr_generator.encoder import encode, encode_and_pad, select_mode

def test_encode_text():
    result = encode("Hello")

    assert isinstance(result, str)
    assert result == (
        "0100"
        "00000101"
        "01001000"
        "01100101"
        "01101100"
        "01101100"
        "01101111"
    )


def test_encode_single_character():
    result = encode("A")

    assert result == "01000000000101000001"


def test_encode_empty_string():
    assert encode("") == "010000000000"


def test_encode_rejects_non_string():
    with pytest.raises(TypeError):
        encode(123)

def test_encode_and_pad_fills_exact_capacity():
    bits = encode_and_pad("HI", 1, "L")

    assert len(bits) == version_info.total_data_codewords(1, "L") * 8


def test_encode_and_pad_includes_terminator_and_padding():
    bits = encode_and_pad("A", 1, "L")

    # Mode (4) + count (8) + "A" (8) = 20 bits, then terminator/padding.
    assert bits.startswith("0100" + "00000001" + "01000001")
    assert bits.endswith("00010001" + "11101100" + "00010001")


def test_encode_and_pad_rejects_data_too_large():
    too_long = "x" * (version_info.max_byte_capacity(1, "H") + 1)

    with pytest.raises(ValueError):
        encode_and_pad(too_long, 1, "H")


def test_encode_and_pad_exact_fit_has_no_padding_bytes():
    capacity = version_info.max_byte_capacity(1, "L")
    data = "x" * capacity

    bits = encode_and_pad(data, 1, "L")

    assert len(bits) == version_info.total_data_codewords(1, "L") * 8

def test_encode_numeric():
    result = encode("01234567", mode="numeric")

    assert result == (
        "0001"
        "0000001000"
        "0000001100"
        "0101011001"
        "1000011"
    )

def test_encode_numeric_preserves_leading_zeros():
    result = encode("007", mode="numeric")

    assert result == "0001" + "0000000011" + "0000000111"

def test_encode_numeric_rejects_non_numeric_characters():
    with pytest.raises(ValueError):
        encode('123ABC', mode='numeric')

def test_encode_numeric_rejects_non_ascii_digits():
    with pytest.raises(ValueError):
        encode("１２３", mode="numeric")

def test_encode_numeric_empty_string():
    assert encode("", mode="numeric") == "0001" + "0000000000"

# Alphanumeric mode tests

def test_encode_alphanumeric():
    result = encode("AB", mode="alphanumeric")

    assert result == (
        "0010"
        "000000010"
        "00111001101"
    )


def test_encode_alphanumeric_rejects_lowercase():
    with pytest.raises(ValueError):
        encode("hello", mode="alphanumeric")


def test_encode_alphanumeric_rejects_unsupported_characters():
    with pytest.raises(ValueError):
        encode("HELLO!", mode="alphanumeric")


# Byte mode tests

def test_encode_utf8():
    result = encode("é", mode="byte")

    assert result == (
        "0100"
        "00000010"
        "11000011"
        "10101001"
    )


# General validation tests

def test_encode_rejects_unsupported_mode():
    with pytest.raises(ValueError):
        encode("HELLO", mode="invalid")


def test_encode_rejects_invalid_version():
    with pytest.raises(ValueError):
        encode("HELLO", mode="byte", version=5)


def test_encode_and_pad_numeric():
    bits = encode_and_pad("12345", 1, "L", mode="numeric")

    assert len(bits) == version_info.total_data_codewords(1, "L") * 8
    assert bits.startswith("0001" + "0000000101")


def test_encode_and_pad_alphanumeric():
    bits = encode_and_pad("HELLO", 1, "L", mode="alphanumeric")

    assert len(bits) == version_info.total_data_codewords(1, "L") * 8
    assert bits.startswith("0010" + "000000101")

@pytest.mark.parametrize(
    ("data", "expected_mode"),
    [
        ("0123456789", "numeric"),
        ("HELLO WORLD", "alphanumeric"),
        ("HELLO: WORLD/123", "alphanumeric"),
        ("hello world", "byte"),
        ("Hello!", "byte"),
        ("Café", "byte"),
    ],
)
def test_select_mode(data, expected_mode):
    assert select_mode(data) == expected_mode


def test_encode_auto_uses_numeric_mode():
    assert encode("12345", mode="auto").startswith("0001")


def test_encode_auto_uses_alphanumeric_mode():
    assert encode("HELLO", mode="auto").startswith("0010")


def test_encode_auto_uses_byte_mode():
    assert encode("Hello", mode="auto").startswith("0100")