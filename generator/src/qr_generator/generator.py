
"""The unified, end-to-end QR Code generation pipeline."""

from qr_generator import version_info
from qr_generator.matrix import QRMatrix
from qr_generator.patterns import add_patterns
from qr_generator.placement import place_data
from qr_generator.encoder import encode, encode_and_pad
from qr_generator.codewords import bits_to_codewords, build_final_codewords
from qr_generator.mask import select_best_mask
from qr_generator.format_info import add_format_information


def generate(
    data: str,
    error_correction: str = "M",
    mode: str = "byte",
) -> QRMatrix:
    """Generate a complete QR Code matrix."""

    if not isinstance(data, str):
        raise TypeError("data must be a string")

    if error_correction not in version_info.ERROR_CORRECTION_LEVELS:
        raise ValueError(
            f"error_correction must be one of "
            f"{version_info.ERROR_CORRECTION_LEVELS}"
        )

    for version in range(
        version_info.MIN_VERSION,
        version_info.MAX_VERSION + 1,
    ):
        encoded_bits = encode(data, mode, version)

        capacity_bits = (
            version_info.total_data_codewords(
                version,
                error_correction,
            ) * 8
        )

        if len(encoded_bits) <= capacity_bits:
            return generate_for_version(
                data,
                version,
                error_correction,
                mode,
            )

    raise ValueError(
        f"Data is too large for any supported version "
        f"(maximum version {version_info.MAX_VERSION}, "
        f"error correction level {error_correction}, "
        f"mode {mode})"
    )


def generate_for_version(
    data: str,
    version: int,
    error_correction: str = "M",
    mode: str = "byte",
) -> QRMatrix:
    """Generate a QR Code matrix for an explicitly selected version."""

    data_bits = encode_and_pad(
        data,
        version,
        error_correction,
        mode,
    )

    data_codewords = bits_to_codewords(data_bits)

    final_codewords = build_final_codewords(
        data_codewords,
        version,
        error_correction,
    )

    final_bits = "".join(
        format(codeword, "08b")
        for codeword in final_codewords
    )

    final_bits += "0" * version_info.remainder_bits(version)

    size = version_info.matrix_size(version)
    matrix = QRMatrix(size)

    add_patterns(matrix, version)
    place_data(matrix, final_bits)

    mask_id, masked_matrix = select_best_mask(matrix)

    add_format_information(
        masked_matrix,
        error_correction,
        mask_id,
    )

    return masked_matrix