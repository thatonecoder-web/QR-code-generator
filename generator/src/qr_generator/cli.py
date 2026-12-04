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
        help="Output file path (default: qrcode.png).",
    )

    parser.add_argument(
        "-e",
        "--error-correction",
        choices=["L", "M", "Q", "H"],
        default=None,
        help="Error-correction level (default: M).",
    )

    parser.add_argument(
        "-m",
        "--mode",
        choices=["numeric", "alphanumeric", "byte"],
        default=None,
        help="Encoding mode (default: byte).",
    )

    parser.add_argument(
        "-s",
        "--scale",
        type=int,
        default=None,
        help="Pixels per module (default: 10).",
    )

    parser.add_argument(
        "-q",
        "--quiet-zone",
        type=int,
        default=None,
        help="Quiet-zone width in modules (default: 4).",
    )

    parser.add_argument(
        "--terminal",
        action="store_true",
        help="Display the generated QR code in the terminal.",
    )

    parser.add_argument(
        "-i",
        "--interactive",
        action="store_true",
        help="Launch interactive mode.",
    )

    return parser


def prompt_choice(
    message: str,
    choices: dict[str, str],
    default: str,
) -> str:
    """Prompt the user to select one of several options."""

    options = "/".join(choices)
    default_label = choices[default]

    while True:
        response = input(
            f"{message} ({options}) [{default_label}]: "
        ).strip().upper()

        if not response:
            return default

        if response in choices:
            return response

        print(f"Invalid choice. Choose one of: {options}")


def prompt_integer(
    message: str,
    default: int,
    minimum: int,
) -> int:
    """Prompt the user for a validated integer."""

    while True:
        response = input(f"{message} [{default}]: ").strip()

        if not response:
            return default

        try:
            value = int(response)
        except ValueError:
            print("Please enter a valid whole number.")
            continue

        if value < minimum:
            print(f"Value must be at least {minimum}.")
            continue

        return value


def interactive_setup() -> dict:
    """Collect QR code configuration through interactive prompts."""

    print("\n=== QR-generator Interactive Mode ===\n")

    while True:
        data = input("Enter text or URL to encode: ")

        if data.strip():
            break

        print("Input cannot be empty. Please try again.")

    error_correction = prompt_choice(
        "Select error correction",
        {
            "L": "L",
            "M": "M",
            "Q": "Q",
            "H": "H",
        },
        "M",
    )

    mode = prompt_choice(
        "Select encoding mode",
        {
            "1": "Numeric",
            "2": "Alphanumeric",
            "3": "Byte",
        },
        "3",
    )

    mode = {
        "1": "numeric",
        "2": "alphanumeric",
        "3": "byte",
    }[mode]

    output_format = prompt_choice(
        "Select output format",
        {
            "1": "PNG",
            "2": "SVG",
            "3": "Terminal",
        },
        "1",
    )

    output_format = {
        "1": "png",
        "2": "svg",
        "3": "terminal",
    }[output_format]

    output_path = None
    scale = 10

    if output_format in {"png", "svg"}:
        default_filename = f"qrcode.{output_format}"

        filename = input(
            f"Output filename [{default_filename}]: "
        ).strip()

        output_path = Path(filename or default_filename)

        scale = prompt_integer(
            "Pixels per module",
            default=10,
            minimum=1,
        )

    quiet_zone = prompt_integer(
        "Quiet-zone width",
        default=4,
        minimum=0,
    )

    return {
        "data": data,
        "error_correction": error_correction,
        "mode": mode,
        "output_format": output_format,
        "output_path": output_path,
        "scale": scale,
        "quiet_zone": quiet_zone,
    }


