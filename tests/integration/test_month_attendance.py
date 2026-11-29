import pytest

from qums_fetch import Client

REQUIRED_OVERVIEW_KEYS = ["Total", "Present", "Absent", "Percet"]


def test_month_attendance_overview_structure(client: Client):
    month_att = client.attendance.month
    assert isinstance(month_att, dict)
    assert "overview" in month_att
    assert "details" in month_att

    overview = month_att["overview"]
    assert isinstance(overview, dict)
    for key in REQUIRED_OVERVIEW_KEYS:
        assert key in overview, f"Missing overview key: {key}"
    assert isinstance(overview["Total"], str)
    assert isinstance(overview["Percet"], str)
    assert "%" in overview["Percet"]


def test_month_attendance_details_structure(client: Client):
    details = client.attendance.month["details"]
    assert isinstance(details, list)
    if not details:
        pytest.skip("No attendance details for this month.")

    for entry in details:
        assert isinstance(entry, dict)
        assert "Subject" in entry, "Missing key: Subject"
        assert isinstance(entry["Subject"], str)
