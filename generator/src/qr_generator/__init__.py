
"""QR-generator, experimental QR code generator."""

from .matrix import QRMatrix
from .generator import generate, generate_for_version
from .renderer import (
    render_png,
    render_svg,
    render_terminal,
    save_png,
    save_svg,
)

__version__ = "0.1.8.3"

__all__ = [
    "__version__",
    "QRMatrix",
    "generate",
    "generate_for_version",
    "render_png",
    "render_svg",
    "render_terminal",
    "save_png",
    "save_svg",
]
