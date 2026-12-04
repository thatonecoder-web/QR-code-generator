"""QR code rendering and export functionality."""

import struct
import zlib
from pathlib import Path
from typing import Union

from .matrix import QRMatrix


PathLike = Union[str, Path]

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def _validate_matrix(matrix: QRMatrix) -> list[list[bool]]:
    """Validate and return a complete QR matrix."""
    if not isinstance(matrix, QRMatrix):
        raise TypeError("matrix must be a QRMatrix instance")

    grid = matrix.to_list()

    for row in grid:
        for value in row:
            if not isinstance(value, bool):
                raise ValueError(
                    "Cannot render an incomplete QR matrix"
                )

    return grid


def _validate_dimensions(scale: int, quiet_zone: int) -> None:
    """Validate rendering dimensions."""
    if type(scale) is not int or scale <= 0:
        raise ValueError("Scale must be a positive integer")

    if type(quiet_zone) is not int or quiet_zone < 0:
        raise ValueError("Quiet zone must be a non-negative integer")


def render_svg(
    matrix: QRMatrix,
    scale: int = 10,
    quiet_zone: int = 4,
) -> str:
    """Render a QR matrix as SVG markup."""
    grid = _validate_matrix(matrix)
    _validate_dimensions(scale, quiet_zone)

    size = len(grid)
    dimension = (size + quiet_zone * 2) * scale
    offset = quiet_zone * scale

    elements = [
        (
            '<svg xmlns="http://www.w3.org/2000/svg" '
            f'width="{dimension}" height="{dimension}" '
            f'viewBox="0 0 {dimension} {dimension}">'
        ),
        f'<rect width="{dimension}" height="{dimension}" fill="#ffffff"/>',
        '<g fill="#000000">',
    ]

    for row_index, row in enumerate(grid):
        for column_index, value in enumerate(row):
            if value:
                x = offset + column_index * scale
                y = offset + row_index * scale

                elements.append(
                    f'<rect x="{x}" y="{y}" '
                    f'width="{scale}" height="{scale}"/>'
                )

    elements.extend(["</g>", "</svg>"])

    return "\n".join(elements)


def save_svg(
    matrix: QRMatrix,
    path: PathLike,
    scale: int = 10,
    quiet_zone: int = 4,
) -> None:
    """Render and save a QR matrix as an SVG file."""
    svg = render_svg(matrix, scale, quiet_zone)
    Path(path).write_text(svg, encoding="utf-8")


def _png_chunk(chunk_type: bytes, data: bytes) -> bytes:
    """Build a PNG chunk with its length and CRC."""
    chunk = chunk_type + data
    crc = zlib.crc32(chunk) & 0xFFFFFFFF

    return (
        struct.pack(">I", len(data))
        + chunk
        + struct.pack(">I", crc)
    )


def render_png(
    matrix: QRMatrix,
    scale: int = 10,
    quiet_zone: int = 4,
) -> bytes:
    """Render a QR matrix as PNG image data."""
    grid = _validate_matrix(matrix)
    _validate_dimensions(scale, quiet_zone)

    size = len(grid)
    dimension = (size + quiet_zone * 2) * scale

    if dimension > 0x7FFFFFFF:
        raise ValueError("Rendered image dimensions are too large")

    black = b"\x00\x00\x00"
    white = b"\xff\xff\xff"

    quiet_pixels = quiet_zone * scale
    quiet_row = b"\x00" + white * dimension

    image_data = bytearray()

    # Top quiet zone
    for _ in range(quiet_pixels):
        image_data.extend(quiet_row)

    # QR matrix
    for row in grid:
        pixel_row = bytearray(b"\x00")
        pixel_row.extend(white * quiet_pixels)

        for value in row:
            pixel = black if value else white
            pixel_row.extend(pixel * scale)

        pixel_row.extend(white * quiet_pixels)

        for _ in range(scale):
            image_data.extend(pixel_row)

    # Bottom quiet zone
    for _ in range(quiet_pixels):
        image_data.extend(quiet_row)

    # PNG header
    ihdr = struct.pack(
        ">2I5B",
        dimension,
        dimension,
        8,  # Bit depth
        2,  # Truecolour RGB
        0,  # Compression method
        0,  # Filter method
        0,  # No interlacing
    )

    compressed_data = zlib.compress(bytes(image_data))

    return (
        PNG_SIGNATURE
        + _png_chunk(b"IHDR", ihdr)
        + _png_chunk(b"IDAT", compressed_data)
        + _png_chunk(b"IEND", b"")
    )


def save_png(
    matrix: QRMatrix,
    path: PathLike,
    scale: int = 10,
    quiet_zone: int = 4,
) -> None:
    """Render and save a QR matrix as a PNG file."""
    png_data = render_png(matrix, scale, quiet_zone)
    Path(path).write_bytes(png_data)


def render_terminal(
    matrix: QRMatrix,
    quiet_zone: int = 4,
) -> str:
    """Render a QR matrix as a block-based terminal string."""
    grid = _validate_matrix(matrix)
    _validate_dimensions(1, quiet_zone)

    empty_row = " " * (matrix.size + quiet_zone * 2) * 2
    output = [empty_row] * quiet_zone

    for row in grid:
        rendered_row = " " * (quiet_zone * 2)

        for value in row:
            rendered_row += "██" if value else "  "

        rendered_row += " " * (quiet_zone * 2)
        output.append(rendered_row)

    output.extend([empty_row] * quiet_zone)

    return "\n".join(output)