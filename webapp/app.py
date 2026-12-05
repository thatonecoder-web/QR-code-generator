"""Flask application for the QR-code-generator web interface."""

from pathlib import Path

from flask import Flask, Response, jsonify, render_template, request

from qr_generator import generate, render_png, render_svg


ROOT = Path(__file__).resolve().parent.parent
FRONTEND_DIR = ROOT / "frontend"

app = Flask(
    __name__,
    template_folder=str(FRONTEND_DIR),
    static_folder=str(FRONTEND_DIR / "assets"),
    static_url_path="/assets",
)


@app.get("/")
def index():
    """Serve the frontend homepage."""
    return render_template("index.html")


@app.post("/api/generate")
def generate_qr():
    """Generate a QR code and return it as an image."""
    if not request.is_json:
        return jsonify({"error": "Request must use JSON."}), 415

    payload = request.get_json(silent=True)

    if not isinstance(payload, dict):
        return jsonify({"error": "Invalid JSON request body."}), 400

    data = payload.get("data")
    error_correction = payload.get("error_correction", "M")
    mode = payload.get("mode", "byte")
    output_format = payload.get("format", "png")
    scale = payload.get("scale", 10)
    quiet_zone = payload.get("quiet_zone", 4)

    # Validate the input text.
    if not isinstance(data, str) or not data.strip():
        return jsonify({"error": "Enter some text or a URL."}), 400

    # Validate generation settings.
    if error_correction not in {"L", "M", "Q", "H"}:
        return jsonify({"error": "Invalid error correction level."}), 400

    if mode not in {"numeric", "alphanumeric", "byte"}:
        return jsonify({"error": "Invalid encoding mode."}), 400

    if output_format not in {"png", "svg"}:
        return jsonify({"error": "Invalid output format."}), 400

    if type(scale) is not int or scale < 1:
        return jsonify({"error": "Scale must be a positive integer."}), 400

    if type(quiet_zone) is not int or quiet_zone < 0:
        return jsonify({"error": "Quiet zone must be a non-negative integer."}), 400

    try:
        # Use the existing QR-generation engine.
        matrix = generate(
            data,
            error_correction=error_correction,
            mode=mode,
        )

        # Render using the existing rendering functions.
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
        return jsonify({"error": str(error)}), 400


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
