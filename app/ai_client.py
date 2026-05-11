import base64
import json
import re
from typing import Any

import httpx

from app.config import Settings
from app.models import PageImage, QuestionAnswer


class OpenAICompatibleClient:
    """Small client for Ollama, vLLM, LM Studio, or other OpenAI-style servers."""

    def __init__(self, settings: Settings):
        self.settings = settings

    async def ocr_image(self, page: PageImage) -> str:
        prompt = (
            "You are an OCR system for handwritten or printed exam answers. "
            "Transcribe the student's answer exactly, preserving question numbers. "
            "Return plain text only. Do not solve, grade, summarize, or add commentary."
        )
        content = [
            {"type": "text", "text": prompt},
            {
                "type": "image_url",
                "image_url": {
                    "url": f"data:{page.content_type};base64,{base64.b64encode(page.data).decode('ascii')}"
                },
            },
        ]
        return await self._chat(content)

    async def refine_question_answers(self, answers: list[QuestionAnswer]) -> list[QuestionAnswer]:
        if not answers:
            return []

        payload = [
            {"question_number": answer.question_number, "answer_text": answer.answer_text}
            for answer in answers
        ]
        prompt = (
            "Clean OCR artifacts in this exam answer extraction while preserving the student's wording. "
            "Do not solve, correct, grade, or invent missing content. "
            "Return strict JSON with this shape: "
            '{"questions":[{"question_number":"1","answer_text":"..."}]}. '
            f"Input JSON: {json.dumps({'questions': payload}, ensure_ascii=False)}"
        )

        response = await self._chat([{"type": "text", "text": prompt}])
        try:
            parsed = json.loads(_strip_json_fence(response))
            cleaned = parsed.get("questions", [])
            return [
                QuestionAnswer(
                    question_number=str(item["question_number"]).strip(),
                    answer_text=str(item["answer_text"]).strip(),
                )
                for item in cleaned
                if item.get("question_number") and item.get("answer_text")
            ] or answers
        except (json.JSONDecodeError, TypeError, KeyError):
            return answers

    async def _chat(self, content: list[dict[str, Any]]) -> str:
        url = self.settings.ai_base_url.rstrip("/") + "/chat/completions"
        body = {
            "model": self.settings.ai_model,
            "messages": [{"role": "user", "content": content}],
            "temperature": 0,
        }
        headers = {"Authorization": f"Bearer {self.settings.ai_api_key}"}

        async with httpx.AsyncClient(timeout=self.settings.ai_timeout_seconds) as client:
            response = await client.post(url, json=body, headers=headers)
            response.raise_for_status()
            data = response.json()
            return data["choices"][0]["message"]["content"].strip()


def _strip_json_fence(text: str) -> str:
    match = re.search(r"```(?:json)?\s*(.*?)\s*```", text, flags=re.DOTALL | re.IGNORECASE)
    return match.group(1) if match else text.strip()
