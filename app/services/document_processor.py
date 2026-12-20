import asyncio
from fastapi import HTTPException, UploadFile

from app.schemas.claim import ClaimResponse, Document
from app.services.agents import (
    BillAgent,
    DischargeAgent,
    DocumentClassifierAgent,
    TextExtractionAgent,
    ValidationAgent,
)


async def read_upload(file: UploadFile) -> bytes:
    content = await file.read()
    await file.seek(0)
    return content


async def process_document(file: UploadFile) -> Document:
    content = await read_upload(file)
    if len(content) == 0:
        raise HTTPException(status_code=400, detail="PDF files cannot be empty")

    classifier = DocumentClassifierAgent()
    extractor = TextExtractionAgent()
    document_type = await classifier.classify(content, file.filename or "document.pdf")
    text = await extractor.extract_text(content)

    if document_type == "bill":
        processed = await BillAgent().process(text)
    elif document_type == "discharge_summary":
        processed = await DischargeAgent().process(text)
    elif document_type == "id_card":
        processed = {"type": "id_card", "patient_name": None, "id_number": None}
    else:
        processed = {"type": "unknown", "content": text}

    return Document(processed)


async def process_claim(files: list[UploadFile]) -> ClaimResponse:
    documents = await asyncio.gather(*(process_document(file) for file in files))
    validation = await ValidationAgent().validate(
        {"documents": [document.model_dump() for document in documents]}
    )
    return ClaimResponse(
        documents=documents,
        validation={
            "missing_documents": validation["missing_documents"],
            "discrepancies": validation["discrepancies"],
        },
        claim_decision=validation["claim_decision"],
    )
