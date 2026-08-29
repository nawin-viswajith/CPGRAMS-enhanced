"""Thin wrapper around the OpenAI structured-output call. Every caller MUST
be prepared for this to raise — the project rule is "AI failure -> fallback
to a deterministic/heuristic decision, never invent" (PROMPT.md #36)."""

import json
from typing import TypeVar

from pydantic import BaseModel

from app.config import get_settings

T = TypeVar("T", bound=BaseModel)


class LLMUnavailable(Exception):
    pass


def structured_call(*, system_prompt: str, user_prompt: str, schema: type[T], images: list[str] | None = None) -> T:
    settings = get_settings()
    if not settings.ai_enabled:
        raise LLMUnavailable("No OpenAI or Azure OpenAI credentials configured")

    content: list[dict] = [{"type": "text", "text": user_prompt}]
    for image_data_uri in images or []:
        content.append({"type": "image_url", "image_url": {"url": image_data_uri}})

    try:
        if settings.uses_azure_openai:
            from openai import AzureOpenAI

            client = AzureOpenAI(
                api_key=settings.azure_api_key,
                azure_endpoint=settings.azure_endpoint,
                api_version=settings.azure_api_version,
            )
            model = settings.azure_deployment_name
        else:
            from openai import OpenAI

            client = OpenAI(api_key=settings.openai_api_key)
            model = settings.openai_model

        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": content if images else user_prompt},
            ],
            response_format={"type": "json_object"},
            timeout=20,
        )
        raw = response.choices[0].message.content or "{}"
        data = json.loads(raw)
        return schema.model_validate(data)
    except Exception as exc:  # noqa: BLE001 - any LLM/network/parse failure must fall back safely
        raise LLMUnavailable(str(exc)) from exc
