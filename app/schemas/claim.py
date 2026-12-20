from typing import Literal, Union

from pydantic import BaseModel, Field, RootModel


class BillDocument(BaseModel):
    type: Literal["bill"]
    hospital_name: str | None = None
    total_amount: float | None = None
    date_of_service: str | None = None


class DischargeSummaryDocument(BaseModel):
    type: Literal["discharge_summary"]
    patient_name: str | None = None
    diagnosis: str | None = None
    admission_date: str | None = None
    discharge_date: str | None = None


class IDCardDocument(BaseModel):
    type: Literal["id_card"]
    patient_name: str | None = None
    id_number: str | None = None


class GenericDocument(BaseModel):
    type: str = "unknown"
    content: str | None = None


class Document(
    RootModel[
        Union[
            BillDocument,
            DischargeSummaryDocument,
            IDCardDocument,
            GenericDocument,
        ]
    ]
):
    pass


class ClaimDecision(BaseModel):
    status: Literal["approved", "rejected"]
    reason: str


class ValidationResult(BaseModel):
    missing_documents: list[str] = Field(default_factory=list)
    discrepancies: list[str] = Field(default_factory=list)


class ClaimResponse(BaseModel):
    documents: list[Document]
    validation: ValidationResult
    claim_decision: ClaimDecision
