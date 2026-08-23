from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.ai.classify import classify_complaint
from app.db.session import get_db
from app.schemas.chat import ChatAssistRequest, ChatAssistResponse

router = APIRouter(prefix="/api/chat", tags=["chat"])

READY_CONFIDENCE_THRESHOLD = 0.4


def _label(category: str) -> str:
    if category == "UNCLASSIFIED":
        return "Uncategorised"
    return " ".join(w.capitalize() for w in category.split("_"))


@router.post("/assist", response_model=ChatAssistResponse)
def chat_assist(payload: ChatAssistRequest, db: Session = Depends(get_db)):
    """Conversational front-end for the same classifier the main complaint
    form uses — this is a chat-shaped way to compose a grievance, not a
    general-purpose assistant. No data is persisted here; the chat widget
    calls POST /api/grievances separately once the citizen confirms."""
    result = classify_complaint(db, payload.conversation_text)
    ready = result.category != "UNCLASSIFIED" and result.confidence >= READY_CONFIDENCE_THRESHOLD
    label = _label(result.category)

    if result.category == "UNCLASSIFIED":
        reply = (
            "I couldn't quite match this to a known category yet — could you tell me a bit more "
            "about what happened, and where?"
        )
    elif result.missing_information:
        reply = (
            f"This sounds like a {label} issue. To route it properly, I still need: "
            + "; ".join(result.missing_information)
        )
    else:
        reply = (
            f"This sounds like a {label} issue (I'm about {round(result.confidence * 100)}% confident). "
            "If you've mentioned where this happened, I'm ready to submit this as a grievance whenever you are."
        )

    return ChatAssistResponse(
        category=result.category, category_label=label, confidence=result.confidence,
        missing_information=result.missing_information, ready_to_submit=ready, reply=reply,
    )