def validate_output_path(
    parser: argparse.ArgumentParser,
    output_path: Path,
    expected_extension: str | None = None,
) -> None:
    """Validate an output path before attempting to save."""

    if not output_path.parent.is_dir():
        parser.error(
            "output directory does not exist or is not a directory: "
            f"{output_path.parent}"
        )

    if output_path.exists() and output_path.is_dir():
        parser.error(f"output path is a directory: {output_path}")

    extension = output_path.suffix.lower()

    if extension not in {".png", ".svg"}:
        parser.error("output file must have a .png or .svg extension")

    if expected_extension is not None and extension != expected_extension:
        parser.error(
            "output file extension must match the selected format: "
            f"{expected_extension}"
        )


def generate_qr(
    data: str,
    error_correction: str,
    mode: str,
    output_path: Path | None,
    scale: int,
    quiet_zone: int,
    terminal: bool = False,
) -> int:
    """Generate, display, and/or save a QR code."""

    try:
        matrix = generate(
            data,
            error_correction=error_correction,
            mode=mode,
        )

        if terminal:
            print(
                render_terminal(
                    matrix,
                    quiet_zone=quiet_zone,
                )
            )

        if output_path is not None:
            extension = output_path.suffix.lower()

            if extension == ".png":
                save_png(
                    matrix,
                    output_path,
                    scale=scale,
                    quiet_zone=quiet_zone,
                )
            elif extension == ".svg":
                save_svg(
                    matrix,
                    output_path,
                    scale=scale,
                    quiet_zone=quiet_zone,
                )

            print("QR Code generated successfully!")
            print(f"Output: {output_path}")

        print(f"Matrix: {matrix.size}x{matrix.size}")
        print(f"Error correction: {error_correction}")
        print(f"Encoding mode: {mode}")

        return 0

    except (TypeError, ValueError, OSError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    except Exception as exc:
        print(f"Unexpected error: {exc}", file=sys.stderr)
        return 1


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    interactive = args.interactive or args.data is None

    if args.interactive and args.data is not None:
        parser.error(
            "positional data cannot be combined with --interactive"
        )

    if interactive:
        provided_options = []

        if args.output is not None:
            provided_options.append("--output")
        if args.error_correction is not None:
            provided_options.append("--error-correction")
        if args.mode is not None:
            provided_options.append("--mode")
        if args.scale is not None:
            provided_options.append("--scale")
        if args.quiet_zone is not None:
            provided_options.append("--quiet-zone")
        if args.terminal:
            provided_options.append("--terminal")

        if provided_options:
            parser.error(
                "interactive mode cannot be combined with command-line "
                "generation options: " + ", ".join(provided_options)
            )

        try:
            config = interactive_setup()
        except (KeyboardInterrupt, EOFError):
            print("\nInteractive session cancelled.")
            return 0

        output_path = config["output_path"]

        if output_path is not None:
            validate_output_path(
                parser,
                output_path,
                expected_extension=f".{config['output_format']}",
            )

        return generate_qr(
            data=config["data"],
            error_correction=config["error_correction"],
            mode=config["mode"],
            output_path=output_path,
            scale=config["scale"],
            quiet_zone=config["quiet_zone"],
            terminal=config["output_format"] == "terminal",
        )

    error_correction = args.error_correction or "M"
    mode = args.mode or "byte"
    scale = args.scale if args.scale is not None else 10
    quiet_zone = args.quiet_zone if args.quiet_zone is not None else 4

    if scale <= 0:
        parser.error("scale must be greater than 0")

    if quiet_zone < 0:
        parser.error("quiet zone cannot be negative")

    if not args.data.strip():
        parser.error("you must provide non-empty text or a URL to encode")

    output_was_requested = args.output is not None
    output_path = Path(args.output or "qrcode.png")

    should_save = not args.terminal or output_was_requested

    if should_save:
        validate_output_path(parser, output_path)
    else:
        output_path = None

    return generate_qr(
        data=args.data,
        error_correction=error_correction,
        mode=mode,
        output_path=output_path,
        scale=scale,
        quiet_zone=quiet_zone,
        terminal=args.terminal,
    )


if __name__ == "__main__":
    raise SystemExit(main())