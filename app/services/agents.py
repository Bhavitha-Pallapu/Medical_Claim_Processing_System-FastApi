import json
import os
from typing import Any

from pypdf import PdfReader


def _get_openai_client():
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return None
    try:
        from openai import AsyncOpenAI

        return AsyncOpenAI(api_key=api_key)
    except ImportError:
        return None


class BaseAgent:
    model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

    async def _complete_json(self, prompt: str, max_tokens: int) -> dict[str, Any] | None:
        client = _get_openai_client()
        if client is None:
            return None
        response = await client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": "Return valid JSON only. Do not include markdown."},
                {"role": "user", "content": prompt},
            ],
            max_tokens=max_tokens,
            temperature=0,
        )
        content = response.choices[0].message.content or ""
        content = content.strip()
        if content.startswith("```"):
            content = content.split("```", 2)[1].removeprefix("json").strip()
        try:
            parsed = json.loads(content)
            return parsed if isinstance(parsed, dict) else None
        except json.JSONDecodeError:
            return None


class DocumentClassifierAgent(BaseAgent):
    async def classify(self, file_content: bytes, filename: str) -> str:
        client = _get_openai_client()
        if client is None:
            name = filename.lower()
            if "bill" in name:
                return "bill"
            if "discharge" in name:
                return "discharge_summary"
            if "id" in name:
                return "id_card"
            return "unknown"

        prompt = (
            "Classify this medical document. Return only one value: bill, "
            f"discharge_summary, id_card, or unknown.\nFilename: {filename}\n"
            f"Content: {file_content[:2000].decode(errors='ignore')}"
        )
        response = await client.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=10,
            temperature=0,
        )
        value = (response.choices[0].message.content or "").strip().lower()
        return value if value in {"bill", "discharge_summary", "id_card"} else "unknown"


class TextExtractionAgent(BaseAgent):
    async def extract_text(self, file_content: bytes) -> str:
        try:
            reader = PdfReader(__import__("io").BytesIO(file_content))
            text = "\n".join(page.extract_text() or "" for page in reader.pages)
            if text.strip():
                return text.strip()
        except Exception:
            pass

        client = _get_openai_client()
        if client is None:
            return file_content.decode(errors="ignore").strip()

        prompt = (
            "Extract the readable text from this document snippet. "
            f"Snippet:\n{file_content[:3000].decode(errors='ignore')}"
        )
        response = await client.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=1500,
            temperature=0,
        )
        return (response.choices[0].message.content or "").strip()


class BillAgent(BaseAgent):
    async def process(self, text: str) -> dict[str, Any]:
        data = await self._complete_json(
            "Extract hospital_name, total_amount, and date_of_service (YYYY-MM-DD) "
            f"from this bill:\n{text}",
            200,
        )
        if not data:
            return {
                "type": "bill",
                "hospital_name": None,
                "total_amount": None,
                "date_of_service": None,
            }
        data["type"] = "bill"
        return data


class DischargeAgent(BaseAgent):
    async def process(self, text: str) -> dict[str, Any]:
        data = await self._complete_json(
            "Extract patient_name, diagnosis, admission_date (YYYY-MM-DD), "
            f"and discharge_date (YYYY-MM-DD) from this discharge summary:\n{text}",
            300,
        )
        if not data:
            return {
                "type": "discharge_summary",
                "patient_name": None,
                "diagnosis": None,
                "admission_date": None,
                "discharge_date": None,
            }
        data["type"] = "discharge_summary"
        return data


class ValidationAgent(BaseAgent):
    async def validate(self, data: dict[str, Any]) -> dict[str, Any]:
        documents = data.get("documents", [])
        missing_documents: list[str] = []
        discrepancies: list[str] = []

        types = {document.get("type") for document in documents}
        for required_type in ("bill", "discharge_summary", "id_card"):
            if required_type not in types:
                missing_documents.append(f"Missing {required_type}")

        required_fields = {
            "bill": ("hospital_name", "total_amount", "date_of_service"),
            "discharge_summary": (
                "patient_name",
                "diagnosis",
                "admission_date",
                "discharge_date",
            ),
            "id_card": ("patient_name", "id_number"),
        }
        for document in documents:
            document_type = document.get("type")
            for field_name in required_fields.get(document_type, ()):
                if not document.get(field_name):
                    missing_documents.append(
                        f"{document_type} missing {field_name}"
                    )

        bill_dates = [
            document.get("date_of_service")
            for document in documents
            if document.get("type") == "bill"
        ]
        discharge_dates = [
            (document.get("admission_date"), document.get("discharge_date"))
            for document in documents
            if document.get("type") == "discharge_summary"
        ]
        for bill_date in bill_dates:
            for admission_date, discharge_date in discharge_dates:
                if bill_date and admission_date and discharge_date:
                    if not admission_date <= bill_date <= discharge_date:
                        discrepancies.append(
                            f"Bill date {bill_date} not within admission "
                            f"{admission_date} and discharge {discharge_date} dates"
                        )

        rejected = bool(missing_documents or discrepancies)
        return {
            "missing_documents": missing_documents,
            "discrepancies": discrepancies,
            "claim_decision": {
                "status": "rejected" if rejected else "approved",
                "reason": (
                    "Missing or inconsistent data"
                    if rejected
                    else "All required documents present and data is consistent"
                ),
            },
        }
