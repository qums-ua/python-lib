from typing import TYPE_CHECKING

from ._internal.responses import Row, read_rows
from .exceptions import InvalidResponseError

if TYPE_CHECKING:
    from .client import Client


class Exam:
    def __init__(self, client: Client):
        self._client = client
        self._clear_cache()

    def _clear_cache(self) -> None:
        self._internal_marks: list[Row] | None = None
        self._summary: list[Row] | None = None

    @property
    def summary(self) -> list[Row]:
        if self._summary is None:
            return self.get_summary()
        return self._summary

    def get_summary(self) -> list[Row]:
        details = self._client.student._ensure_details()
        response = self._client._post(
            "Web_StudentAcademic/GetStudentExamSummary", {"regid": details["RegID"]}
        )
        self._summary = read_rows(response, "ExamSummary")
        return self._summary

    @property
    def internal_marks(self) -> list[Row]:
        if self._internal_marks is None:
            return self.get_internal_marks()
        return self._internal_marks

    def get_internal_marks(self, sem: int | None = None) -> list[Row]:
        if sem is None:
            details = self._client.student._ensure_details()
            year_sem = details.get("YearSem")
            if not isinstance(year_sem, int):
                raise InvalidResponseError("Student details lack a valid YearSem.")
        else:
            self._client._ensure_session()
            year_sem = sem

        response = self._client._post(
            "Web_Exam/GetStudentInternalMarks", {"YearSem": year_sem}
        )
        marks = read_rows(response)
        if sem is None:
            self._internal_marks = marks
        return marks
