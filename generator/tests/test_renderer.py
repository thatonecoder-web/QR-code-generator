"""Tests for QR code rendering and export functionality."""

import struct
import zlib

import pytest

from qr_generator.matrix import QRMatrix
from qr_generator.renderer import (
    PNG_SIGNATURE,
    render_png,
    render_svg,
    render_terminal,
    save_png,
    save_svg,
)


@pytest.fixture
def sample_matrix():
    """Create a small, fully populated QR matrix."""
    matrix = QRMatrix(2)
    matrix.set(0, 0, True)
    matrix.set(0, 1, False)
    matrix.set(1, 0, False)
    matrix.set(1, 1, True)
    return matrix


def decode_png(png_data):
    """Extract PNG dimensions and decompressed image data."""
    assert png_data.startswith(PNG_SIGNATURE)

    offset = len(PNG_SIGNATURE)
    width = height = None
    compressed_data = bytearray()

    while offset < len(png_data):
        length = struct.unpack(">I", png_data[offset:offset + 4])[0]
        chunk_type = png_data[offset + 4:offset + 8]
        chunk_data = png_data[offset + 8:offset + 8 + length]

        if chunk_type == b"IHDR":
            width, height = struct.unpack(">II", chunk_data[:8])

        elif chunk_type == b"IDAT":
            compressed_data.extend(chunk_data)

        elif chunk_type == b"IEND":
            break

        offset += length + 12

    return width, height, zlib.decompress(compressed_data)


def get_pixel(raw_data, width, x, y):
    """Return the RGB pixel at the specified coordinates."""
    row_length = 1 + width * 3
    row_start = y * row_length

    assert raw_data[row_start] == 0  # PNG filter type

    pixel_start = row_start + 1 + x * 3
    return tuple(raw_data[pixel_start:pixel_start + 3])


# SVG tests

def test_render_svg_returns_string(sample_matrix):
    result = render_svg(sample_matrix)

    assert isinstance(result, str)
    assert result.startswith("<svg")
    assert result.endswith("</svg>")


def test_render_svg_contains_dimensions(sample_matrix):
    result = render_svg(sample_matrix, scale=10, quiet_zone=4)

    # (2 + 4 + 4) * 10 = 100
    assert 'width="100"' in result
    assert 'height="100"' in result


def test_render_svg_contains_black_modules(sample_matrix):
    result = render_svg(sample_matrix, scale=10, quiet_zone=0)

    assert '<g fill="#000000">' in result
    assert '<rect x="0" y="0" width="10" height="10"/>' in result
    assert '<rect x="10" y="10" width="10" height="10"/>' in result


def test_save_svg_creates_file(sample_matrix, tmp_path):
    path = tmp_path / "test.svg"

    save_svg(sample_matrix, path)

    assert path.exists()
    assert path.read_text(encoding="utf-8").startswith("<svg")


# PNG tests

def test_render_png_returns_valid_signature(sample_matrix):
    result = render_png(sample_matrix)

    assert isinstance(result, bytes)
    assert result.startswith(PNG_SIGNATURE)


def test_render_png_contains_correct_dimensions(sample_matrix):
    result = render_png(sample_matrix, scale=10, quiet_zone=4)

    width, height, _ = decode_png(result)

    assert width == 100
    assert height == 100


def test_render_png_contains_black_and_white_pixels(sample_matrix):
    result = render_png(sample_matrix, scale=2, quiet_zone=0)

    width, height, raw_data = decode_png(result)

    assert width == 4
    assert height == 4

    assert get_pixel(raw_data, width, 0, 0) == (0, 0, 0)
    assert get_pixel(raw_data, width, 2, 0) == (255, 255, 255)
    assert get_pixel(raw_data, width, 0, 2) == (255, 255, 255)
    assert get_pixel(raw_data, width, 2, 2) == (0, 0, 0)


