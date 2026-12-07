
"""Tests for the Flask web application."""

import pytest

from webapp.app import app


@pytest.fixture
def client():
    """Provide a Flask test client."""
    app.config.update(TESTING=True)

    with app.test_client() as test_client:
        yield test_client


@pytest.fixture
def valid_payload():
    """Return a valid QR generation request."""
    return {
        "data": "https://example.com",
        "error_correction": "M",
        "mode": "byte",
        "format": "png",
        "scale": 10,
        "quiet_zone": 4,
    }


def test_homepage_returns_success(client):
    """The homepage should load successfully."""
    response = client.get("/")

    assert response.status_code == 200
    assert b"QR" in response.data


def test_generate_png_success(client, valid_payload):
    """The API should generate a valid PNG response."""
    response = client.post(
        "/api/generate",
        json=valid_payload,
    )

    assert response.status_code == 200
    assert response.mimetype == "image/png"
    assert response.data.startswith(b"\x89PNG\r\n\x1a\n")

    assert response.headers["X-QR-Format"] == "png"
    assert response.headers["X-QR-Matrix-Size"]
    assert response.headers["X-QR-Output-Size"]


def test_generate_svg_success(client, valid_payload):
    """The API should generate a valid SVG response."""
    valid_payload["format"] = "svg"

    response = client.post(
        "/api/generate",
        json=valid_payload,
    )

    assert response.status_code == 200
    assert response.mimetype == "image/svg+xml"
    assert b"<svg" in response.data

    assert response.headers["X-QR-Format"] == "svg"


@pytest.mark.parametrize(
    "data",
    [
        "1234567890",
        "HELLO WORLD",
        "Hello, world!",
        "Café QR",
    ],
)
def test_generate_auto_mode_success(client, valid_payload, data):
    """The API should generate QR codes using automatic mode selection."""
    valid_payload["data"] = data
    valid_payload["mode"] = "auto"

    response = client.post(
        "/api/generate",
        json=valid_payload,
    )

    assert response.status_code == 200
    assert response.mimetype == "image/png"
    assert response.data.startswith(b"\x89PNG\r\n\x1a\n")


def test_generate_auto_mode_svg_success(client, valid_payload):
    """Automatic mode should also work with SVG output."""
    valid_payload["data"] = "HELLO WORLD"
    valid_payload["mode"] = "auto"
    valid_payload["format"] = "svg"

    response = client.post(
        "/api/generate",
        json=valid_payload,
    )

    assert response.status_code == 200
    assert response.mimetype == "image/svg+xml"
    assert b"<svg" in response.data


def test_generate_missing_data(client, valid_payload):
    """The API should reject requests without data."""
    valid_payload["data"] = ""

    response = client.post(
        "/api/generate",
        json=valid_payload,
    )

    assert response.status_code == 400
    assert response.is_json
    assert "error" in response.json


def test_generate_whitespace_data(client, valid_payload):
    """The API should reject whitespace-only input."""
    valid_payload["data"] = "   "

    response = client.post(
        "/api/generate",
        json=valid_payload,
    )

    assert response.status_code == 400
    assert "error" in response.json


def test_generate_invalid_error_correction(client, valid_payload):
    """The API should reject unsupported error correction levels."""
    valid_payload["error_correction"] = "X"

    response = client.post(
        "/api/generate",
        json=valid_payload,
    )

    assert response.status_code == 400
    assert "error" in response.json


def test_generate_invalid_mode(client, valid_payload):
    """The API should reject unsupported encoding modes."""
    valid_payload["mode"] = "invalid"

    response = client.post(
        "/api/generate",
        json=valid_payload,
    )

    assert response.status_code == 400
    assert "error" in response.json


def test_generate_invalid_format(client, valid_payload):
    """The API should reject unsupported output formats."""
    valid_payload["format"] = "jpg"

    response = client.post(
        "/api/generate",
        json=valid_payload,
    )

    assert response.status_code == 400
    assert "error" in response.json


def test_generate_invalid_scale(client, valid_payload):
    """The API should reject invalid image scales."""
    valid_payload["scale"] = 0

    response = client.post(
        "/api/generate",
        json=valid_payload,
    )

    assert response.status_code == 400
    assert "error" in response.json


def test_generate_invalid_quiet_zone(client, valid_payload):
    """The API should reject negative quiet zone values."""
    valid_payload["quiet_zone"] = -1

    response = client.post(
        "/api/generate",
        json=valid_payload,
    )

    assert response.status_code == 400
    assert "error" in response.json


def test_generate_rejects_non_json_request(client):
    """The API should reject requests that aren't JSON."""
    response = client.post(
        "/api/generate",
        data="data=hello",
        content_type="application/x-www-form-urlencoded",
    )

    assert response.status_code == 415
    assert response.is_json
    assert "error" in response.json


