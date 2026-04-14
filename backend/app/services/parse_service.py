import requests
from fastapi import HTTPException

from app.core.config import settings

DOCUMENT_PARSE_URL = "https://api.upstage.ai/v1/document-digitization"


def call_document_parse(file_bytes: bytes, filename: str) -> dict:
    if not settings.upstage_api_key:
        raise HTTPException(status_code=500, detail="UPSTAGE_API_KEY가 설정되지 않았습니다.")

    headers = {
        "Authorization": f"Bearer {settings.upstage_api_key}"
    }

    files = {
        "document": (filename, file_bytes, "application/pdf")
    }

    data = {
        "ocr": "auto",
        "model": "document-parse"
    }

    try:
        response = requests.post(
            DOCUMENT_PARSE_URL,
            headers=headers,
            files=files,
            data=data,
            timeout=300,
        )
    except requests.RequestException as e:
        raise HTTPException(status_code=500, detail=f"Upstage Parse 요청 실패: {str(e)}")

    if response.status_code != 200:
        raise HTTPException(
            status_code=response.status_code,
            detail=f"Upstage Parse 오류: {response.text}"
        )

    return response.json()


def extract_text_from_parse_result(parse_result: dict) -> str:
    content = parse_result.get("content", {})
    text = content.get("text")
    html = content.get("html")

    if text and isinstance(text, str):
        return text

    if html and isinstance(html, str):
        return html

    elements = parse_result.get("elements", [])
    if elements and isinstance(elements, list):
        texts = []
        for element in elements:
            if isinstance(element, dict):
                maybe_text = element.get("text")
                if maybe_text:
                    texts.append(maybe_text)
        if texts:
            return "\n".join(texts)

    return ""