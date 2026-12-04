"""Command-line interface for QR-generator."""

import argparse
import sys
from pathlib import Path

from qr_generator import (
    generate,
    render_terminal,
    save_png,
    save_svg,
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="qr-generator",
        description="Generate QR Codes from the command line.",
    )

    parser.add_argument(
        "data",
        nargs="?",
        help="Text or URL to encode.",
    )

    parser.add_argument(
        "-o",
        "--output",
        default=None,
        help="Output file path (default: qrcode.png unless using --terminal alone).",
    )

    parser.add_argument(
        "-e",
        "--error-correction",
        choices=["L", "M", "Q", "H"],
        default="M",
        help="Error-correction level (default: M).",
    )

    parser.add_argument(
        "-m",
        "--mode",
        choices=["numeric", "alphanumeric", "byte"],
        default="byte",
        help="Encoding mode (default: byte).",
    )

    parser.add_argument(
        "-s",
        "--scale",
        type=int,
        default=10,
        help="Pixels per module (default: 10).",
    )

    parser.add_argument(
        "-q",
        "--quiet-zone",
        type=int,
        default=4,
        help="Quiet-zone width in modules (default: 4).",
    )

    parser.add_argument(
        "--terminal",
        action="store_true",
        help="Display the generated QR code in the terminal.",
    )

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    if args.scale <= 0:
        parser.error("scale must be greater than 0")

    if args.quiet_zone < 0:
        parser.error("quiet zone cannot be negative")

    if not args.data or not args.data.strip():
        parser.error("you must provide non-empty text or a URL to encode")

    output_was_requested = args.output is not None
    output_path = Path(args.output or "qrcode.png")
    extension = output_path.suffix.lower()

    should_save = not args.terminal or output_was_requested

    if should_save:
        if not output_path.parent.exists():
            parser.error(
                f"output directory does not exist: {output_path.parent}"
            )

        if output_path.exists() and output_path.is_dir():
            parser.error(f"output path is a directory: {output_path}")

        if extension not in {".png", ".svg"}:
            parser.error("output file must have a .png or .svg extension")

    try:
        matrix = generate(
            args.data,
            error_correction=args.error_correction,
            mode=args.mode,
        )

        if args.terminal:
            print(
                render_terminal(
                    matrix,
                    quiet_zone=args.quiet_zone,
                )
            )

        if should_save:
            if extension == ".png":
                save_png(
                    matrix,
                    output_path,
                    scale=args.scale,
                    quiet_zone=args.quiet_zone,
                )
            else:
                save_svg(
                    matrix,
                    output_path,
                    scale=args.scale,
                    quiet_zone=args.quiet_zone,
                )

    except (TypeError, ValueError, OSError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    except Exception as exc:
        print(f"Unexpected error: {exc}", file=sys.stderr)
        return 1

    if should_save:
        print("QR Code generated successfully!")
        print(f"Output: {output_path}")

    print(f"Matrix: {matrix.size}x{matrix.size}")
    print(f"Error correction: {args.error_correction}")
    print(f"Encoding mode: {args.mode}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())