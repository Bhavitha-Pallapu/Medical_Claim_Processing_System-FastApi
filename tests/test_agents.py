import pytest

from app.services.agents import ValidationAgent


@pytest.mark.asyncio
async def test_validation_missing_fields():
    result = await ValidationAgent().validate(
        {
            "documents": [
                {
                    "type": "bill",
                    "hospital_name": "",
                    "total_amount": 1000,
                    "date_of_service": "2024-01-01",
                },
                {
                    "type": "discharge_summary",
                    "patient_name": "John Doe",
                    "diagnosis": "",
                    "admission_date": "2024-01-01",
                    "discharge_date": "2024-01-10",
                },
            ]
        }
    )

    assert "bill missing hospital_name" in result["missing_documents"]
    assert "discharge_summary missing diagnosis" in result["missing_documents"]
    assert result["claim_decision"]["status"] == "rejected"


@pytest.mark.asyncio
async def test_validation_detects_date_discrepancy():
    result = await ValidationAgent().validate(
        {
            "documents": [
                {
                    "type": "bill",
                    "hospital_name": "ABC Hospital",
                    "total_amount": 1000,
                    "date_of_service": "2024-02-01",
                },
                {
                    "type": "discharge_summary",
                    "patient_name": "John Doe",
                    "diagnosis": "Fracture",
                    "admission_date": "2024-01-01",
                    "discharge_date": "2024-01-10",
                },
            ]
        }
    )

    assert any("Bill date" in item for item in result["discrepancies"])
    assert result["claim_decision"]["status"] == "rejected"
