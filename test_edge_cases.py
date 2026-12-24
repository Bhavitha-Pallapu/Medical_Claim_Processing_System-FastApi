from io import BytesIO
from unittest.mock import AsyncMock, patch

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)
PDF_CONTENT = b"%PDF-1.4 dummy pdf content"


def pdf_file(filename: str = "document.pdf", content: bytes = PDF_CONTENT):
    return [("files", (filename, BytesIO(content), "application/pdf"))]


@patch("app.services.document_processor.ValidationAgent.validate", new_callable=AsyncMock)
@patch("app.services.document_processor.TextExtractionAgent.extract_text", new_callable=AsyncMock)
@patch("app.services.document_processor.DocumentClassifierAgent.classify", new_callable=AsyncMock)
def test_edge_case_unknown_document_type(mock_classify, mock_extract_text, mock_validate):
    mock_classify.return_value = "unknown"
    mock_extract_text.return_value = "Some unknown document text"
    mock_validate.return_value = {
        "missing_documents": [],
        "discrepancies": [],
        "claim_decision": {
            "status": "approved",
            "reason": "All required documents present and data is consistent",
        },
    }

    response = client.post("/process-claim", files=pdf_file("unknown.pdf"))

    assert response.status_code == 200
    document = response.json()["documents"][0]
    assert document["type"] == "unknown"
    assert document["content"] == "Some unknown document text"


@patch("app.services.document_processor.ValidationAgent.validate", new_callable=AsyncMock)
@patch("app.services.document_processor.BillAgent.process", new_callable=AsyncMock)
@patch("app.services.document_processor.TextExtractionAgent.extract_text", new_callable=AsyncMock)
@patch("app.services.document_processor.DocumentClassifierAgent.classify", new_callable=AsyncMock)
def test_edge_case_empty_pdf(
    mock_classify,
    mock_extract_text,
    mock_bill_process,
    mock_validate,
):
    mock_classify.return_value = "bill"
    mock_extract_text.return_value = ""
    mock_bill_process.return_value = {
        "type": "bill",
        "hospital_name": None,
        "total_amount": None,
        "date_of_service": None,
    }
    mock_validate.return_value = {
        "missing_documents": [
            "Missing discharge_summary",
            "Missing id_card",
            "bill missing hospital_name",
            "bill missing total_amount",
            "bill missing date_of_service",
        ],
        "discrepancies": [],
        "claim_decision": {
            "status": "rejected",
            "reason": "Missing or inconsistent data",
        },
    }

    response = client.post("/process-claim", files=pdf_file("empty_bill.pdf"))

    assert response.status_code == 200
    body = response.json()
    assert body["validation"]["missing_documents"]
    assert body["claim_decision"]["status"] == "rejected"


def test_edge_case_empty_pdf_file():
    response = client.post(
        "/process-claim",
        files=pdf_file("empty.pdf", content=b""),
    )

    assert response.status_code == 400
    assert response.json() == {"detail": "PDF files cannot be empty"}
