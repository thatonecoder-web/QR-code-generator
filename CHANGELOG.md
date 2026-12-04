# Changelog

All notable project changes are documented here.

## Unreleased — target v0.2.0

### Planned

- Add an interactive CLI workflow for entering data and selecting error correction, encoding mode, and output format.
- Add prompt validation, defaults, and graceful cancellation handling.
- Expand CLI tests and documentation for interactive use.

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
- Renderer and CLI tests with expanded regression coverage.

### Notes

- The package version is `0.1.9.5` in both project metadata and the public package API.
- Integration tests include an internal decoder that verifies generated matrices by decoding their payloads back to the original text. This is round-trip test coverage, not independent phone-camera validation.

## v0.1.8 — Complete QR Generation Pipeline

- Added QR version handling and capacity calculations.
- Added error-correction level support.
- Added data capacity validation, padding, and terminator handling.
- Added alignment pattern generation.
- Added version-specific matrix construction.
- Improved reserved-module tracking and validation.
- Added QR format-information areas.
- Implemented all 8 QR mask patterns.
- Added mask application and penalty scoring.
- Added automatic best-mask selection.
- Integrated data encoding, error correction, and codeword interleaving.
- Integrated matrix placement, format information, and masking.
- Implemented complete end-to-end QR symbol generation.
- Added a unified QR generation API.
- Added automatic QR version selection.
- Added configurable error-correction levels.
- Added internal QR-matrix decoding round-trip tests.
- Expanded regression and integration test coverage.
- Updated the basic generation example and project documentation.

## v0.1.3 — Error Correction

- Added GF(256) arithmetic.
- Implemented Reed-Solomon error correction.
- Added generator polynomial construction.
- Added error-correction codeword generation.
- Added data and error-correction codeword interleaving.
- Added tests against known Reed-Solomon results.
- Updated package version to `0.1.3`.

## v0.1.2 — QR Matrix & Data Placement

- Added QR matrix initialization and sizing logic.
- Added QR Version 1 matrix support (21×21).
- Added reserved-module tracking.
- Added finder pattern generation.
- Added timing pattern generation.
- Implemented data-bit placement into the QR matrix.
- Added automatic placement direction and zigzag traversal.
- Added matrix validation for occupied and reserved modules.
- Added unit tests for finder patterns, timing patterns, and data placement.
- Updated the basic example to display the generated QR matrix.
- Updated package version to `0.1.2`.
- Updated project documentation for QR matrix construction.

## v0.1.1 — Basic QR Data Encoding

- Implemented QR Code byte-mode encoding.
- Added the byte-mode indicator to encoded data.
- Added character count encoding.
- Added conversion of input bytes into QR-compatible bitstreams.
- Updated encoder tests for QR-specific bitstream output.
- Updated the basic example to display the encoded bitstream and bit length.
- Updated package version to `0.1.1`.
- Updated project metadata and documentation for the encoding layer.

## v0.1.0 — Project Foundation

- Created the initial QR-generator repository structure.
- Added Python package configuration using `pyproject.toml`.
- Created the `qr_generator` package with version tracking.
- Added basic text-to-byte encoding in `encoder.py`.
- Implemented the initial `QRMatrix` class with configurable matrix sizing and get/set operations.
- Added initial unit tests for encoding and matrix functionality.
- Added the basic example script.
- Added `.gitignore` and development dependencies.
- Added README documentation.
- Added the MIT License.
