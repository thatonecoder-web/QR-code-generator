# QR-generator

A QR Code generator built from scratch in Python, with a command-line interface and an integrated Flask web application.

QR-generator is a learning-focused implementation of the QR Code generation process. It covers data encoding, Reed-Solomon error correction, QR matrix construction, masking, and image rendering without relying on an external QR-generation library.

## Features

- QR Code Versions 1–4
- Numeric, alphanumeric, and byte-mode encoding
- Automatic encoding-mode selection in the Python API and web application
- Automatic QR version selection
- Four error-correction levels: L, M, Q, and H
- Reed-Solomon error correction
- All eight QR masking patterns and automatic mask selection
- PNG, SVG, and terminal rendering
- Configurable image scale and quiet-zone dimensions
- Direct and interactive command-line workflows
- Flask web application and browser frontend
- Browser-based PNG and SVG generation and downloads
- API input validation, request-size protection, and standardized error responses
- Automated unit and integration tests

## Project status

**Current development milestone: v0.2.2**

The v0.2.2 milestone adds automatic encoding-mode selection to the generator and completes its integration with the browser frontend.

The Python package metadata version is currently `0.1.9.5`. The development milestone and package version are tracked separately; the package version will change when a formal package release is prepared.

## Requirements

- Python 3.11 or later
- pip

## Installation

Clone the repository:

```bash
git clone https://github.com/thatonecoder-web/QR-code-generator.git
cd QR-code-generator
```

Install the package with web and development dependencies:

```bash
python -m pip install -e ".[web,dev]"
```

For generator and CLI development without the Flask application:

```bash
python -m pip install -e ".[dev]"
```

## Quick start

### Python API

```python
from qr_generator import generate, save_png

matrix = generate(
    "Hello, QR-generator!",
    error_correction="M",
    mode="auto",
)

save_png(matrix, "qrcode.png", scale=10, quiet_zone=4)
```

The Python API supports the following encoding modes:

| Mode | Behaviour |
| --- | --- |
| `numeric` | Encodes numeric characters |
| `alphanumeric` | Encodes characters in the QR alphanumeric character set |
| `byte` | Encodes data in byte mode |
| `auto` | Selects one mode for the complete input |

Automatic selection uses numeric mode for non-empty ASCII digit strings, alphanumeric mode when every character belongs to the QR alphanumeric character set, and byte mode otherwise. It selects one mode for the entire input; it does not perform mixed-mode segmentation. The Python API defaults to `byte` when no mode is specified.

### Command-line interface

Generate a QR code:

```bash
qr-generator "Hello, QR-generator!"
```

Start interactive mode:

```bash
qr-generator --interactive
```

Display a QR code in the terminal:

```bash
qr-generator "Hello!" --terminal
```

The CLI currently offers explicit `numeric`, `alphanumeric`, and `byte` modes. Automatic mode selection is available through the Python API and web application, not as a CLI mode option.

### Web application

Start the Flask development server from the repository root:

```bash
python -m flask --app webapp.app run --debug
```

Open:

```text
http://127.0.0.1:5000
```

The browser frontend sends generation settings to the Flask API and provides PNG and SVG downloads.

## Running tests

Run the complete test suite from the repository root:

```bash
python -m pytest -q
```

The configured test paths include both `generator/tests/` and `webapp/tests/`. The v0.2.2 development checkpoint was verified with 315 passing tests.

## Repository structure

| Directory | Purpose |
| --- | --- |
| `generator/` | Python QR-generation package, examples, and generator tests |
| `webapp/` | Flask application and API tests |
| `frontend/` | HTML, CSS, JavaScript, and browser assets |
| `documentation/` | Project documentation and technical references |
| `images/` | Project images and generated examples |

## Documentation

- [Documentation index](documentation/README.md)
- [API reference](documentation/API.md)
- [Architecture overview](documentation/ARCHITECTURE.md)
- [Changelog](documentation/CHANGELOG.md)
- [Frontend guide](frontend/README.md)

## Supported scope and limitations

The implementation currently supports QR Code Versions 1–4. It is not a complete implementation of every QR Code version or feature in the standard.

Automatic mode selection chooses a single encoding mode for the complete payload. Mixed-mode segmentation is not currently implemented.

Internal round-trip tests decode generated matrices back into their original payloads. These tests help verify the encoding, placement, masking, and error-correction pipeline, but they are not a substitute for independent QR-scanner or physical-device testing.

## Technology

- Python and setuptools
- Flask
- HTML, CSS, and JavaScript
- pytest

## License

This project is distributed under the MIT License. See [LICENSE](LICENSE).
