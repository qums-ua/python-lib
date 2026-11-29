import pytest

from qums_fetch import Client

REQUIRED_KEYS = ["YearSem", "Result", "SGPA", "TotalObtained", "TotalMarks"]


def test_exam_summary_structure(client: Client):
    summary = client.exam.summary
    assert isinstance(summary, list)
    if not summary:
        pytest.skip("No exam results for this account.")

    for record in summary:
        assert isinstance(record, dict)
        for key in REQUIRED_KEYS:
            assert key in record, f"Missing key: {key}"
        assert isinstance(record["YearSem"], str)
        assert isinstance(record["Result"], str)
        assert isinstance(record["SGPA"], (int, float))
        assert isinstance(record["TotalObtained"], str)
        assert isinstance(record["TotalMarks"], str)
