# Frontend

The browser-based interface for QR-generator.

The frontend communicates with the Flask backend to generate QR codes and download the resulting images. It provides controls for input data, error correction, encoding mode, output format, and rendering settings.

## Technologies

- HTML
- CSS
- JavaScript

No frontend build system or framework is currently required.

## Structure

```text
frontend/
├── index.html
└── assets/
    ├── css/
    │   └── styles.css
    ├── js/
    │   └── app.js
    └── images/
```

| File or directory | Purpose |
| --- | --- |
| `index.html` | Main application page |
| `assets/css/styles.css` | Application styling |
| `assets/js/app.js` | Browser-side application logic |
| `assets/images/` | Frontend images and icons |

## Backend integration

The frontend sends generation requests to the Flask endpoint:

`POST /api/generate`

The JSON request supports:

- Text or URL input
- Error-correction selection
- Encoding-mode selection, including automatic mode
- PNG or SVG output
- Image scale
- Quiet-zone width

The backend validates the request, invokes the Python QR generator, and returns the generated image.

See the [API Reference](../documentation/API.md) for request parameters, response headers, validation rules, and error codes.

## Encoding modes

The frontend can request one of four modes:

| Mode | Behaviour |
| --- | --- |
| `numeric` | Numeric encoding |
| `alphanumeric` | QR alphanumeric encoding |
| `byte` | Byte encoding |
| `auto` | Let the generator select one mode for the complete input |

Automatic selection chooses numeric mode for non-empty ASCII digit strings, alphanumeric mode when all characters are supported by the QR alphanumeric character set, and byte mode otherwise.

Automatic mode selection is not mixed-mode segmentation. The generator selects one mode for the entire payload.

## Running the frontend

The frontend is served by Flask. From the repository root:

```bash
python -m pip install -e ".[web,dev]"
python -m flask --app webapp.app run --debug
```

Open:

```text
http://127.0.0.1:5000
```

Opening `index.html` directly from the filesystem is not the intended workflow because API requests require the Flask backend.

## Development notes

- Keep browser interaction code in `assets/js/app.js`.
- Keep presentation rules in `assets/css/styles.css`.
- Keep page structure in `index.html`.
- Send QR-generation requests to the Flask API.
- Do not duplicate QR-generation algorithms in JavaScript.
- Keep request and response handling consistent with the API reference.
- Test frontend changes against the running backend.
