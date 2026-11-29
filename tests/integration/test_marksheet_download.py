import pytest

from qums_fetch import Client


def test_download_marksheet_returns_pdf(client: Client):
    summary = client.exam.summary
    assert isinstance(summary, list)
    if not summary:
        pytest.skip("No exam results for this account.")

    semester = max(int(record["YearSem"]) for record in summary)
    pdf = client.exam.download_marksheet(sem=semester)

    assert isinstance(pdf, bytes)
    assert pdf.startswith(b"%PDF-")
    assert pdf.rstrip().endswith(b"%%EOF")
