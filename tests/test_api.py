from io import BytesIO

from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_missing_files():
    response = client.post("/process-claim")
    assert response.status_code == 422


def test_non_pdf_rejected():
    response = client.post(
        "/process-claim",
        files=[("files", ("claim.txt", BytesIO(b"text"), "text/plain"))],
    )
    assert response.status_code == 400
    assert response.json() == {"detail": "All files must be PDFs"}


def test_empty_pdf_rejected(monkeypatch):
    response = client.post(
        "/process-claim",
        files=[("files", ("empty.pdf", BytesIO(b""), "application/pdf"))],
    )
    assert response.status_code == 400
    assert response.json() == {"detail": "PDF files cannot be empty"}
