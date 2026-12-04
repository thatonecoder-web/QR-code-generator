
import pytest
from pathlib import Path
from types import SimpleNamespace

import qr_generator.cli as cli


def test_png_generation(monkeypatch, tmp_path, capsys):
    matrix = SimpleNamespace(size=21)
    output = tmp_path / "test.png"
    calls = {}

    def mock_generate(data, error_correction, mode):
        calls["generate"] = (data, error_correction, mode)
        return matrix

    def mock_save_png(matrix_arg, path, scale, quiet_zone):
        calls["save"] = (matrix_arg, path, scale, quiet_zone)

    monkeypatch.setattr(cli, "generate", mock_generate)
    monkeypatch.setattr(cli, "save_png", mock_save_png)
    monkeypatch.setattr(
        "sys.argv",
        ["qr-generator", "Hello", "-o", str(output)],
    )

    result = cli.main()

    assert result == 0
    assert calls["generate"] == ("Hello", "M", "byte")
    assert calls["save"] == (matrix, output, 10, 4)
    assert "generated successfully" in capsys.readouterr().out


def test_svg_generation(monkeypatch, tmp_path):
    matrix = SimpleNamespace(size=25)
    output = tmp_path / "test.svg"
    calls = {}

    monkeypatch.setattr(
        cli,
        "generate",
        lambda data, error_correction, mode: matrix,
    )

    def mock_save_svg(matrix_arg, path, scale, quiet_zone):
        calls["save"] = (matrix_arg, path, scale, quiet_zone)

    monkeypatch.setattr(cli, "save_svg", mock_save_svg)
    monkeypatch.setattr(
        "sys.argv",
        ["qr-generator", "https://example.com", "-o", str(output)],
    )

    result = cli.main()

    assert result == 0
    assert calls["save"] == (matrix, output, 10, 4)


def test_custom_options(monkeypatch, tmp_path):
    matrix = SimpleNamespace(size=21)
    output = tmp_path / "custom.png"
    calls = {}

    def mock_generate(data, error_correction, mode):
        calls["generate"] = (data, error_correction, mode)
        return matrix

    def mock_save_png(matrix_arg, path, scale, quiet_zone):
        calls["save"] = (scale, quiet_zone)

    monkeypatch.setattr(cli, "generate", mock_generate)
    monkeypatch.setattr(cli, "save_png", mock_save_png)
    monkeypatch.setattr(
        "sys.argv",
        [
            "qr-generator",
            "123456789",
            "-e", "H",
            "-m", "numeric",
            "-s", "15",
            "-q", "5",
            "-o", str(output),
        ],
    )

    result = cli.main()

    assert result == 0
    assert calls["generate"] == ("123456789", "H", "numeric")
    assert calls["save"] == (15, 5)


def test_terminal_only_generation(monkeypatch, capsys):
    matrix = SimpleNamespace(size=21)
    calls = {}

    monkeypatch.setattr(
        cli,
        "generate",
        lambda data, error_correction, mode: matrix,
    )

    def mock_render_terminal(matrix_arg, quiet_zone):
        calls["render"] = (matrix_arg, quiet_zone)
        return "MOCK QR CODE"

    def mock_save_png(*args, **kwargs):
        pytest.fail("Terminal-only mode should not save a PNG")

    def mock_save_svg(*args, **kwargs):
        pytest.fail("Terminal-only mode should not save an SVG")

    monkeypatch.setattr(cli, "render_terminal", mock_render_terminal)
    monkeypatch.setattr(cli, "save_png", mock_save_png)
    monkeypatch.setattr(cli, "save_svg", mock_save_svg)
    monkeypatch.setattr(
        "sys.argv",
        ["qr-generator", "Hello", "--terminal"],
    )

    result = cli.main()

    captured = capsys.readouterr()

    assert result == 0
    assert calls["render"] == (matrix, 4)
    assert "MOCK QR CODE" in captured.out
    assert "Output:" not in captured.out


def test_terminal_and_png_generation(monkeypatch, tmp_path, capsys):
    matrix = SimpleNamespace(size=21)
    output = tmp_path / "hello.png"
    calls = {}

    monkeypatch.setattr(
        cli,
        "generate",
        lambda data, error_correction, mode: matrix,
    )

    monkeypatch.setattr(
        cli,
        "render_terminal",
        lambda matrix_arg, quiet_zone: "MOCK QR CODE",
    )

    def mock_save_png(matrix_arg, path, scale, quiet_zone):
        calls["save"] = (matrix_arg, path, scale, quiet_zone)

    monkeypatch.setattr(cli, "save_png", mock_save_png)
    monkeypatch.setattr(
        "sys.argv",
        [
            "qr-generator",
            "Hello",
            "--terminal",
            "-o",
            str(output),
        ],
    )

    result = cli.main()

    captured = capsys.readouterr()

    assert result == 0
    assert calls["save"] == (matrix, output, 10, 4)
    assert "MOCK QR CODE" in captured.out
    assert str(output) in captured.out


