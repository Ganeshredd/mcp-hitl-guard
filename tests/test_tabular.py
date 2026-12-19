import pytest

from mcp_hitl_guard import SafeTabularView


def test_from_bytes_strips_bom_before_header_projection() -> None:
    data = "name,hidden\nZoë,secret\n".encode("utf-8-sig")
    view = SafeTabularView.from_bytes(data, max_bytes=len(data), allowed_columns=["name"])
    assert view.columns == ("name",)
    assert view.search("").rows == ({"name": "Zoë"},)


def test_from_bytes_rejects_oversized_input_before_decoding() -> None:
    with pytest.raises(ValueError, match="exceeds max_bytes"):
        SafeTabularView.from_bytes(b"name\n\xff", max_bytes=5)


def test_from_bytes_requires_positive_limit() -> None:
    with pytest.raises(ValueError, match="max_bytes must be >= 1"):
        SafeTabularView.from_bytes(b"", max_bytes=0)


def test_from_bytes_rejects_invalid_utf8_without_exposing_data() -> None:
    with pytest.raises(ValueError) as exc:
        SafeTabularView.from_bytes(b"name\nsecret\xff")
    assert str(exc.value) == "Tabular input must be valid UTF-8."


def test_from_bytes_sanitizes_formulas_and_respects_bounds() -> None:
    view = SafeTabularView.from_bytes(
        b"name\thidden\n=123456789\tsecret\nsecond\tsecret\n",
        delimiter="\t",
        allowed_columns=["name"],
        max_rows_scanned=1,
        max_cell_chars=8,
    )
    assert view.search("").rows == ({"name": "'=12345…"},)
