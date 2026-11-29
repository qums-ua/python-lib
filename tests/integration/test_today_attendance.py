import pytest

from qums_fetch import Client

REQUIRED_KEYS = [
    "Period",
    "Duration",
    "subject",
    "SubjectCode",
    "Employeename",
    "Attend",
    "Y",
    "flag",
]


def test_today_attendance_structure(client: Client):
    attendance = client.attendance.today
    assert isinstance(attendance, list)
    if not attendance:
        pytest.skip("No attendance records for today.")

    for entry in attendance:
        assert isinstance(entry, dict)
        for key in REQUIRED_KEYS:
            assert key in entry, f"Missing key: {key}"
        assert isinstance(entry["Period"], str)
        assert isinstance(entry["Duration"], str)
        assert isinstance(entry["subject"], str)
        assert isinstance(entry["SubjectCode"], str)
        assert entry["Attend"] in ("P", "A", "N.M.", "L", "")