def test_terminal_custom_quiet_zone(monkeypatch, capsys):
    matrix = SimpleNamespace(size=21)
    calls = {}

    monkeypatch.setattr(
        cli,
        "generate",
        lambda data, error_correction, mode: matrix,
    )

    def mock_render_terminal(matrix_arg, quiet_zone):
        calls["render"] = quiet_zone
        return "MOCK QR CODE"

    monkeypatch.setattr(cli, "render_terminal", mock_render_terminal)
    monkeypatch.setattr(
        "sys.argv",
        ["qr-generator", "Hello", "--terminal", "-q", "6"],
    )

    result = cli.main()

    assert result == 0
    assert calls["render"] == 6
    assert "MOCK QR CODE" in capsys.readouterr().out


def test_terminal_invalid_output_extension(monkeypatch):
    monkeypatch.setattr(
        "sys.argv",
        [
            "qr-generator",
            "Hello",
            "--terminal",
            "-o",
            "test.txt",
        ],
    )

    with pytest.raises(SystemExit) as exc:
        cli.main()

    assert exc.value.code == 2


def test_invalid_output_extension(monkeypatch):
    monkeypatch.setattr(
        "sys.argv",
        ["qr-generator", "Hello", "-o", "test.txt"],
    )

    with pytest.raises(SystemExit) as exc:
        cli.main()

    assert exc.value.code == 2


def test_missing_data(monkeypatch):
    monkeypatch.setattr(
        "sys.argv",
        ["qr-generator"],
    )

    with pytest.raises(SystemExit) as exc:
        cli.main()

    assert exc.value.code == 2


def test_generation_error(monkeypatch, tmp_path, capsys):
    output = tmp_path / "error.png"

    def mock_generate(data, error_correction, mode):  # type: ignore
        raise ValueError("Invalid QR data")

    monkeypatch.setattr(cli, "generate", mock_generate)
    monkeypatch.setattr(
        "sys.argv",
        ["qr-generator", "Hello", "-o", str(output)],
    )

    result = cli.main()

    assert result == 1
    assert "Invalid QR data" in capsys.readouterr().err  # type: ignore


@pytest.mark.parametrize(
    ("option", "value", "message"),
    [
        ("-s", "0", "scale must be greater than 0"),
        ("-s", "-5", "scale must be greater than 0"),
        ("-q", "-1", "quiet zone cannot be negative"),
    ],
)
def test_invalid_numeric_options(monkeypatch, option, value, message):
    monkeypatch.setattr(
        "sys.argv",
        ["qr-generator", "Hello", option, value],
    )

    with pytest.raises(SystemExit) as exc:
        cli.main()

    assert exc.value.code == 2


@pytest.mark.parametrize("data", ["", "   ", "\t"])
def test_empty_or_whitespace_data(monkeypatch, data):
    monkeypatch.setattr(
        "sys.argv",
        ["qr-generator", data],
    )

    with pytest.raises(SystemExit) as exc:
        cli.main()

    assert exc.value.code == 2


def test_nonexistent_output_directory(monkeypatch):
    monkeypatch.setattr(
        "sys.argv",
        ["qr-generator", "Hello", "-o", "missing/test.png"],
    )

    with pytest.raises(SystemExit) as exc:
        cli.main()

    assert exc.value.code == 2


def test_output_path_is_directory(monkeypatch, tmp_path):
    directory = tmp_path / "folder"
    directory.mkdir()

    monkeypatch.setattr(
        "sys.argv",
        ["qr-generator", "Hello", "-o", str(directory)],
    )

    with pytest.raises(SystemExit) as exc:
        cli.main()

    assert exc.value.code == 2


def test_unexpected_error(monkeypatch, tmp_path, capsys):
    output = tmp_path / "error.png"

    def mock_generate(data, error_correction, mode):
        raise RuntimeError("Something unexpected happened")

    monkeypatch.setattr(cli, "generate", mock_generate)
    monkeypatch.setattr(
        "sys.argv",
        ["qr-generator", "Hello", "-o", str(output)],
    )

    result = cli.main()

    captured = capsys.readouterr()

    assert result == 1
    assert "Unexpected error:" in captured.err
    assert "Something unexpected happened" in captured.err


def test_output_write_error(monkeypatch, tmp_path, capsys):
    matrix = SimpleNamespace(size=21)
    output = tmp_path / "error.png"

    monkeypatch.setattr(
        cli,
        "generate",
        lambda data, error_correction, mode: matrix,
    )

    def mock_save_png(matrix_arg, path, scale, quiet_zone):
        raise PermissionError("Permission denied")

    monkeypatch.setattr(cli, "save_png", mock_save_png)
    monkeypatch.setattr(
        "sys.argv",
        ["qr-generator", "Hello", "-o", str(output)],
    )

    result = cli.main()

    captured = capsys.readouterr()

    assert result == 1
    assert "Permission denied" in captured.err