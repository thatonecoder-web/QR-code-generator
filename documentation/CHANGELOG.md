# Changelog

All notable changes to QR-generator are documented here.

Development milestones and package metadata versions are tracked separately. The package metadata version remains `0.1.9.5` until a formal package release is prepared.

## v0.2.2 — Automatic Encoding Mode and Frontend Completion

### Added

- Automatic encoding-mode selection through the Python generator API.
- Automatic encoding-mode selection through the web API.
- Automatic mode selection in the browser interface.
- Selection of numeric mode for non-empty ASCII digit input.
- Selection of alphanumeric mode when the complete input is supported by the QR alphanumeric character set.
- Fallback to byte mode for other input.

### Updated

- Completed the v0.2.2 browser frontend implementation and integration with the Flask API.
- Updated the generator and frontend workflow to expose automatic encoding selection.
- Expanded and verified the project test suite.

### Notes

- Automatic mode selection chooses one encoding mode for the entire payload; mixed-mode segmentation is not implemented.
- The CLI continues to expose numeric, alphanumeric, and byte modes. Automatic mode selection is available through the Python API and web application.
- The v0.2.2 development checkpoint was verified with 315 passing tests.
- The Python package metadata version remains `0.1.9.5`.

## v0.2.1 — API Hardening

### Added

- Standardized JSON API error responses with machine-readable error codes.
- A 16 KB request-body size limit.
- Dedicated handling for oversized requests.
- Strict validation of API input types and rendering settings.
- Rendering scale limits of 1–50.
- Quiet-zone limits of 0–20.
- Expanded Flask API regression tests.
- Combined pytest discovery for generator and web application tests.
- An optional Flask dependency group in project metadata.

### Fixed

- Reject invalid JSON request structures.
- Reject non-string and empty input data.
- Reject invalid rendering settings and incorrect data types.
- Return HTTP 413 for oversized request bodies.
- Return HTTP 415 for unsupported request content types.

### Notes

- The Flask application and browser frontend are integrated.
- The Python package metadata version remains `0.1.9.5`.

## v0.2.0 — Web Integration and Interactive CLI

### Added

- Flask web application.
- Browser-based frontend.
- Frontend-to-backend API integration.
- PNG and SVG downloads through the web interface.
- Interactive CLI workflow.
- Guided selection of error-correction level, encoding mode, and output format.
- Configurable output filename, image scale, and quiet-zone width in interactive mode.
- Frontend generation history and restore functionality.

### Fixed

- Improved frontend request handling and error feedback.
- Preserved input payloads in interactive CLI mode.
- Added validation for interactive settings and output paths.

## v0.1.9.5 — CLI and Terminal Output

### Added

- PNG rendering using Python's standard library.
- SVG rendering.
- Terminal QR rendering using block characters.
- Configurable rendering scale and quiet-zone dimensions.
- PNG and SVG file-export functions.
- Public package exports for QRMatrix, QR generation, and rendering functions.
- Command-line interface available through the `qr-generator` command.
- CLI options for input data, output path, error-correction level, encoding mode, scale, and quiet-zone width.
- Terminal-only QR preview through the `--terminal` option.
- Combined terminal preview and PNG/SVG file export.
- Validation for incomplete matrices, invalid rendering parameters, and invalid CLI arguments.
- Renderer and CLI regression tests.

### Notes

- Integration tests include an internal decoder that verifies generated matrices by decoding their payloads back to the original text.
- This round-trip testing is not a replacement for independent QR-scanner validation.

## v0.1.8 — Complete QR Generation Pipeline

- Added QR version handling and capacity calculations.
- Added error-correction level support.
- Added data capacity validation, padding, and terminator handling.
- Added alignment pattern generation.
- Added version-specific matrix construction.
- Improved reserved-module tracking and validation.
- Added QR format-information areas.
- Implemented all eight QR mask patterns.
- Added mask application and penalty scoring.
- Added automatic best-mask selection.
- Integrated data encoding, error correction, and codeword interleaving.
- Integrated matrix placement, format information, and masking.
- Implemented end-to-end QR symbol generation.
- Added a unified QR generation API.
- Added automatic QR version selection.
- Added internal QR-matrix decoding round-trip tests.

## v0.1.3 — Error Correction

- Added GF(256) arithmetic.
- Implemented Reed-Solomon error correction.
- Added generator polynomial construction.
- Added error-correction codeword generation.
- Added data and error-correction codeword interleaving.
- Added tests against known Reed-Solomon results.

## v0.1.2 — QR Matrix and Data Placement

- Added QR matrix initialization and sizing logic.
- Added QR Version 1 matrix support.
- Added reserved-module tracking.
- Added finder pattern generation.
- Added timing pattern generation.
- Implemented data-bit placement into the QR matrix.
- Added automatic placement direction and zigzag traversal.
- Added matrix validation for occupied and reserved modules.

## v0.1.1 — Basic QR Data Encoding

- Implemented QR Code byte-mode encoding.
- Added the byte-mode indicator to encoded data.
- Added character count encoding.
- Added conversion of input bytes into QR-compatible bitstreams.

## v0.1.0 — Project Foundation

- Created the initial QR-generator repository structure.
- Added Python package configuration using `pyproject.toml`.
- Created the `qr_generator` package with version tracking.
- Added basic text-to-byte encoding.
- Implemented the initial `QRMatrix` class.
- Added initial unit tests.
- Added the basic example script.
- Added `.gitignore` and development dependencies.
- Added the MIT License.
