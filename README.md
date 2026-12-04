# QR-generator

A QR Code generator built from scratch in Python.

QR-generator is a learning-focused implementation of the QR Code standard. It builds QR symbols without relying on an external QR-generation library, covering the process from data encoding and Reed-Solomon error correction to matrix construction, masking, and image rendering.

## Project status

**Backend implementation: feature-complete for the currently supported scope.**

The generator currently supports QR Code Versions 1–4, all four error-correction levels, three data-encoding modes, and PNG/SVG rendering. The command-line interface is planned for **v0.2.0**.

The project is still evolving. Support for additional QR versions, features, and interfaces may be added in future releases.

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
- [x] PNG rendering
- [x] SVG rendering
- [x] Configurable rendering scale and quiet zone
- [x] Automated unit and integration tests
- [ ] Command-line interface (planned for v0.2.0)
- [ ] Web interface (planned for v0.3.0)

## Installation

Clone the repository, then install the project and its development dependencies:

```bash
python -m pip install -e ".[dev]"
```

The project requires **Python 3.11 or later**.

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

Completed matrices can be rendered as PNG bytes or SVG text, or saved directly to files:

```python
from qr_generator import generate, render_png, render_svg, save_png, save_svg

matrix = generate("https://example.com")

png_data = render_png(matrix, scale=10, quiet_zone=4)
svg_text = render_svg(matrix, scale=10, quiet_zone=4)

save_png(matrix, "hello.png", scale=10, quiet_zone=4)
save_svg(matrix, "hello.svg", scale=10, quiet_zone=4)
```

Both renderers support configurable module scaling and quiet-zone dimensions. The default quiet zone is four modules.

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
|---|---|
| **v0.1.9** | Backend stabilization, public API and documentation cleanup, release checks |
| **v0.2.0** | Command-line interface and terminal QR preview |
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
