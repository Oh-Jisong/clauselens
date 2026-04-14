# ClauseLens

긴 문서를 업로드하면 문서를 구조적으로 파싱하고

애매한 표현 후보를 추출한 뒤

왜 애매한지와 어떤 점을 더 확인해야 하는지까지 정리해주는 문서 리뷰 서비스입니다.

ClauseLens는 단순 요약기가 아니라

약관·정책·안내문처럼 길고 복잡한 문서에서 **해석이 갈릴 수 있는 표현**을 찾아내고

그 표현이 실제로 왜 문제될 수 있는지 검토 가능한 형태로 보여주는 것을 목표로 합니다.

**프로젝트 정리 글 (Velog)**  
[![Velog](https://img.shields.io/badge/Velog-Read%20Post-20C997?logo=velog&logoColor=white)](https://velog.io/@songing/%EA%B8%B4-%EB%AC%B8%EC%84%9C-%EC%86%8D-%EC%95%A0%EB%A7%A4%ED%95%9C-%ED%91%9C%ED%98%84%EC%9D%84-%EC%B0%BE%EC%95%84%EC%A3%BC%EB%8A%94-%EC%84%9C%EB%B9%84%EC%8A%A4-ClauseLens-%EB%A7%8C%EB%93%A4%EA%B8%B0)

**프로젝트 정리 글 (LinkedIn)**  
[![LinkedIn](https://img.shields.io/badge/LinkedIn-Read%20Post-0A66C2?logo=linkedin&logoColor=white)](https://www.linkedin.com/feed/update/urn:li:activity:7449882644563124224/)

---

## 1. 프로젝트 소개

서비스를 이용하거나 정책 문서를 읽을 때 가장 어려운 점 중 하나는

내용이 길다는 것보다도 **중요한 조건이 모호하게 적혀 있다는 점**입니다.  

예를 들어 `“필요한 경우”, “운영상의 사유”, “관계 법령에 따라”, “위탁할 수 있습니다”` 같은 표현은 문서 안에서 자주 등장하지만, 

실제로는 적용 범위나 판단 기준이 명확하지 않아 사용자 입장에서 이해와 예측이 어렵습니다.

**ClauseLens**는 이런 문제를 줄이기 위해 다음과 같은 흐름으로 동작합니다.

1. 사용자가 PDF 문서를 업로드합니다.
2. Upstage Document Parse로 문서를 구조적으로 파싱합니다.
3. 파싱된 텍스트에서 애매한 표현 후보를 추출합니다.
4. Solar 기반 리뷰 단계에서 각 후보가 왜 애매한지, 어떤 정보가 더 필요한지, 어떤 질문을 던져야 하는지를 생성합니다.
5. 최종 결과를 프론트엔드 대시보드에서 카드 형태로 보여줍니다.

즉, 이 프로젝트는 “문서를 읽어주는 서비스”가 아니라

**문서의 애매함을 리뷰 가능한 형태로 바꿔주는 서비스**입니다.

---

## 2. 주요 기능

### 2.1 PDF 업로드
사용자는 약관, 개인정보처리방침, 공지문, 안내문 등의 PDF 문서를 업로드할 수 있습니다.

### 2.2 Upstage Document Parse 연동
업로드된 문서는 Upstage Document Parse API를 통해 구조적으로 파싱됩니다.  
이를 통해 일반적인 OCR 텍스트 추출보다 문단·조항·레이아웃 흐름을 더 잘 유지한 상태로 후속 분석을 진행할 수 있습니다.

### 2.3 애매한 표현 후보 추출
파싱된 텍스트에서 다음과 같은 패턴을 중심으로 애매한 표현 후보를 수집합니다.

- 필요한 경우
- 운영상의 사유
- 기술상의 사유
- 관계 법령
- 회사가 정하는
- 정한 바에 따릅니다
- 제한할 수 있습니다
- 변경할 수 있습니다
- 위탁할 수 있습니다
- 불가항력적 사유

또한 단순한 목적 조항이나 의미 없는 잡음 표현은 후보 단계에서 최대한 제외하도록 필터링합니다.

### 2.4 Solar 기반 리뷰 생성
후보로 추출된 표현은 Upstage Solar를 통해 다시 검토됩니다.  
이 단계에서는 각 후보에 대해 다음 정보를 생성합니다.

- 왜 애매한가
- 추가로 필요한 정보는 무엇인가
- 확인 질문은 무엇인가
- 심각도(severity)는 HIGH인지 MEDIUM인지

### 2.5 결과 대시보드
프론트엔드에서는 분석 결과를 카드 형태로 보여줍니다.

- 문서 유형
- 파일명
- 추출 텍스트 길이
- 총 리뷰 항목 수
- HIGH / MEDIUM 개수
- 애매한 표현 후보 목록
- 최종 리뷰 결과
- 필터 기능(전체 / HIGH / MEDIUM)
- JSON / Markdown 다운로드

---

## 3. 전체 구조

```text
사용자 PDF 업로드
→ FastAPI 백엔드
→ Upstage Document Parse
→ 파싱 텍스트 추출
→ 애매한 표현 후보 추출
→ Upstage Solar 리뷰 생성
→ 결과 JSON 반환
→ Next.js 프론트엔드 대시보드 표시
```

## 4. 기술 스택
**Backend**
- FastAPI
- Python
- requests
- python-dotenv
- OpenAI SDK (Upstage Solar 호출용)

**Frontend**
- Next.js
- TypeScript
- React

**AI / Document APIs**
- Upstage Document Parse
- Upstage Solar

---

## 5. 프로젝트 구조
```text
clauselens/
├─ backend/
│  ├─ app/
│  │  ├─ core/
│  │  │  └─ config.py
│  │  ├─ routers/
│  │  │  └─ analyze.py
│  │  ├─ services/
│  │  │  ├─ parse_service.py
│  │  │  ├─ candidate_service.py
│  │  │  └─ review_service.py
│  │  └─ main.py
│  ├─ requirements.txt
│  └─ .env
│
├─ frontend/
│  ├─ app/
│  │  └─ page.tsx
│  ├─ package.json
│  └─ ...
│
├─ test pdf/
└─ README.md
```

---

## 6. 백엔드 구성 설명

### `app/main.py`
FastAPI 애플리케이션 진입점입니다.  
CORS 설정과 라우터 등록을 담당합니다.

### `app/routers/analyze.py`
문서 업로드와 분석 API를 담당합니다.

주요 엔드포인트:
- `GET /api/health`
- `POST /api/analyze`

### `app/services/parse_service.py`
Upstage Document Parse API 호출을 담당합니다.

역할:
- 업로드된 PDF를 Upstage에 전달
- 응답 JSON 수신
- parse 결과에서 `text` / `html` / `elements` 기반 텍스트 추출

### `app/services/candidate_service.py`
파싱된 텍스트에서 애매한 표현 후보를 추출합니다.

역할:
- HTML/마크업 정리
- 문장 단위 분리
- 후보 표현 패턴 탐지
- 노이즈 제거
- 중복 제거
- `section title` 보조 추정
- 중요도 기반 정렬

### `app/services/review_service.py`
후보 표현을 Solar에 전달하여 최종 리뷰 결과를 생성합니다.

역할:
- 후보 목록을 Solar 입력 프롬프트로 변환
- Solar 응답을 JSON으로 파싱
- 저품질 결과 제거
- 중복 결과 제거
- HIGH / MEDIUM 정리

### `app/core/config.py`
환경변수 로드 및 설정 관리를 담당합니다.

---

## 7. 프론트엔드 구성 설명

### `frontend/app/page.tsx`
현재 단일 페이지 기반의 대시보드입니다.

주요 UI:
- PDF 업로드 영역
- 분석 시작 버튼
- JSON / Markdown 다운로드 버튼
- 분석 요약 카드
- Parse Preview 접기 / 펼치기
- 애매한 표현 후보 접기 / 펼치기
- 최종 리뷰 결과 카드
- severity 필터 버튼

---

## 8. API 동작 예시
`POST /api/analyze`

PDF 파일을 업로드하면 아래와 같은 구조의 JSON을 반환합니다.

```json
{
  "filename": "통신사 이용약관 동의.pdf",
  "file_size": 484644,
  "document_type": "업로드된 PDF 문서",
  "parse_preview": "...",
  "parse_text_length": 29674,
  "raw_keys": ["api", "content", "elements", "model", "ocr", "usage"],
  "candidate_items": [
    {
      "phrase": "필요한 경우",
      "source_sentence": "서비스 업그레이드 및 시스템 유지보수 등을 위해 필요한 경우 ..."
    }
  ],
  "summary": {
    "total_items": 6,
    "high": 4,
    "medium": 2
  },
  "items": [
    {
      "phrase": "필요한 경우",
      "source_sentence": "서비스 업그레이드 및 시스템 유지보수 등을 위해 필요한 경우 ...",
      "section_title": null,
      "ambiguity_reason": "판단 기준이 구체적으로 명시되어 있지 않습니다.",
      "missing_information": "적용 기준, 절차, 고지 방식",
      "review_question": "어떤 경우를 '필요한 경우'로 판단합니까?",
      "severity": "HIGH"
    }
  ]
}
```
---

## 9. 실행 방법

### 9.1 사전 준비
- Python 3.11+
- Node.js 18+
- npm
- Upstage API Key

### 9.2 백엔드 실행
```
cd backend
python -m venv .venv
```

**Windows CMD**
```
.venv\Scripts\activate
```

**Git Bash / bash**
```
source .venv/Scripts/activate
```

- 패키지 설치:
```
pip install -r requirements.txt
```

- .env 파일 생성:
```
UPSTAGE_API_KEY=YOUR_UPSTAGE_API_KEY
UPSTAGE_BASE_URL=https://api.upstage.ai/v1
UPSTAGE_CHAT_MODEL=solar-pro3
```

- 서버 실행:
```
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

- 확인:
```
http://localhost:8000/docs
```

### 9.3 프론트엔드 실행
```bash
cd frontend
npm install
npm run dev
```

- 확인:
```
http://localhost:3000
```

---

## 10. 개발 과정에서 했던 핵심 개선

이 프로젝트는 단순히 Parse와 LLM을 한 번 연결하는 수준에서 끝나지 않고, 결과 품질을 높이기 위해 아래와 같은 개선을 거쳤습니다.

### 10.1 후보 품질 개선

초기에는 목적 조항이나 긴 문장 전체가 후보로 잡히는 문제가 있었습니다.  
이를 줄이기 위해 다음을 추가했습니다.

- 너무 긴 `phrase` 제거
- 목적/정의 조항 감점
- `section title` 보조 추정
- 유사 후보 중복 제거
- 문장 길이 기반 필터
- 권리/의무/제한 관련 조항 가중치 부여

### 10.2 리뷰 품질 개선

초기 Solar 리뷰는 HIGH가 과도하게 많이 나오는 문제가 있었습니다.  
이를 줄이기 위해 프롬프트를 보수적으로 조정했습니다.

- HIGH는 제한/변경/위탁/법령 예외 등 직접 영향 큰 경우만
- 목적 조항, 선언적 문구는 MEDIUM 또는 제외
- 결과 최대 6개로 제한
- 저품질 결과 후처리

### 10.3 UI 개선

초기 화면은 단순 결과 출력 수준이었지만, 현재는 다음 기능을 추가했습니다.

- 결과 요약 카드
- Parse Preview 접기/펼치기
- 후보 목록 접기/펼치기
- HIGH / MEDIUM 필터
- JSON 다운로드
- Markdown 다운로드

---

## 11. 현재 한계

현재 버전은 MVP 단계이기 때문에 몇 가지 한계가 있습니다.

첫째, 후보 추출이 여전히 일부 규칙 기반에 의존하기 때문에 문서 유형에 따라 과잉 탐지나 누락이 생길 수 있습니다.

둘째, `section title` 추정이 완전하지 않기 때문에 모든 결과에 섹션 정보가 붙지는 않습니다.

셋째, 현재는 단일 문서 업로드와 단일 분석 흐름에 집중하고 있어, 다중 문서 비교나 버전 간 비교 기능은 아직 없습니다.

넷째, 리뷰 결과 품질은 Solar 프롬프트와 후보 추출 품질에 영향을 받기 때문에 후속 튜닝 여지가 남아 있습니다.

---

## 12. 향후 확장 방향

다음 단계로 확장한다면 아래 기능을 추가할 수 있습니다.

- 후보 추출 품질 추가 개선
- `section title` 추출 정확도 향상
- 문서 유형 자동 분류
- 여러 문서 간 비교 분석
- 문서 버전 차이 기반 모호성 변화 탐지
- 하이라이트 기반 원문 연동 UI
- 분석 히스토리 저장

---

## 13. 프로젝트 의의

ClauseLens는 단순한 PDF 요약기가 아니라,  
문서를 **검토 가능한 대상**으로 바꾸는 데 초점을 둔 프로젝트입니다.

특히 다음 점에서 의미가 있습니다.

- Upstage Document Parse를 이용해 복잡한 문서를 구조적으로 읽는다.
- 규칙 기반 후보 추출과 Solar 기반 리뷰를 결합해 실제 검토 흐름을 만든다.
- 최종 결과를 사용자 관점에서 해석 가능한 카드 UI로 제공한다.
- 긴 문서의 “내용 전체”가 아니라 “애매한 표현”이라는 구체적인 문제를 겨냥한다.

---

## 14. 데모 포인트

이 프로젝트를 시연할 때는 아래 순서가 가장 자연스럽습니다.

1. PDF 업로드
2. Parse 결과 요약 확인
3. 후보 표현 목록 확인
4. 최종 리뷰 결과 확인
5. HIGH 필터로 중요한 항목만 보기
6. JSON / Markdown 다운로드

이 흐름으로 보여주면, 단순 Parse 데모가 아니라 **실제 문서 리뷰 서비스**처럼 보이게 됩니다.

---

## 15. Summary

ClauseLens는 다음과 같은 흐름을 가진 문서 리뷰 서비스입니다.

- PDF 업로드
- Upstage Document Parse
- 애매한 표현 후보 추출
- Solar 기반 모호성 리뷰
- 결과 대시보드 및 다운로드

긴 문서의 핵심을 요약하는 것이 아니라,  
**해석이 갈릴 수 있는 표현을 구조적으로 찾아내고 검토 가능한 질문으로 바꾸는 것**이 이 프로젝트의 핵심입니다.
