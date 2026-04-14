import re
from typing import List, Dict, Optional, Tuple


# 1) 애매한 표현 후보 패턴
# - 너무 넓지 않게, 실제 검토 가치가 높은 표현 위주로 구성
AMBIGUOUS_PATTERNS = [
    r"필요한 경우",
    r"운영상의 사유",
    r"기술상의 사유",
    r"관계 법령",
    r"회사[가-힣\s]*정하는",
    r"정한 바에 따릅니다",
    r"제한할 수 있습니다",
    r"제한될 수 있습니다",
    r"변경할 수 있습니다",
    r"중지될 수 있습니다",
    r"위탁할 수 있습니다",
    r"불가항력적 사유",
    r"기타\s*[가-힣\s]{0,12}사유",
    r"기타\s*[가-힣\s]{0,12}목적",
]

# 2) 섹션/조항 제목 후보
SECTION_PATTERNS = [
    r"제\s*\d+\s*장\s*\([^)]+\)",
    r"제\s*\d+\s*조\s*\([^)]+\)",
]

# 3) 사실상 잡음으로 보는 표현
NOISE_PHRASES = {
    "기타 제반 사항",
    "기타 필요한 사항",
    "기타 사항",
    "정함을 목적",
    "규정함을 목적",
    "목적으로 합니다",
    "서비스를 말합니다",
    "정보를 말합니다",
    "자를 말합니다",
}

# 4) 목적/정의 조항에서만 자주 나오는 저품질 패턴
LOW_SIGNAL_PATTERNS = [
    r"목적",
    r"정의",
    r"말합니다",
    r"의미합니다",
]

# 5) 권리·의무·제한에 직접 영향 큰 키워드
HIGH_IMPACT_KEYWORDS = [
    "제한",
    "중지",
    "변경",
    "위탁",
    "제공",
    "거부",
    "이용할 수 없습니다",
    "사용할 수 없습니다",
    "관계 법령",
    "개인정보",
    "필요한 경우",
]

# 6) 보조 점수 키워드
MEDIUM_IMPACT_KEYWORDS = [
    "운영상의 사유",
    "기술상의 사유",
    "회사가 정하는",
    "정한 바",
    "불가항력적 사유",
]

MIN_SENTENCE_LENGTH = 18
MAX_SENTENCE_LENGTH = 280
MAX_PHRASE_LENGTH = 30
DEFAULT_MAX_ITEMS = 8


def clean_parse_text(parse_text: str) -> str:
    """
    Parse 결과의 HTML 비슷한 마크업을 문장 추출하기 좋은 텍스트로 정리
    """
    text = parse_text
    text = re.sub(r"<br\s*/?>", "\n", text)
    text = re.sub(r"</p>", "\n", text)
    text = re.sub(r"</h\d>", "\n", text)
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"&nbsp;", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def split_sentences(text: str) -> List[str]:
    """
    약관/정책 문서를 위한 느슨한 문장 분리
    """
    rough = re.split(r"(?<=[.!?다])\s+", text)
    return [normalize_text(s) for s in rough if normalize_text(s)]


