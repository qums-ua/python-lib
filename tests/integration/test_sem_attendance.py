import pytest

from qums_fetch import Client

REQUIRED_KEYS = [
    "Subject",
    "SubjectCode",
    "SubjectID",
    "YearSem",
    "DateFrom",
    "DateTo",
    "TotalLecture",
    "TotalPresent",
    "TotalAbsent",
    "TotalLeave",
    "Percentage",
    "SubjectCredit",
]


def test_semester_attendance_structure(client: Client):
    attendance = client.attendance.semester
    assert isinstance(attendance, list)
    if not attendance:
        pytest.skip("No attendance records for this semester.")

    for entry in attendance:
        assert isinstance(entry, dict)
        for key in REQUIRED_KEYS:
            assert key in entry, f"Missing key: {key}"
        assert isinstance(entry["Subject"], str)
        assert isinstance(entry["SubjectCode"], str)
        assert isinstance(entry["TotalLecture"], int)
        assert isinstance(entry["TotalPresent"], int)
        assert isinstance(entry["Percentage"], (int, float))
        assert 0 <= entry["Percentage"] <= 100
