# QR-generator Documentation

Welcome to the technical documentation for QR-generator.

QR-generator implements QR Code generation in Python and provides a command-line interface and a Flask-powered web application.

## Project status

**Current development milestone: v0.2.2**

This milestone introduces automatic encoding-mode selection in the Python generator and web application, alongside the completed browser frontend integration.

**Python package metadata version:** `0.1.9.5`

The development milestone and package metadata version are tracked separately. The package metadata version will be updated when a formal package release is prepared.

## Feature status

| Component | Status |
| --- | --- |
| Core QR generation | Implemented |
| QR versions 1–4 | Implemented |
| Numeric, alphanumeric, and byte encoding | Implemented |
| Automatic encoding-mode selection | Implemented in Python API and web application |
| PNG and SVG rendering | Implemented |
| Terminal rendering | Implemented |
| Direct and interactive CLI | Implemented |
| Flask web application | Integrated |
| Browser frontend | Integrated |
| API validation and structured errors | Implemented |
| Automated tests | Implemented |
| Formal package release | Pending |

## Documentation index

| Document | Description |
| --- | --- |
| [API Reference](API.md) | Flask routes, request parameters, responses, validation, and error codes |
| [Architecture](ARCHITECTURE.md) | Project structure, component responsibilities, and data flow |
| [Changelog](CHANGELOG.md) | Development history and notable changes |
| [Frontend Guide](../frontend/README.md) | Frontend files, local setup, and backend integration |

## Installation

Requirements:

- Python 3.11 or later
- pip

Clone the repository:

```bash
git clone https://github.com/thatonecoder-web/QR-code-generator.git
cd QR-code-generator
```

Install the web and development dependencies:

```bash
python -m pip install -e ".[web,dev]"
```

For generator and CLI development only:

```bash
python -m pip install -e ".[dev]"
```

## Running the project

### Python package

```python
from qr_generator import generate

matrix = generate("Hello, QR-generator!", mode="auto")
print(matrix)
```

The `auto` mode selects numeric, alphanumeric, or byte mode for the entire input. It does not split a payload into multiple encoding segments.

### Command-line interface

```bash
qr-generator "Hello, QR-generator!"
```

Interactive mode:

```bash
qr-generator --interactive
```

The CLI currently exposes numeric, alphanumeric, and byte modes. Automatic mode selection is available through the Python API and web application.

### Web application

From the repository root:

```bash
python -m flask --app webapp.app run --debug
```

The application is normally available at `http://127.0.0.1:5000`.

## Testing

Run the complete test suite:

```bash
python -m pytest -q
```

The pytest configuration includes:

- `generator/tests/`
- `webapp/tests/`

The v0.2.2 development checkpoint was verified with 315 passing tests.

## Supported QR functionality

- QR Code Versions 1–4
- Numeric, alphanumeric, and byte-mode encoding
- Automatic mode selection in the Python API and web application
- Error-correction levels L, M, Q, and H
- Automatic QR version selection
- Reed-Solomon error correction
- Eight masking patterns and automatic mask selection
- PNG, SVG, and terminal rendering

## Development principles

1. Keep QR-generation logic independent from the Flask application.
2. Validate external input before passing it to the generator.
3. Keep frontend and backend responsibilities separate.
4. Add automated tests for new functionality and regressions.
5. Document meaningful changes as development progresses.
6. Keep documentation aligned with the implemented behaviour and supported interfaces.

## Repository structure

```text
generator/
    examples/
    src/qr_generator/
    tests/

webapp/
    app.py
    tests/

frontend/
    index.html
    assets/

documentation/
    README.md
    API.md
    ARCHITECTURE.md
    CHANGELOG.md
```

For the repository overview, see the [root README](../README.md).
