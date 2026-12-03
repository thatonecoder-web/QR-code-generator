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
        """Generate a complete QR Code matrix.

    Automatically selects the smallest supported version (1-4)
    that fits the supplied data and encoding mode.

    Supported modes:
        - numeric
        - alphanumeric
        - byte

    Args:
        data: Text to encode.
        error_correction: Error correction level (L, M, Q, H).
        mode: Encoding mode.

    Returns:
        A completed QRMatrix.
    """
        if not isinstance(data, str):
                raise TypeError("data must be a string")

        if error_correction not in version_info.ERROR_CORRECTION_LEVELS:
                raise ValueError(
                        f"error_correction must be one of {version_info.ERROR_CORRECTION_LEVELS}"
                )

        for version in range(
                verion_info.MIN_VERSION, version_info.MAX_VERSION + 1
        ):
                encoded_bits = encode(data, mode, version)

                capcity_bits = (
                        version_info.total_data_codewords(
                                version,
                                error_correction,
                        ) * 8
                )

                if len(encoded_bits) <= capcity_bits:
                        return generate_for_version(
                                data,
                                error_correction,
                                mode,
                                version,
                        )

                raise ValueError(
                        f"Data is too large for any supported version "
                        f"(maximum version {version_info.MAX_VERSION}, "
                        f"error correction level {error_correction}, "
                        f"mode {mode})"
                )
def generate_for_version(
        data: str,
        error_correction: str,
        mode: str,
        version: int,
) -> QRMatrix:
    """Generate a QR Code matrix for an explicitly selected version.

    Args:
        data: Text to encode.
        version: QR Code version (1-4).
        error_correction: Error correction level (L, M, Q, H).
        mode: Encoding mode.

    Returns:
        A completed QRMatrix.
    """

    data_bits = encode_and_pad(data, mode, version, error_correction)
    data_codewords = bits_to_codewords(data_bits)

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