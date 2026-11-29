import pytest

from qums_fetch import Client

REQUIRED_KEYS = ["SubjectCode", "Subject", "SubPaper", "Marks", "MaxMark"]


def test_internal_marks_response_structure(client: Client):
    marks = client.exam.internal_marks
    assert isinstance(marks, list)

    current_semester = client.student.details["YearSem"]
    if not marks and current_semester > 1:
        marks = client.exam.get_internal_marks(sem=current_semester - 1)
        assert isinstance(marks, list)

    if not marks:
        pytest.skip("No internal exam marks for this account in the semesters checked.")

    for record in marks:
        assert isinstance(record, dict)
        for key in REQUIRED_KEYS:
            assert key in record, f"Missing key: {key}"
        assert isinstance(record["SubjectCode"], str)
        assert isinstance(record["Subject"], str)
        assert isinstance(record["SubPaper"], str)
        assert isinstance(record["Marks"], str)
        assert isinstance(record["MaxMark"], str)
