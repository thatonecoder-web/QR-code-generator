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


def test_generation_error(monkeypatch, tmp_path, capsys):
    output = tmp_path / "error.png"

    def mock_generate(data, error_correction, mode):
        raise ValueError("Invalid QR data")

    monkeypatch.setattr(cli, "generate", mock_generate)
    monkeypatch.setattr(
        "sys.argv",
        ["qr-generator", "Hello", "-o", str(output)],
    )

    result = cli.main()

    assert result == 1
    assert "Invalid QR data" in capsys.readouterr().err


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


# INTERACTIVE CLI TESTS


def test_interactive_png_generation(monkeypatch, capsys):
    matrix = SimpleNamespace(size=21)
    calls = {}

    responses = iter([
        "Hello interactive CLI",
        "H",
        "1",
        "1",
        "interactive.png",
        "12",
        "5",
    ])

    monkeypatch.setattr(
        "builtins.input",
        lambda prompt: next(responses),
    )

    monkeypatch.setattr(
        cli,
        "generate",
        lambda data, error_correction, mode: (
            calls.update(
                generate=(data, error_correction, mode)
            ) or matrix
        ),
    )

    def mock_save_png(matrix_arg, path, scale, quiet_zone):
        calls["save"] = (matrix_arg, path, scale, quiet_zone)

    monkeypatch.setattr(cli, "save_png", mock_save_png)
    monkeypatch.setattr("sys.argv", ["qr-generator"])

    result = cli.main()

    assert result == 0
    assert calls["generate"] == (
        "Hello interactive CLI",
        "H",
        "numeric",
    )
    assert calls["save"] == (
        matrix,
        Path("interactive.png"),
        12,
        5,
    )
    assert "generated successfully" in capsys.readouterr().out


def test_interactive_svg_generation(monkeypatch):
    matrix = SimpleNamespace(size=25)
    calls = {}

    responses = iter([
        "https://example.com",
        "M",
        "2",
        "2",
        "",
        "",
        "",
    ])

    monkeypatch.setattr(
        "builtins.input",
        lambda prompt: next(responses),
    )

    monkeypatch.setattr(
        cli,
        "generate",
        lambda data, error_correction, mode: matrix,
    )

    def mock_save_svg(matrix_arg, path, scale, quiet_zone):
        calls["save"] = (matrix_arg, path, scale, quiet_zone)

    monkeypatch.setattr(cli, "save_svg", mock_save_svg)
    monkeypatch.setattr("sys.argv", ["qr-generator", "--interactive"])

    result = cli.main()

    assert result == 0
    assert calls["save"] == (
        matrix,
        Path("qrcode.svg"),
        10,
        4,
    )


def test_interactive_terminal_generation(monkeypatch, capsys):
    matrix = SimpleNamespace(size=21)
    calls = {}

    responses = iter([
        "Terminal test",
        "Q",
        "3",
        "3",
        "6",
    ])

    monkeypatch.setattr(
        "builtins.input",
        lambda prompt: next(responses),
    )

    monkeypatch.setattr(
        cli,
        "generate",
        lambda data, error_correction, mode: (
            calls.update(
                generate=(data, error_correction, mode)
            ) or matrix
        ),
    )

    def mock_render_terminal(matrix_arg, quiet_zone):
        calls["render"] = (matrix_arg, quiet_zone)
        return "MOCK INTERACTIVE QR"

    def mock_save_png(*args, **kwargs):
        pytest.fail("Terminal mode should not save a PNG")

    def mock_save_svg(*args, **kwargs):
        pytest.fail("Terminal mode should not save an SVG")

    monkeypatch.setattr(cli, "render_terminal", mock_render_terminal)
    monkeypatch.setattr(cli, "save_png", mock_save_png)
    monkeypatch.setattr(cli, "save_svg", mock_save_svg)
    monkeypatch.setattr("sys.argv", ["qr-generator", "--interactive"])

    result = cli.main()

    captured = capsys.readouterr()

    assert result == 0
    assert calls["generate"] == ("Terminal test", "Q", "byte")
    assert calls["render"] == (matrix, 6)
    assert "MOCK INTERACTIVE QR" in captured.out
    assert "Output:" not in captured.out


def test_interactive_empty_data_retry(monkeypatch, capsys):
    responses = iter([
        "   ",
        "Valid input",
        "M",
        "3",
        "3",
        "4",
    ])

    monkeypatch.setattr(
        "builtins.input",
        lambda prompt: next(responses),
    )

    monkeypatch.setattr(
        cli,
        "generate",
        lambda data, error_correction, mode: SimpleNamespace(size=21),
    )

    monkeypatch.setattr(
        cli,
        "render_terminal",
        lambda matrix_arg, quiet_zone: "MOCK QR",
    )

    monkeypatch.setattr("sys.argv", ["qr-generator"])

    result = cli.main()

    captured = capsys.readouterr()

    assert result == 0
    assert "Input cannot be empty" in captured.out
    assert "MOCK QR" in captured.out


def test_prompt_choice_rejects_invalid_input(monkeypatch, capsys):
    responses = iter(["invalid", "H"])

    monkeypatch.setattr(
        "builtins.input",
        lambda prompt: next(responses),
    )

    result = cli.prompt_choice(
        "Select error correction",
        {"L": "L", "M": "M", "Q": "Q", "H": "H"},
        "M",
    )

    assert result == "H"
    assert "Invalid choice" in capsys.readouterr().out


