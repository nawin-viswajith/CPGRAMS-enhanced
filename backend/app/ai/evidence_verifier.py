"""AI Resolution Verifier — PROMPT.md #18. Compares the complaint + required
evidence against what was actually uploaded. The heuristic fallback is
deliberately strict about generic/boilerplate text so the flagship demo
moment ('Action Initiated.pdf' gets rejected) is reliable even with no LLM
key configured."""

import base64
import re
from pathlib import Path

from app.ai.llm_client import LLMUnavailable, structured_call
from app.config import get_settings
from app.schemas.ai import EvidenceVerificationResult

GENERIC_PHRASES = [
    "action initiated", "action taken", "as per procedure", "under process",
    "duly noted", "necessary action will be taken", "forwarded to concerned",
    "noted for compliance", "action initiated as per procedure", "matter is under process",
    "will be resolved soon", "complaint noted",
]

STOPWORDS = {
    "the", "a", "an", "is", "was", "has", "have", "been", "to", "of", "in", "on", "at", "for",
    "and", "or", "with", "this", "that", "it", "as", "by", "from", "near", "outside", "not",
}


def _tokenize(text: str) -> set[str]:
    return {w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOPWORDS and len(w) > 2}


def extract_pdf_text(file_path: str) -> str:
    try:
        import fitz  # PyMuPDF

        doc = fitz.open(file_path)
        text = "\n".join(page.get_text() for page in doc)
        doc.close()
        return text
    except Exception:  # noqa: BLE001 - unreadable/corrupt PDF should not crash the request
        return ""


def extract_document_text(file_path: str, file_type: str) -> str:
    """Best-effort text extraction so the verifier actually reads what was
    uploaded rather than judging evidence by its filename alone."""
    if file_type == "application/pdf":
        return extract_pdf_text(file_path)
    if file_type.startswith("text/"):
        try:
            return Path(file_path).read_text(encoding="utf-8", errors="ignore")
        except Exception:  # noqa: BLE001
            return ""
    return ""


def _heuristic_verify(
    *, complaint_text: str, category: str | None, required_evidence: list[str],
    file_name: str, description: str | None, extracted_text: str,
) -> EvidenceVerificationResult:
    combined = " ".join([file_name, description or "", extracted_text]).lower()
    combined_tokens = _tokenize(combined)

    is_generic = any(phrase in combined for phrase in GENERIC_PHRASES) and len(extracted_text.strip()) < 400

    complaint_tokens = _tokenize(complaint_text)
    overlap = complaint_tokens & combined_tokens
    overlap_ratio = len(overlap) / max(len(complaint_tokens), 1)

    missing_requirements: list[str] = []
    requirement_hits = 0
    for requirement in required_evidence:
        req_tokens = _tokenize(requirement)
        if req_tokens & combined_tokens:
            requirement_hits += 1
        else:
            missing_requirements.append(requirement)

    requirement_ratio = requirement_hits / max(len(required_evidence), 1)
    relevance_score = round(min(100, max(0, (overlap_ratio * 55) + (requirement_ratio * 45))))

    if is_generic:
        relevance_score = min(relevance_score, 28)

    valid = relevance_score >= 60 and not is_generic and requirement_hits >= max(1, len(required_evidence) - 1)

    if valid:
        reason = (
            "The submitted evidence references specific, location- and issue-relevant details that "
            "correspond to the original complaint and the required proof for this category."
        )
        missing_requirements = []
    elif is_generic:
        reason = (
            f"'{file_name}' reads as a generic administrative response and does not demonstrate that the "
            "reported problem was actually resolved at the reported location."
        )
    else:
        reason = (
            "The submitted evidence does not sufficiently match the original complaint's location/issue "
            "details or the evidence required for this category."
        )

    return EvidenceVerificationResult(
        valid=valid,
        relevance_score=int(relevance_score),
        missing_requirements=missing_requirements,
        reason=reason,
        confidence=0.6,
        source="HEURISTIC",
    )


def _image_to_data_uri(file_path: str) -> str | None:
    try:
        suffix = Path(file_path).suffix.lower().lstrip(".")
        mime = {"jpg": "jpeg", "jpeg": "jpeg", "png": "png", "webp": "webp"}.get(suffix)
        if not mime:
            return None
        data = Path(file_path).read_bytes()
        return f"data:image/{mime};base64,{base64.b64encode(data).decode()}"
    except Exception:  # noqa: BLE001
        return None


def verify_evidence(
    *, complaint_text: str, category: str | None, required_evidence: list[str],
    file_name: str, file_path: str, file_type: str, description: str | None,
) -> EvidenceVerificationResult:
    extracted_text = extract_document_text(file_path, file_type)

    settings = get_settings()
    if not settings.ai_enabled:
        return _heuristic_verify(
            complaint_text=complaint_text, category=category, required_evidence=required_evidence,
            file_name=file_name, description=description, extracted_text=extracted_text,
        )

    images = []
    if file_type.startswith("image/"):
        data_uri = _image_to_data_uri(file_path)
        if data_uri:
            images.append(data_uri)

    system_prompt = (
        "You are the AI Resolution Verifier for a government grievance platform. Compare the original "
        "citizen complaint against the officer's uploaded evidence (text extracted from a document, an "
        "attached image, and/or a written description). Decide whether the evidence actually demonstrates "
        "that the specific reported problem was resolved — location-specific, issue-specific proof. Generic "
        "administrative letters ('action initiated', 'noted for compliance') without concrete proof must be "
        "marked invalid. Return strict JSON: {\"valid\": bool, \"relevance_score\": int(0-100), "
        '"missing_requirements": [str], "reason": str, "confidence": float(0-1)}'
    )
    user_prompt = (
        f"Original complaint:\n{complaint_text}\n\n"
        f"Category: {category}\n"
        f"Required evidence for this category: {required_evidence}\n\n"
        f"Uploaded file name: {file_name}\n"
        f"Officer description: {description or '(none provided)'}\n"
        f"Extracted document text: {extracted_text[:3000] or '(none - not a text document, see attached image if any)'}"
    )

    try:
        result = structured_call(
            system_prompt=system_prompt, user_prompt=user_prompt,
            schema=EvidenceVerificationResult, images=images,
        )
        result.source = "LLM"
        return result
    except LLMUnavailable:
        return _heuristic_verify(
            complaint_text=complaint_text, category=category, required_evidence=required_evidence,
            file_name=file_name, description=description, extracted_text=extracted_text,
        )
