# Project Architecture

QR-generator is organized into three main application components:

1. The Python QR-generation package
2. The Flask web application
3. The browser frontend

The command-line interface is part of the Python package and provides a separate entry point into the generator.

## High-level architecture

```text
                 User
                  |
         +--------+--------+
         |                 |
        CLI             Browser
         |                 |
         |              Frontend
         |           HTML / CSS / JS
         |                 |
         |              HTTP JSON
         |                 |
         |               Flask
         |              Web API
         |                 |
         +--------+--------+
                  |
             QR Generator
                  |
         +--------+--------+
         |                 |
       Encoding       QR Matrix
         |                 |
  Error Correction     Placement
         |                 |
         +--------+--------+
                  |
                Masking
                  |
               Renderer
                  |
             PNG / SVG
```

## 1. Generator

Location: `generator/src/qr_generator/`

The generator contains the core QR-generation implementation.

Its responsibilities include:

- Input validation and encoding-mode selection
- QR version selection
- Data and error-correction codeword generation
- Reed-Solomon error-correction calculations
- Codeword interleaving
- Matrix construction
- Finder, timing, and alignment patterns
- Format information
- Data placement
- Mask generation and scoring
- PNG, SVG, and terminal rendering

The generator is designed to work independently of Flask and the browser frontend.

### Encoding modes

The generator supports numeric, alphanumeric, and byte encoding. Its automatic mode selector chooses one mode for the complete input:

- Numeric for non-empty ASCII digit strings
- Alphanumeric when all characters are in the QR alphanumeric character set
- Byte for other input

Automatic selection is a single-mode decision. It does not currently implement mixed-mode segmentation.

## 2. Command-line interface

Location: `generator/src/qr_generator/cli.py`

The CLI provides direct generation through command-line arguments and a guided interactive workflow.

It uses the generator package rather than implementing QR-generation logic separately.

The CLI currently exposes numeric, alphanumeric, and byte mode choices. Automatic mode selection is available through the Python generator API and the web application, but is not currently a CLI mode option.

## 3. Web application

Location: `webapp/`

The Flask application connects the browser frontend to the Python generator.

Its responsibilities include:

- Serving the frontend homepage
- Receiving JSON requests
- Validating request data
- Enforcing request-size limits
- Calling the generator
- Passing encoding and rendering options
- Returning PNG or SVG image responses
- Returning standardized JSON errors

The primary generation endpoint is `POST /api/generate`.

The API accepts automatic encoding-mode selection and passes the selected mode through the generator pipeline.

## 4. Frontend

Location: `frontend/`

The frontend uses standard web technologies:

- HTML for page structure
- CSS for presentation
- JavaScript for user interaction and API communication

The frontend sends generation settings to Flask and handles the returned image and download workflow.

The frontend exposes automatic encoding-mode selection as an available option. It does not implement QR encoding or error correction itself.

## 5. Tests

Generator tests are located in `generator/tests/`.

Web application tests are located in `webapp/tests/`.

The repository's pytest configuration includes both locations. Run the complete suite from the repository root:

```bash
python -m pytest -q
```

The v0.2.2 development checkpoint was verified with 315 passing tests.

## Dependency direction

The intended dependency direction is:

```text
Frontend -> Flask API -> QR Generator
CLI -----------------> QR Generator
```

The QR generator should not depend on Flask or frontend code.

## Design goals

- Keep core generation logic independent.
- Validate external API input.
- Avoid duplicated QR-generation implementations.
- Keep frontend code separate from backend code.
- Maintain test coverage across components.
- Make future features possible without restructuring the entire project.
- Keep documented capabilities consistent with the actual interfaces.
