"""Flask application for the QR-code-generator web interface."""

from pathlib import Path

from flask import Flask, Response, jsonify, render_template, request

from qr_generator import generate, render_png, render_svg

from werkzeug.exceptions import RequestEntityTooLarge


ROOT = Path(__file__).resolve().parent.parent
FRONTEND_DIR = ROOT / "frontend"

app = Flask(
    __name__,
    template_folder=str(FRONTEND_DIR),
    static_folder=str(FRONTEND_DIR / "assets"),
    static_url_path="/assets",
)

# Limit incoming request bodies to 16 KB.
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024


def api_error(message: str, code: str, status: int):
    """Return a standardized JSON API error response."""
    return jsonify({
        "error": message,
        "code": code,
    }), status

@app.errorhandler(RequestEntityTooLarge)
def handle_request_too_large(error):
    """Return a standardized response for oversized requests."""
    return api_error(
        "Request body exceeds the 16 KB size limit.",
        "request_too_large",
        413,
    )


@app.get("/")
def index():
    """Serve the frontend homepage."""
    return render_template("index.html")


@app.post("/api/generate")
def generate_qr():
    """Generate a QR code and return it as an image."""

    # Validate the request content type.
    if not request.is_json:
        return api_error(
            "Request must use JSON.",
            "unsupported_media_type",
            415,
        )

    # Parse the JSON request body.
    payload = request.get_json(silent=True)

    if not isinstance(payload, dict):
        return api_error(
            "Invalid JSON request body.",
            "invalid_request",
            400,
        )

    data = payload.get("data")
    error_correction = payload.get("error_correction", "M")
    mode = payload.get("mode", "byte")
    output_format = payload.get("format", "png")
    scale = payload.get("scale", 10)
    quiet_zone = payload.get("quiet_zone", 4)

    # Validate input text.
    if not isinstance(data, str) or not data.strip():
        return api_error(
            "Enter some text or a URL.",
            "invalid_data",
            400,
        )

    # Validate error correction level.
    if (
        not isinstance(error_correction, str)
        or error_correction not in {"L", "M", "Q", "H"}
    ):
        return api_error(
            "Invalid error correction level.",
            "invalid_error_correction",
            400,
        )

    # Validate encoding mode.
    if (
        not isinstance(mode, str)
        or mode not in {"numeric", "alphanumeric", "byte"}
    ):
        return api_error(
            "Invalid encoding mode.",
            "invalid_mode",
            400,
        )

    # Validate output format.
    if (
        not isinstance(output_format, str)
        or output_format not in {"png", "svg"}
    ):
        return api_error(
            "Invalid output format.",
            "invalid_format",
            400,
        )

    # Validate image scale.
    if type(scale) is not int or not 1 <= scale <= 50:
        return api_error(
            "Scale must be an integer between 1 and 50.",
            "invalid_scale",
            400,
        )

    # Validate quiet zone.

    # Validate quiet zone.
    if type(quiet_zone) is not int or not 0 <= quiet_zone <= 20:
        return api_error(
            "Quiet zone must be an integer between 0 and 20.",
            "invalid_quiet_zone",
            400,
        )


    try:
        matrix = generate(
            data,
            error_correction=error_correction,
            mode=mode,
        )

        if output_format == "png":
            image_data = render_png(
                matrix,
                scale=scale,
                quiet_zone=quiet_zone,
            )
            mimetype = "image/png"
            filename = "qrcode.png"
        else:
            image_data = render_svg(
                matrix,
                scale=scale,
                quiet_zone=quiet_zone,
            )
            mimetype = "image/svg+xml"
            filename = "qrcode.svg"

        output_size = (matrix.size + quiet_zone * 2) * scale

        response = Response(
            image_data,
            mimetype=mimetype,
        )

        response.headers["Content-Disposition"] = (
            f'attachment; filename="{filename}"'
        )
        response.headers["X-QR-Matrix-Size"] = str(matrix.size)
        response.headers["X-QR-Output-Size"] = str(output_size)
        response.headers["X-QR-Format"] = output_format

        return response

    except (TypeError, ValueError) as error:
        return api_error(
            str(error),
            "generation_failed",
            400,
        )


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
