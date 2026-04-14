import json
from typing import List, Dict, Any

from fastapi import HTTPException
from openai import OpenAI

from app.core.config import settings


def _build_review_prompt(candidate_items: List[Dict[str, str]]) -> str:
    candidate_json = json.dumps(candidate_items, ensure_ascii=False, indent=2)

    return f"""
당신은 약관, 개인정보처리방침, 공지문, 안내문을 검토하는 문서 리뷰어입니다.

입력으로 애매한 표현 후보 목록이 주어집니다.
후보 중에서 실제로 검토 가치가 높은 표현만 선별하세요.

핵심 원칙:
1. 이용자의 권리, 의무, 서비스 제한, 서비스 중지, 서비스 변경, 개인정보 위탁/제공, 법령 예외 적용과 직접 연결되는 표현을 우선합니다.
2. 단순 목적 조항, 정의 조항, 선언적 문구는 기본적으로 제외하거나 중요도가 낮으면 MEDIUM으로만 분류합니다.
3. 같은 의미의 후보가 중복되면 더 짧고 핵심적인 표현 하나만 남기세요.
4. 너무 일반적이거나 실질적 영향이 약한 후보는 제거하세요.
5. 결과는 최대 6개까지만 반환하세요.

severity 기준:
- HIGH:
  - 서비스 이용 제한, 중지, 변경, 거부, 위탁, 법령 예외, 정보 제공 범위 등
    이용자에게 직접적 영향이 큰 경우
  - 판단 기준이나 조건이 불명확해서 실제 적용 범위가 넓게 해석될 수 있는 경우
- MEDIUM:
  - 다소 추상적이지만 직접적 제한이나 권리 변화까지는 아닌 경우
  - 목적 조항, 일반 선언, 외부 문서 참조 조항처럼 보조적 성격이 강한 경우

출력 규칙:
- 반드시 JSON만 출력하세요.
- code fence를 쓰지 마세요.
- 아래 형식을 정확히 따르세요.
- 각 항목에는 다음 키가 모두 있어야 합니다:
  phrase
  source_sentence
  section_title
  ambiguity_reason
  missing_information
  review_question
  severity

출력 형식:
{{
  "items": [
    {{
      "phrase": "문구",
      "source_sentence": "원문 문장",
      "section_title": "섹션 제목 또는 null",
      "ambiguity_reason": "왜 애매한지",
      "missing_information": "무슨 정보가 더 필요한지",
      "review_question": "확인이 필요한 질문",
      "severity": "HIGH"
    }}
  ]
}}

좋은 결과 예시:
- "필요한 경우"
- "운영상의 사유"
- "관계 법령"
- "위탁할 수 있습니다"
- "변경할 수 있습니다"

제외 또는 낮은 우선순위 예시:
- "기타 제반 사항"
- "목적으로 합니다"
- 단순 정의 문구
- 의미 없는 긴 문장 전체

입력 후보:
{candidate_json}
""".strip()


def _safe_parse_json(text: str) -> Dict[str, Any]:
    text = text.strip()

    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end != -1 and end > start:
        text = text[start:end + 1]

    try:
        return json.loads(text)
    except json.JSONDecodeError as e:
        raise HTTPException(
            status_code=500,
            detail=f"Solar 응답 JSON 파싱 실패: {str(e)} | raw={text[:500]}"
        )


def _normalize_item(item: Dict[str, Any]) -> Dict[str, str]:
    phrase = str(item.get("phrase", "")).strip()
    source_sentence = str(item.get("source_sentence", "")).strip()
    section_title = item.get("section_title")
    ambiguity_reason = str(item.get("ambiguity_reason", "")).strip()
    missing_information = str(item.get("missing_information", "")).strip()
    review_question = str(item.get("review_question", "")).strip()
    severity = str(item.get("severity", "MEDIUM")).strip().upper()

    if severity not in {"HIGH", "MEDIUM"}:
        severity = "MEDIUM"

    return {
        "phrase": phrase,
        "source_sentence": source_sentence,
        "section_title": section_title,
        "ambiguity_reason": ambiguity_reason,
        "missing_information": missing_information,
        "review_question": review_question,
        "severity": severity,
    }


def _is_low_value_item(item: Dict[str, str]) -> bool:
    phrase = item["phrase"]
    sentence = item["source_sentence"]

    low_value_phrases = {
        "기타 제반 사항",
        "기타 필요한 사항",
        "기타 사항",
        "목적으로 합니다",
        "정함을 목적",
        "규정함을 목적",
    }

    if phrase in low_value_phrases:
        return True

    if len(phrase) > 35:
        return True

    if "목적" in sentence and item["severity"] != "HIGH":
        return True

    return False


def _dedupe_review_items(items: List[Dict[str, str]]) -> List[Dict[str, str]]:
    results: List[Dict[str, str]] = []
    seen = set()

    for item in items:
        phrase = item["phrase"].strip()
        sentence = item["source_sentence"].strip()

        key = (phrase, sentence)
        if key in seen:
            continue

        duplicate = False
        for existing in results:
            e_phrase = existing["phrase"]
            e_sentence = existing["source_sentence"]

            # 같은 문장에 phrase만 조금 다른 경우 더 짧은 쪽 선호
            if sentence == e_sentence and (phrase in e_phrase or e_phrase in phrase):
                duplicate = True
                break

        if duplicate:
            continue

        seen.add(key)
        results.append(item)

    return results


def review_candidate_items(candidate_items: List[Dict[str, str]]) -> List[Dict[str, str]]:
    if not settings.upstage_api_key:
        raise HTTPException(status_code=500, detail="UPSTAGE_API_KEY가 설정되지 않았습니다.")

    if not candidate_items:
        return []

    client = OpenAI(
        api_key=settings.upstage_api_key,
        base_url=settings.upstage_base_url,
    )

    prompt = _build_review_prompt(candidate_items)

    try:
        response = client.chat.completions.create(
            model=settings.upstage_chat_model,
            messages=[
                {
                    "role": "system",
                    "content": "You are a precise legal/policy ambiguity reviewer. Output strict JSON only."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.1,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Solar 호출 실패: {str(e)}")

    content = response.choices[0].message.content or ""
    parsed = _safe_parse_json(content)

    raw_items = parsed.get("items", [])
    if not isinstance(raw_items, list):
        raise HTTPException(
            status_code=500,
            detail="Solar 응답 형식이 올바르지 않습니다. items가 list가 아닙니다."
        )

    normalized_items: List[Dict[str, str]] = []
    for raw in raw_items:
        if not isinstance(raw, dict):
            continue

        item = _normalize_item(raw)

        if not item["phrase"] or not item["source_sentence"]:
            continue

        if _is_low_value_item(item):
            continue

        normalized_items.append(item)

    deduped_items = _dedupe_review_items(normalized_items)

    # HIGH 먼저, 그다음 MEDIUM
    deduped_items.sort(
        key=lambda x: (
            0 if x["severity"] == "HIGH" else 1,
            len(x["phrase"]),
        )
    )

    return deduped_items[:6]