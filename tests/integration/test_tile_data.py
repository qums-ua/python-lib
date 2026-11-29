import pytest

from qums_fetch import Client

REQUIRED_KEYS = [
    "AttendPer",
    "DueAmount",
    "CreditAmount",
    "CompanyVisit",
    "placeStudent",
    "ObtainMarks",
    "Totalmarks",
    "Result",
    "CGPA",
    "BackCount",
    "FeeSession",
]


def test_tile_data_structure(client: Client):
    tiles = client.student.tile_data
    assert isinstance(tiles, list)
    if not tiles:
        pytest.skip("No student tile data for this account.")

    for entry in tiles:
        assert isinstance(entry, dict)
        for key in REQUIRED_KEYS:
            assert key in entry, f"Missing key: {key}"
        assert isinstance(entry["AttendPer"], (int, float))
        assert isinstance(entry["DueAmount"], (int, float))
        assert isinstance(entry["Result"], str)
        assert isinstance(entry["CGPA"], str)
        assert isinstance(entry["FeeSession"], str)
