from fastapi import APIRouter, File, HTTPException, UploadFile, status

from app.schemas.claim import ClaimResponse
from app.services.document_processor import process_claim
from app.utils.files import validate_pdf_upload

router = APIRouter()


@router.post(
    "/process-claim",
    response_model=ClaimResponse,
    status_code=status.HTTP_200_OK,
)
async def process_claim_endpoint(
    files: list[UploadFile] = File(..., min_length=1),
) -> ClaimResponse:
    if not files:
        raise HTTPException(status_code=400, detail="No files uploaded")

    for file in files:
        validate_pdf_upload(file)

    return await process_claim(files)
