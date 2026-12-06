# Project Architecture

QR-generator is organized into three main application components:

1. The Python QR-generation package
2. The Flask web application
3. The browser frontend

Each component has a separate responsibility.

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

- Input encoding
- QR version selection
- Error-correction calculations
- Codeword generation and interleaving
- Matrix construction
- Finder, timing, and alignment patterns
- Format information
- Data placement
- Mask generation and scoring
- PNG, SVG, and terminal rendering

The generator is designed to work independently of Flask and the browser frontend.

## 2. Command-line interface

Location: `generator/src/qr_generator/cli.py`

The CLI provides direct generation through command-line arguments and a guided interactive workflow.

It uses the generator package rather than implementing QR-generation logic separately.

## 3. Web application

Location: `webapp/`

The Flask application connects the browser frontend to the Python generator.

Its responsibilities include:

- Serving the frontend homepage
- Receiving JSON requests
- Validating request data
- Enforcing request-size limits
- Calling the generator
- Rendering the requested image format
- Returning image responses
- Returning standardized JSON errors

The primary generation endpoint is `POST /api/generate`.

## 4. Frontend

Location: `frontend/`

The frontend uses standard web technologies:

- HTML for page structure
- CSS for presentation
- JavaScript for user interaction and API communication

The frontend sends generation settings to Flask and handles the returned image.

The frontend does not implement QR encoding or error correction itself.

## 5. Tests

Generator tests are located in `generator/tests/`.

Web application tests are located in `webapp/tests/`.

The repository's pytest configuration includes both locations. Run the complete suite from the repository root:

```bash
python -m pytest
```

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
