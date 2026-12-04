# QR-generator

A QR Code generator built from scratch in Python.

QR-generator is a learning-focused implementation of the QR Code standard. It builds QR symbols without relying on an external QR-generation library, covering the process from data encoding and Reed-Solomon error correction to matrix construction, masking, and rendering.

## Project status

**Current development version: `0.1.9.5`.**

The backend supports QR Code Versions 1–4, all four error-correction levels, and three data-encoding modes. Completed QR matrices can be rendered as PNG, SVG, or terminal output. The command-line interface supports direct generation, guided interactive generation, configurable encoding and error-correction options, image export, and terminal previews.

The interactive CLI implementation is complete on the v0.2.0 development branch. The current package version remains **0.1.9.5** until the v0.2.0 release is finalized. The project is still evolving, and support for additional QR versions, features, and interfaces may be added in future versions.

## Features

- [x] Numeric, alphanumeric, and byte-mode encoding
- [x] QR Code Versions 1–4
- [x] Automatic version selection
- [x] Error-correction levels L, M, Q, and H
- [x] Reed-Solomon error correction
- [x] Data and error-correction codeword interleaving
- [x] Finder, separator, timing, and alignment patterns
- [x] Format information
- [x] All eight QR masking patterns
- [x] Automatic mask selection using penalty scoring
- [x] PNG rendering and file export
- [x] SVG rendering and file export
- [x] Terminal QR rendering and preview
- [x] Configurable image scale and quiet-zone dimensions
- [x] Command-line interface for QR generation
- [x] CLI options for error correction, encoding mode, scale, and quiet zone
- [x] Interactive CLI mode with validated prompts, defaults, and cancellation handling
- [x] Automated unit and integration tests
- [ ] Web interface (planned for v0.3.0)

## Installation

Clone the repository, then install the project and its development dependencies:

```bash
python -m pip install -e ".[dev]"
```

The project requires **Python 3.11 or later**. Installing the package also makes the `qr-generator` command available in the active environment.

## Quick start

Generate and print a QR matrix:

```python
from qr_generator import generate

matrix = generate("Hello, QR-generator!", error_correction="M")
print(matrix)
```

The generator selects the smallest supported QR version that can contain the input for the selected error-correction level.

### Encoding modes

The generator supports three encoding modes:

```python
from qr_generator import generate

numeric = generate("0123456789", mode="numeric")
alphanumeric = generate("HELLO WORLD", mode="alphanumeric")
byte = generate("Hello, QR-generator!", mode="byte")
```

The default mode is `byte`. Select a mode that can represent the supplied data.

### Error correction

Choose one of the four standard QR error-correction levels:

```python
from qr_generator import generate

matrix = generate("Hello, QR-generator!", error_correction="H")
```

Available levels are `L`, `M`, `Q`, and `H`. Higher levels provide more error-correction capacity but leave less room for data.

### Rendering and export

Completed matrices can be rendered as PNG bytes, SVG text, or terminal text, or saved directly to files:

```python
from qr_generator import (
    generate,
    render_png,
    render_svg,
    render_terminal,
    save_png,
    save_svg,
)

matrix = generate("https://example.com")

png_data = render_png(matrix, scale=10, quiet_zone=4)
svg_text = render_svg(matrix, scale=10, quiet_zone=4)
terminal_text = render_terminal(matrix, quiet_zone=4)

save_png(matrix, "hello.png", scale=10, quiet_zone=4)
save_svg(matrix, "hello.svg", scale=10, quiet_zone=4)

print(terminal_text)
```

PNG and SVG rendering support configurable module scaling and quiet-zone dimensions. The default quiet zone is four modules. Terminal rendering uses block characters and supports a configurable quiet zone.

## Command-line usage

After installation, generate a QR code by passing the text or URL as the positional argument:

```bash
qr-generator "Hello, QR-generator!"
```

By default, the command saves a PNG file named `qrcode.png`.

Choose an output path and format with `-o` or `--output`:

