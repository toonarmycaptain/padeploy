"""Show how a file to upload differs from its copy on PythonAnywhere."""

import difflib


def diff_lines(path: str, server: bytes | None, local: bytes) -> list[str]:
    """A unified diff from ``path``'s server copy (None if it isn't there) to its local copy, or
    one line for a binary file or one whose only changes are line endings. Empty if they match."""
    if server == local:
        return []
    before = "" if server is None else _text(server)
    after = _text(local)
    if before is None or after is None:
        return [f"Binary file {path} {'is new' if server is None else 'differs'}"]
    lines = list(
        difflib.unified_diff(
            before.splitlines(),
            after.splitlines(),
            "/dev/null" if server is None else f"PythonAnywhere: {path}",
            f"local: {path}",
            lineterm="",
        )
    )
    if lines:
        return lines
    return [f"{path} is new and empty" if server is None else f"{path}: only line endings differ"]


def _text(content: bytes) -> str | None:
    """``content`` as UTF-8 text, or None if it looks binary: a null byte, or not UTF-8."""
    if b"\0" in content:
        return None
    try:
        return content.decode()
    except UnicodeDecodeError:
        return None
