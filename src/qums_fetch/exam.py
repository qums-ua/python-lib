import json
import re
from threading import Lock
from typing import TYPE_CHECKING

from ._internal.responses import Row, read_rows
from .exceptions import InvalidResponseError

if TYPE_CHECKING:
    from .client import Client


class Exam:
    def __init__(self, client: Client):
        self._client = client
        self._marksheet_lock = Lock()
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

    def download_marksheet(self, sem: int) -> bytes:
        if type(sem) is not int or sem < 1:
            raise ValueError("Semester must be a positive integer.")

        with self._marksheet_lock:
            details = self._client.student._ensure_details()
            response = self._client._post(
                "Web_StudentAcademic/FillMarksheet",
                {"regid": details["RegID"], "yearsem": sem},
                timeout=60,
            )
            try:
                result = response.json()
            except ValueError as exc:
                raise InvalidResponseError(
                    "Could not decode the marksheet response."
                ) from exc
            if (
                not isinstance(result, dict)
                or result.get("msg") != "OK"
                or result.get("data") != 1
            ):
                raise InvalidResponseError(
                    f"QUMS could not prepare a marksheet for semester {sem}."
                )

            viewer = self._client._get("Reports/SMSReportViewer.aspx", timeout=60)
            export = re.search(
                r'"ExportUrlBase"\s*:\s*("(?:[^"\\]|\\.)*")', viewer.text
            )
            if viewer.status_code != 200 or export is None:
                raise InvalidResponseError("Could not find the marksheet export URL.")
            try:
                export_url = json.loads(export[1])
            except ValueError as exc:
                raise InvalidResponseError(
                    "Could not decode the marksheet export URL."
                ) from exc
            if not export_url.startswith(
                "/Reserved.ReportViewerWebControl.axd?"
            ) or not export_url.endswith("&Format="):
                raise InvalidResponseError("Unexpected marksheet export URL.")

            pdf = self._client._get(f"{export_url[1:]}PDF", timeout=60)
            if pdf.status_code != 200 or not pdf.content.startswith(b"%PDF-"):
                raise InvalidResponseError("QUMS did not return a marksheet PDF.")
            return pdf.content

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
