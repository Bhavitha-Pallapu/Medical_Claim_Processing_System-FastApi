import os
from fastapi import HTTPException, UploadFile


def validate_pdf_upload(file: UploadFile, max_size_bytes: int = 10 * 1024 * 1024) -> None:
    filename = (file.filename or "").lower()
    if not filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="All files must be PDFs")


async def read_file_content(file: UploadFile) -> bytes:
    return await file.read()


def validate_pdf_files(files: list[UploadFile]) -> bool:
    return bool(files) and all(
        (file.filename or "").lower().endswith(".pdf") for file in files
    )


def save_file_to_disk(
    file_content: bytes,
    filename: str,
    directory: str = "uploads",
) -> str:
    os.makedirs(directory, exist_ok=True)
    file_path = os.path.join(directory, os.path.basename(filename))
    with open(file_path, "wb") as file:
        file.write(file_content)
    return file_path