def test_render_png_quiet_zone_is_white(sample_matrix):
    result = render_png(sample_matrix, scale=2, quiet_zone=1)

    width, height, raw_data = decode_png(result)

    assert width == 8
    assert height == 8

    # Top-left quiet zone
    assert get_pixel(raw_data, width, 0, 0) == (255, 255, 255)

    # First black module starts after the quiet zone
    assert get_pixel(raw_data, width, 2, 2) == (0, 0, 0)


def test_save_png_creates_file(sample_matrix, tmp_path):
    path = tmp_path / "test.png"

    save_png(sample_matrix, path)

    assert path.exists()
    assert path.read_bytes().startswith(PNG_SIGNATURE)


# Validation tests

def test_render_svg_rejects_non_matrix():
    with pytest.raises(TypeError):
        render_svg("not a matrix")


def test_render_png_rejects_non_matrix():
    with pytest.raises(TypeError):
        render_png("not a matrix")


def test_render_svg_rejects_incomplete_matrix():
    matrix = QRMatrix(2)

    with pytest.raises(ValueError, match="incomplete"):
        render_svg(matrix)


def test_render_png_rejects_incomplete_matrix():
    matrix = QRMatrix(2)

    with pytest.raises(ValueError, match="incomplete"):
        render_png(matrix)


@pytest.mark.parametrize("scale", [0, -1, 1.5, True])
def test_render_svg_rejects_invalid_scale(sample_matrix, scale):
    with pytest.raises(ValueError):
        render_svg(sample_matrix, scale=scale)


@pytest.mark.parametrize("scale", [0, -1, 1.5, True])
def test_render_png_rejects_invalid_scale(sample_matrix, scale):
    with pytest.raises(ValueError):
        render_png(sample_matrix, scale=scale)


@pytest.mark.parametrize("quiet_zone", [-1, 1.5, True])
def test_render_svg_rejects_invalid_quiet_zone(
    sample_matrix, quiet_zone
):
    with pytest.raises(ValueError):
        render_svg(sample_matrix, quiet_zone=quiet_zone)


@pytest.mark.parametrize("quiet_zone", [-1, 1.5, True])
def test_render_png_rejects_invalid_quiet_zone(
    sample_matrix, quiet_zone
):
    with pytest.raises(ValueError):
        render_png(sample_matrix, quiet_zone=quiet_zone)

def test_render_terminal():
    """Render a complete matrix as terminal output."""
    matrix = QRMatrix(2)
    matrix.set(0, 0, True)
    matrix.set(0, 1, False)
    matrix.set(1, 0, False)
    matrix.set(1, 1, True)

    result = render_terminal(matrix, quiet_zone=0)

    assert result == "██  \n  ██"


def test_render_terminal_with_quiet_zone():
    """Include the requested quiet zone around the QR code."""
    matrix = QRMatrix(2)
    matrix.set(0, 0, True)
    matrix.set(0, 1, False)
    matrix.set(1, 0, False)
    matrix.set(1, 1, True)

    result = render_terminal(matrix, quiet_zone=1)
    rows = result.splitlines()

    assert len(rows) == 4
    assert all(len(row) == 8 for row in rows)
    assert rows[0] == " " * 8
    assert rows[1] == "  ██    "
    assert rows[2] == "    ██  "
    assert rows[3] == " " * 8


@pytest.mark.parametrize("quiet_zone", [-1, 1.5, True])
def test_render_terminal_rejects_invalid_quiet_zone(quiet_zone):
    """Reject invalid quiet-zone values."""
    matrix = QRMatrix(2)
    matrix.set(0, 0, True)
    matrix.set(0, 1, False)
    matrix.set(1, 0, False)
    matrix.set(1, 1, True)

    with pytest.raises(ValueError):
        render_terminal(matrix, quiet_zone=quiet_zone)


def test_render_terminal_rejects_non_matrix():
    """Reject objects that are not QRMatrix instances."""
    with pytest.raises(TypeError):
        render_terminal("not a matrix")


def test_render_terminal_rejects_incomplete_matrix():
    """Reject matrices containing unset modules."""
    matrix = QRMatrix(2)

    with pytest.raises(ValueError, match="incomplete QR matrix"):
        render_terminal(matrix)