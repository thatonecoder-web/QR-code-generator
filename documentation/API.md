# Web API Reference

The QR-generator web application exposes a Flask API for generating QR codes.

## Base URL

When running locally:

```text
http://127.0.0.1:5000
```

## Endpoints

### GET /

Serves the browser-based frontend.

**Successful response:** HTML page.

### POST /api/generate

Generates a QR code from a JSON request and returns the resulting image.

**Content-Type:** `application/json`

#### Request body

```json
{
  "data": "https://example.com",
  "error_correction": "M",
  "mode": "auto",
  "format": "png",
  "scale": 10,
  "quiet_zone": 4
}
```

#### Parameters

| Parameter | Type | Default | Description |
| --- | --- | --- | --- |
| `data` | String | Required | Non-empty text or URL to encode |
| `error_correction` | String | `M` | Error-correction level |
| `mode` | String | `byte` | Encoding mode |
| `format` | String | `png` | Output image format |
| `scale` | Integer | `10` | Pixels per QR module |
| `quiet_zone` | Integer | `4` | Quiet-zone width in modules |

#### Accepted values

Error correction: `L`, `M`, `Q`, `H`.

Encoding mode: `auto`, `numeric`, `alphanumeric`, `byte`.

Output format: `png`, `svg`.

Rendering settings:

| Setting | Minimum | Maximum |
| --- | ---: | ---: |
| Scale | 1 | 50 |
| Quiet zone | 0 | 20 |

The request body is limited to 16 KB.

#### Encoding-mode behaviour

The `auto` option selects one encoding mode for the complete input:

- Numeric mode is selected for non-empty strings containing only ASCII digits.
- Alphanumeric mode is selected when every character belongs to the QR alphanumeric character set: `0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ $%*+-./:`.
- Byte mode is selected for all other inputs.

Automatic selection does not currently split a payload into multiple encoding segments. If no mode is supplied, the API defaults to `byte`.

#### Successful response

The endpoint returns the generated image directly.

PNG responses use:

```text
Content-Type: image/png
Content-Disposition: attachment; filename="qrcode.png"
```

SVG responses use:

```text
Content-Type: image/svg+xml
Content-Disposition: attachment; filename="qrcode.svg"
```

The response also includes:

| Header | Description |
| --- | --- |
| `X-QR-Matrix-Size` | Width of the QR matrix in modules |
| `X-QR-Output-Size` | Rendered output width in pixels |
| `X-QR-Format` | Selected output format |

#### Error responses

Errors are returned as JSON:

```json
{
  "error": "Enter some text or a URL.",
  "code": "invalid_data"
}
```

| HTTP status | Error code | Meaning |
| --- | --- | --- |
| 400 | `invalid_request` | Invalid JSON or request structure |
| 400 | `invalid_data` | Missing, invalid, or empty input |
| 400 | `invalid_error_correction` | Unsupported error-correction level |
| 400 | `invalid_mode` | Unsupported encoding mode |
| 400 | `invalid_format` | Unsupported output format |
| 400 | `invalid_scale` | Scale outside the accepted range |
| 400 | `invalid_quiet_zone` | Quiet zone outside the accepted range |
| 400 | `generation_failed` | QR generation failed |
| 413 | `request_too_large` | Request body exceeds 16 KB |
| 415 | `unsupported_media_type` | Request is not JSON |

## Example requests

### PNG generation

```bash
curl -X POST http://127.0.0.1:5000/api/generate \
  -H "Content-Type: application/json" \
  -d "{\"data\":\"Hello, QR-generator!\",\"format\":\"png\"}" \
  --output qrcode.png
```

### SVG generation with automatic mode selection

```bash
curl -X POST http://127.0.0.1:5000/api/generate \
  -H "Content-Type: application/json" \
  -d "{\"data\":\"https://example.com\",\"mode\":\"auto\",\"format\":\"svg\"}" \
  --output qrcode.svg
```

## Validation and limits

The API validates incoming requests before calling the QR generator:

- Requests must use JSON.
- The JSON body must be an object.
- Input data must be a non-empty string.
- Encoding mode must be one of the supported values.
- Error-correction level must be one of `L`, `M`, `Q`, or `H`.
- Output format must be `png` or `svg`.
- Scale must be an integer from 1 through 50.
- Quiet zone must be an integer from 0 through 20.
- The request body cannot exceed 16 KB.

Invalid values are rejected with structured JSON errors.

## Implementation and tests

The endpoint is implemented in `webapp/app.py`.

Its tests are located in `webapp/tests/test_app.py`.