```bash
qr-generator "https://example.com" -o example.svg
qr-generator "Hello" -o hello.png
```

Configure error correction, encoding mode, image scale, and quiet-zone width:

```bash
qr-generator "123456789" -e H -m numeric -s 12 -q 4 -o numeric.png
```

Display the QR code directly in the terminal without saving an image:

```bash
qr-generator "Hello, terminal!" --terminal
```

Terminal preview can also be combined with PNG or SVG export:

```bash
qr-generator "https://example.com" --terminal -o example.png
qr-generator "https://example.com" --terminal -o example.svg
```

### Interactive mode

Launch the guided workflow explicitly:

```bash
qr-generator --interactive
```

Running `qr-generator` without positional data also launches interactive mode. The prompts let you choose:

1. The text or URL to encode.
2. The error-correction level (`L`, `M`, `Q`, or `H`).
3. The encoding mode (numeric, alphanumeric, or byte).
4. The output format (PNG, SVG, or terminal preview).
5. The output filename and image scale when saving PNG or SVG.
6. The quiet-zone width.

Press Enter to accept a displayed default. Invalid choices and numeric values are rejected and prompted again. Ctrl+C or end-of-input cancels the session cleanly. The input payload is preserved exactly, including leading and trailing spaces; whitespace-only input is rejected.

Interactive mode is a separate guided workflow. Do not combine `--interactive` (or an omitted positional data argument) with direct-generation options such as `--output`, `--mode`, or `--scale`. Choose those options in the prompts instead. The selected PNG or SVG format must match the output filename extension.

### CLI options

| Option | Description |
| --- | --- |
| `data` | Text or URL to encode |
| `-o, --output` | Output image path; defaults to `qrcode.png` when saving |
| `-e, --error-correction` | Error-correction level: `L`, `M`, `Q`, or `H` (default: `M`) |
| `-m, --mode` | Encoding mode: `numeric`, `alphanumeric`, or `byte` (default: `byte`) |
| `-s, --scale` | Pixels per module for PNG/SVG output (default: `10`) |
| `-q, --quiet-zone` | Quiet-zone width in modules (default: `4`) |
| `--terminal` | Display a terminal preview; combine with `-o` to also save an image |
| `-i, --interactive` | Launch guided interactive mode |
| `-h, --help` | Display CLI help |

The output extension must be `.png` or `.svg` when saving to a file. Using `--terminal` without `-o` displays the QR code without creating an image file. If the positional data argument is omitted, the CLI starts interactive mode.

## Supported scope

This implementation currently supports QR Code Versions 1–4. It is not yet a full implementation of every QR Code version or feature in the standard.

The automated integration tests include an internal decoder that reads generated matrices back into their original payloads. These round-trip tests help verify the encoding, placement, masking, and error-correction pipeline. They are not a substitute for validation with independent QR-decoding software or physical-device camera testing.

## Running tests

Install the development dependencies, then run:

```bash
python -m pytest
```

Tests are located in `generator/tests/`. The package source is located in `generator/src/qr_generator/`.

## Example

A basic generation example is available at:

`generator/examples/basic.py`

After installing the package, run it from the repository root:

```bash
python generator/examples/basic.py
```

## Development roadmap

| Version | Focus |
| --- | --- |
| **v0.1.9.5 (current)** | Backend, public API, PNG/SVG rendering, CLI generation, and terminal preview |
| **v0.2.0 (in development)** | Interactive CLI mode, prompt validation, and usability improvements; implementation complete, release verification pending |
| **v0.3.0** | Web interface, live preview, and image downloads |

## Why build this?

Most QR Code libraries make generation a one-line operation. That's convenient, but it can hide the algorithms and structures that make a QR Code work.

QR-generator is an effort to implement those pieces from the ground up and explore the mathematics, encoding rules, and data structures behind QR Codes.

## Technology

- **Language:** Python
- **Build system:** setuptools
- **Testing:** pytest
- **Runtime dependencies:** Python standard library

See [CHANGELOG.md](CHANGELOG.md) for the project history.