def normalize_text(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def normalize_phrase(phrase: str) -> str:
    phrase = normalize_text(phrase)
    phrase = re.sub(r"^[\-\•·\d\.\)\(①②③④⑤⑥⑦⑧⑨⑩]+\s*", "", phrase)
    phrase = phrase.strip(" ,.;:()[]{}\"'")
    return phrase


def find_section_title(sentence: str) -> Optional[str]:
    for pattern in SECTION_PATTERNS:
        match = re.search(pattern, sentence)
        if match:
            return normalize_text(match.group(0))
    return None


def shorten_phrase(phrase: str) -> str:
    """
    잡힌 phrase를 핵심 표현만 남기도록 축약
    """
    phrase = normalize_phrase(phrase)

    important_units = [
        "필요한 경우",
        "운영상의 사유",
        "기술상의 사유",
        "관계 법령",
        "회사가 정하는",
        "정한 바에 따릅니다",
        "제한할 수 있습니다",
        "제한될 수 있습니다",
        "변경할 수 있습니다",
        "중지될 수 있습니다",
        "위탁할 수 있습니다",
        "불가항력적 사유",
    ]

    for unit in important_units:
        if unit in phrase:
            return unit

    if len(phrase) > MAX_PHRASE_LENGTH:
        return phrase[:MAX_PHRASE_LENGTH].strip()

    return phrase


def is_noise_phrase(phrase: str, sentence: str) -> bool:
    phrase = normalize_phrase(phrase)
    sentence = normalize_text(sentence)

    if len(phrase) < 2:
        return True

    if len(phrase) > MAX_PHRASE_LENGTH:
        return True

    if phrase in NOISE_PHRASES:
        return True

    if re.fullmatch(r"[0-9①②③④⑤⑥⑦⑧⑨⑩\.\-\(\)\s]+", phrase):
        return True

    # 조문 번호 그 자체는 제외
    if re.fullmatch(r"제\s*\d+\s*(조|장)", phrase):
        return True

    # 문장이 너무 짧거나 너무 길면 품질 낮음
    if len(sentence) < MIN_SENTENCE_LENGTH or len(sentence) > MAX_SENTENCE_LENGTH:
        return True

    # 의미 없는 설명 문장 제외
    if any(re.search(p, sentence) for p in LOW_SIGNAL_PATTERNS) and not any(
        k in sentence for k in HIGH_IMPACT_KEYWORDS
    ):
        return True

    return False


def sentence_quality_score(sentence: str) -> int:
    """
    문장 자체의 리뷰 가치 점수
    """
    score = 0

    # 너무 짧거나 긴 문장은 불리
    if 30 <= len(sentence) <= 180:
        score += 2
    elif 18 <= len(sentence) <= 240:
        score += 1

    # 권리/제한/변경/위탁 문맥 우대
    for kw in HIGH_IMPACT_KEYWORDS:
        if kw in sentence:
            score += 3

    for kw in MEDIUM_IMPACT_KEYWORDS:
        if kw in sentence:
            score += 1

    # 목적 조항/정의 조항은 감점
    if "목적" in sentence:
        score -= 2
    if "정의" in sentence:
        score -= 1
    if "말합니다" in sentence:
        score -= 1

    # 개인정보 관련은 중요도 가산
    if "개인정보" in sentence:
        score += 2

    return score


def phrase_score(phrase: str, sentence: str) -> int:
    score = 0

    for kw in HIGH_IMPACT_KEYWORDS:
        if kw in phrase or kw in sentence:
            score += 3

    for kw in MEDIUM_IMPACT_KEYWORDS:
        if kw in phrase or kw in sentence:
            score += 1

    # 짧고 또렷한 phrase 선호
    if 4 <= len(phrase) <= 16:
        score += 2
    elif 17 <= len(phrase) <= 24:
        score += 1

    # 잡음 표현은 감점
    if "기타" in phrase and len(phrase) > 18:
        score -= 2

    return score


def is_similar_phrase(a: str, b: str) -> bool:
    """
    유사 phrase 중복 제거용
    """
    a = normalize_phrase(a)
    b = normalize_phrase(b)

    if a == b:
        return True

    if a in b or b in a:
        return True

    return False


def dedupe_candidates(items: List[Dict]) -> List[Dict]:
    """
    phrase + sentence 중복 제거, 유사 phrase도 일부 합치기
    """
    results: List[Dict] = []

    for item in items:
        phrase = normalize_phrase(item.get("phrase", ""))
        sentence = normalize_text(item.get("source_sentence", ""))

        duplicated = False
        for existing in results:
            existing_phrase = normalize_phrase(existing.get("phrase", ""))
            existing_sentence = normalize_text(existing.get("source_sentence", ""))

            # 같은 문장 안에서 phrase만 조금 다른 중복 후보 제거
            if sentence == existing_sentence and is_similar_phrase(phrase, existing_phrase):
                duplicated = True
                break

            # phrase와 sentence가 완전히 같은 경우
            if phrase == existing_phrase and sentence == existing_sentence:
                duplicated = True
                break

        if not duplicated:
            results.append(item)

    return results


def collect_candidates_from_sentence(sentence: str) -> List[Tuple[str, str]]:
    """
    한 문장에서 여러 패턴이 잡히면 후보를 모두 수집
    """
    found: List[Tuple[str, str]] = []

    for pattern in AMBIGUOUS_PATTERNS:
        matches = list(re.finditer(pattern, sentence))
        for match in matches:
            raw_phrase = match.group(0).strip()
            phrase = shorten_phrase(raw_phrase)

            if not phrase:
                continue

            found.append((phrase, sentence))

    return found


def extract_candidate_items(parse_text: str, max_items: int = DEFAULT_MAX_ITEMS) -> List[Dict]:
    cleaned_text = clean_parse_text(parse_text)
    sentences = split_sentences(cleaned_text)

    raw_results: List[Dict] = []

    for sentence in sentences:
        section_title = find_section_title(sentence)
        sentence_candidates = collect_candidates_from_sentence(sentence)

        for phrase, source_sentence in sentence_candidates:
            if is_noise_phrase(phrase, source_sentence):
                continue

            score = phrase_score(phrase, source_sentence) + sentence_quality_score(source_sentence)

            # 점수가 너무 낮으면 버림
            if score < 2:
                continue

            raw_results.append(
                {
                    "phrase": phrase,
                    "source_sentence": source_sentence,
                    "section_title": section_title,
                    "score": score,
                }
            )

    deduped = dedupe_candidates(raw_results)

    # 점수 높은 순 + 문장 길이 적당한 순
    deduped.sort(
        key=lambda x: (
            -x.get("score", 0),
            abs(len(x.get("source_sentence", "")) - 90),
        )
    )

    final_items: List[Dict] = []
    for item in deduped[:max_items]:
        final_items.append(
            {
                "phrase": item["phrase"],
                "source_sentence": item["source_sentence"],
                "section_title": item.get("section_title"),
            }
        )

    return final_items