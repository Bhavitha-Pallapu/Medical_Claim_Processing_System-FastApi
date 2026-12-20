"""Backward-compatible schema imports."""

from app.schemas.claim import (
    BillDocument,
    ClaimDecision,
    ClaimResponse,
    DischargeSummaryDocument,
    Document,
    GenericDocument,
    IDCardDocument,
    ValidationResult,
)

__all__ = [
    "BillDocument",
    "ClaimDecision",
    "ClaimResponse",
    "DischargeSummaryDocument",
    "Document",
    "GenericDocument",
    "IDCardDocument",
    "ValidationResult",
]