def test_prompt_choice_uses_default(monkeypatch):
    monkeypatch.setattr(
        "builtins.input",
        lambda prompt: "",
    )

    result = cli.prompt_choice(
        "Select error correction",
        {"L": "L", "M": "M", "Q": "Q", "H": "H"},
        "M",
    )

    assert result == "M"


def test_prompt_integer_rejects_invalid_input(monkeypatch, capsys):
    responses = iter(["not-a-number", "0", "15"])

    monkeypatch.setattr(
        "builtins.input",
        lambda prompt: next(responses),
    )

    result = cli.prompt_integer(
        "Pixels per module",
        default=10,
        minimum=1,
    )

    captured = capsys.readouterr()

    assert result == 15
    assert "valid whole number" in captured.out
    assert "at least 1" in captured.out


def test_prompt_integer_uses_default(monkeypatch):
    monkeypatch.setattr(
        "builtins.input",
        lambda prompt: "",
    )

    result = cli.prompt_integer(
        "Quiet-zone width",
        default=4,
        minimum=0,
    )

    assert result == 4


def test_interactive_nonexistent_output_directory(monkeypatch):
    responses = iter([
        "Hello",
        "M",
        "3",
        "1",
        "missing/output.png",
        "",
        "",
    ])

    monkeypatch.setattr(
        "builtins.input",
        lambda prompt: next(responses),
    )

    monkeypatch.setattr("sys.argv", ["qr-generator"])

    with pytest.raises(SystemExit) as exc:
        cli.main()

    assert exc.value.code == 2


def test_interactive_output_path_is_directory(monkeypatch, tmp_path):
    responses = iter([
        "Hello",
        "M",
        "3",
        "1",
        str(tmp_path),
        "",
        "",
    ])

    monkeypatch.setattr(
        "builtins.input",
        lambda prompt: next(responses),
    )

    monkeypatch.setattr("sys.argv", ["qr-generator"])

    with pytest.raises(SystemExit) as exc:
        cli.main()

    assert exc.value.code == 2


def test_interactive_invalid_output_extension(monkeypatch):
    responses = iter([
        "Hello",
        "M",
        "3",
        "1",
        "output.txt",
        "",
        "",
    ])

    monkeypatch.setattr(
        "builtins.input",
        lambda prompt: next(responses),
    )

    monkeypatch.setattr("sys.argv", ["qr-generator"])

    with pytest.raises(SystemExit) as exc:
        cli.main()

    assert exc.value.code == 2


def test_interactive_cancellation(monkeypatch, capsys):
    def interrupt_input(prompt):
        raise KeyboardInterrupt

    monkeypatch.setattr("builtins.input", interrupt_input)
    monkeypatch.setattr("sys.argv", ["qr-generator"])

    result = cli.main()

    captured = capsys.readouterr()

    assert result == 0
    assert "Interactive session cancelled" in captured.out


def test_interactive_eof_cancellation(monkeypatch, capsys):
    def eof_input(prompt):
        raise EOFError

    monkeypatch.setattr("builtins.input", eof_input)
    monkeypatch.setattr("sys.argv", ["qr-generator"])

    result = cli.main()

    captured = capsys.readouterr()

    assert result == 0
    assert "Interactive session cancelled" in captured.out


def test_interactive_rejects_positional_data(monkeypatch):
    monkeypatch.setattr(
        "sys.argv",
        ["qr-generator", "Hello", "--interactive"],
    )

    with pytest.raises(SystemExit) as exc:
        cli.main()

    assert exc.value.code == 2


def test_interactive_preserves_leading_and_trailing_whitespace(
    monkeypatch,
):
    expected_data = "  preserve these spaces  "
    responses = iter([
        expected_data,
        "M",
        "3",
        "3",
        "4",
    ])
    calls = {}
    matrix = SimpleNamespace(size=21)

    monkeypatch.setattr(
        "builtins.input",
        lambda prompt: next(responses),
    )
    monkeypatch.setattr(
        cli,
        "generate",
        lambda data, error_correction, mode: (
            calls.update(data=data) or matrix
        ),
    )
    monkeypatch.setattr(
        cli,
        "render_terminal",
        lambda matrix_arg, quiet_zone: "MOCK QR",
    )
    monkeypatch.setattr(
        "sys.argv",
        ["qr-generator", "--interactive"],
    )

    result = cli.main()

    assert result == 0
    assert calls["data"] == expected_data


@pytest.mark.parametrize(
    "arguments",
    [
        ["--scale", "12"],
        ["--output", "custom.png"],
        ["--error-correction", "H"],
        ["--mode", "numeric"],
        ["--quiet-zone", "6"],
        ["--terminal"],
    ],
)
def test_interactive_rejects_command_line_generation_options(
    monkeypatch,
    arguments,
):
    monkeypatch.setattr(
        "sys.argv",
        ["qr-generator", "--interactive", *arguments],
    )

    with pytest.raises(SystemExit) as exc:
        cli.main()

    assert exc.value.code == 2


def test_interactive_output_extension_must_match_format(monkeypatch):
    responses = iter([
        "Hello",
        "M",
        "3",
        "2",
        "wrong-format.png",
        "",
        "",
    ])

    monkeypatch.setattr(
        "builtins.input",
        lambda prompt: next(responses),
    )
    monkeypatch.setattr(
        "sys.argv",
        ["qr-generator", "--interactive"],
    )

    with pytest.raises(SystemExit) as exc:
        cli.main()

    assert exc.value.code == 2