def test_generate_rejects_malformed_json(client):
    """The API should reject malformed JSON."""
    response = client.post(
        "/api/generate",
        data='{"data": ',
        content_type="application/json",
    )

    assert response.status_code == 400
    assert response.is_json
    assert "error" in response.json


def test_generate_rejects_non_object_json(client):
    """The API should reject JSON values that aren't objects."""
    response = client.post(
        "/api/generate",
        json=["hello"],
    )

    assert response.status_code == 400
    assert response.is_json
    assert "error" in response.json


def test_generate_rejects_invalid_scale_type(client, valid_payload):
    """The API should reject non-integer scale values."""
    valid_payload["scale"] = 2.5

    response = client.post(
        "/api/generate",
        json=valid_payload,
    )

    assert response.status_code == 400
    assert "error" in response.json


def test_generate_rejects_invalid_quiet_zone_type(client, valid_payload):
    """The API should reject non-integer quiet zone values."""
    valid_payload["quiet_zone"] = "four"

    response = client.post(
        "/api/generate",
        json=valid_payload,
    )

    assert response.status_code == 400
    assert "error" in response.json


def test_generate_rejects_boolean_scale(client, valid_payload):
    """The API should not accept booleans as integer scales."""
    valid_payload["scale"] = True

    response = client.post(
        "/api/generate",
        json=valid_payload,
    )

    assert response.status_code == 400
    assert "error" in response.json


@pytest.mark.parametrize(
    "invalid_data",
    [
        123,
        None,
        ["hello"],
        {"text": "hello"},
        True,
    ],
)
def test_generate_rejects_non_string_data(client, valid_payload, invalid_data):
    """The API should reject data that isn't a string."""
    valid_payload["data"] = invalid_data

    response = client.post("/api/generate", json=valid_payload)

    assert response.status_code == 400
    assert response.json["code"] == "invalid_data"


@pytest.mark.parametrize(
    ("field", "invalid_value", "expected_code"),
    [
        ("error_correction", 123, "invalid_error_correction"),
        ("error_correction", None, "invalid_error_correction"),
        ("error_correction", [], "invalid_error_correction"),
        ("mode", 123, "invalid_mode"),
        ("mode", None, "invalid_mode"),
        ("mode", [], "invalid_mode"),
        ("format", 123, "invalid_format"),
        ("format", None, "invalid_format"),
        ("format", [], "invalid_format"),
    ],
)
def test_generate_rejects_invalid_setting_types(
    client,
    valid_payload,
    field,
    invalid_value,
    expected_code,
):
    """The API should reject settings with unexpected data types."""
    valid_payload[field] = invalid_value

    response = client.post("/api/generate", json=valid_payload)

    assert response.status_code == 400
    assert response.is_json
    assert response.json["code"] == expected_code


def test_generate_rejects_oversized_input(client, valid_payload):
    """The API should reject data exceeding the generator's capacity."""
    valid_payload["data"] = "A" * 10000

    response = client.post("/api/generate", json=valid_payload)

    assert response.status_code == 400
    assert response.is_json
    assert response.json["code"] == "generation_failed"


def test_generate_accepts_minimum_scale_and_quiet_zone(client, valid_payload):
    """The API should accept the minimum valid rendering settings."""
    valid_payload["scale"] = 1
    valid_payload["quiet_zone"] = 0

    response = client.post("/api/generate", json=valid_payload)

    assert response.status_code == 200
    assert response.mimetype == "image/png"


@pytest.mark.parametrize(
    ("field", "value", "expected_code"),
    [
        ("scale", 51, "invalid_scale"),
        ("scale", 1000, "invalid_scale"),
        ("quiet_zone", 21, "invalid_quiet_zone"),
        ("quiet_zone", 1000, "invalid_quiet_zone"),
    ],
)
def test_generate_rejects_excessive_rendering_settings(
    client,
    valid_payload,
    field,
    value,
    expected_code,
):
    """The API should reject excessive rendering settings."""
    valid_payload[field] = value

    response = client.post("/api/generate", json=valid_payload)

    assert response.status_code == 400
    assert response.json["code"] == expected_code


def test_generate_rejects_oversized_request_body(client):
    """The API should reject request bodies exceeding 16 KB."""
    oversized_body = (
        b'{"data":"' + b"A" * 20000 + b'"}'
    )

    response = client.post(
        "/api/generate",
        data=oversized_body,
        content_type="application/json",
    )

    assert response.status_code == 413
    assert response.is_json
    assert response.json["code"] == "request_too_large"
    assert "error" in response.json