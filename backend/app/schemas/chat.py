from pydantic import BaseModel


class ChatAssistRequest(BaseModel):
    conversation_text: str


class ChatAssistResponse(BaseModel):
    category: str
    category_label: str
    confidence: float
    missing_information: list[str]
    ready_to_submit: bool
    reply: str
