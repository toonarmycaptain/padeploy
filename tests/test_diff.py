import pytest

from padeploy.diff import diff_lines


@pytest.mark.parametrize(
    ("server", "local", "expected"),
    [
        pytest.param(b"a\nb\n", b"a\nb\n", [], id="same"),
        pytest.param(
            b"a\nb\n",
            b"a\nc\n",
            [
                "--- PythonAnywhere: x.css",
                "+++ local: x.css",
                "@@ -1,2 +1,2 @@",
                " a",
                "-b",
                "+c",
            ],
            id="changed",
        ),
        pytest.param(
            None,
            b"a\n",
            ["--- /dev/null", "+++ local: x.css", "@@ -0,0 +1 @@", "+a"],
            id="new-file-is-all-additions",
        ),
        pytest.param(None, b"", ["x.css is new and empty"], id="new-empty-file"),
        pytest.param(
            b"",
            b"a\n",
            ["--- PythonAnywhere: x.css", "+++ local: x.css", "@@ -0,0 +1 @@", "+a"],
            id="empty-server-copy",
        ),
        pytest.param(b"a\r\nb", b"a\nb\n", ["x.css: only line endings differ"], id="line-endings"),
        pytest.param(b"a\0", b"b\0", ["Binary file x.css differs"], id="binary-null-byte"),
        pytest.param(b"a", b"\xff", ["Binary file x.css differs"], id="binary-not-utf8"),
        pytest.param(None, b"\xff", ["Binary file x.css is new"], id="new-binary-file"),
    ],
)
def test_diff_lines_from_server_copy_to_local_copy(
    server: bytes | None, local: bytes, expected: list[str]
) -> None:
    assert diff_lines("x.css", server, local) == expected
