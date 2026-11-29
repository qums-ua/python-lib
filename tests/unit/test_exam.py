from unittest.mock import Mock

import pytest
import requests

from qums_fetch import Client
from qums_fetch.client import BASE_URL

INTERNAL_MARKS_URL = f"{BASE_URL}/Web_Exam/GetStudentInternalMarks"


def test_download_marksheet_uses_viewer_export_url(
    post: Mock, monkeypatch: pytest.MonkeyPatch, records, response
):
    details = records(state=[{"RegID": 4}])
    post.side_effect = [details, details, response('{"msg":"OK","data":1}')]
    viewer_html = (
        r'<script>var config = {"ExportUrlBase":"/Reserved.ReportViewerWebControl.axd?'
        r'ControlID=abc\u0026OpType=Export\u0026Format="};</script>'
    )
    get = Mock(side_effect=[response(viewer_html), response("%PDF-1.7\n")])
    monkeypatch.setattr(requests.Session, "get", get)
    client = Client("user", "pass", cookies={"session": "active"})

    assert client.exam.download_marksheet(sem=4) == b"%PDF-1.7\n"
    assert post.call_args.args[0] == f"{BASE_URL}/Web_StudentAcademic/FillMarksheet"
    assert post.call_args.kwargs["data"] == {"regid": 4, "yearsem": 4}
    assert [call.args[0] for call in get.call_args_list] == [
        f"{BASE_URL}/Reports/SMSReportViewer.aspx",
        f"{BASE_URL}/Reserved.ReportViewerWebControl.axd?ControlID=abc&OpType=Export&Format=PDF",
    ]


def test_exam_summary_decodes_summary_field_and_can_be_refreshed(post: Mock, records):
    details = records(state=[{"RegID": 4}])
    summary = [{"YearSem": "1", "SGPA": 8.5, "Result": "PASS"}]
    post.side_effect = [
        details,
        details,
        records(ExamSummary=summary, Fee=[]),
        details,
        records(ExamSummary=[], Fee=[]),
    ]
    client = Client("user", "pass", cookies={"session": "active"})

    assert client.exam.summary == summary
    assert client.exam.summary == summary
    assert post.call_count == 3
    assert (
        post.call_args.args[0]
        == f"{BASE_URL}/Web_StudentAcademic/GetStudentExamSummary"
    )
    assert post.call_args.kwargs["data"] == {"regid": 4}

    assert client.exam.get_summary() == []
    assert client.exam.summary == []
    assert post.call_count == 5


@pytest.mark.parametrize(
    "marks",
    [[], [{"SubjectCode": "CS101", "Marks": "18", "MaxMark": "20"}]],
)
def test_internal_marks_use_current_semester_and_cache_response(
    post: Mock, records, marks: list[dict[str, str]]
):
    details = records(state=[{"RegID": 4, "CourseID": 7, "YearSem": 5}])
    post.side_effect = [details, details, records(state=marks)]
    client = Client("user", "pass", cookies={"session": "active"})

    assert client.exam.internal_marks == marks
    assert client.exam.internal_marks == marks
    assert post.call_count == 3
    assert post.call_args.args[0] == INTERNAL_MARKS_URL
    assert post.call_args.kwargs["data"] == {"YearSem": 5}


def test_explicit_semester_does_not_replace_cached_internal_marks(post: Mock, records):
    details = records(state=[{"RegID": 4, "YearSem": 5}])
    previous_marks = [{"SubjectCode": "CS101", "Marks": "18", "MaxMark": "20"}]
    post.side_effect = [
        details,
        details,
        records(state=[]),
        details,
        records(state=previous_marks),
    ]
    client = Client("user", "pass", cookies={"session": "active"})

    assert client.exam.internal_marks == []
    assert client.exam.get_internal_marks(sem=4) == previous_marks
    assert client.exam.internal_marks == []
    assert post.call_args.args[0] == INTERNAL_MARKS_URL
    assert post.call_args.kwargs["data"] == {"YearSem": 4}
