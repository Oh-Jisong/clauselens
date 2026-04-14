from fastapi import APIRouter, File, UploadFile, HTTPException

from app.services.parse_service import call_document_parse, extract_text_from_parse_result
from app.services.candidate_service import extract_candidate_items
from app.services.review_service import review_candidate_items

router = APIRouter(tags=["analyze"])


@router.get("/health")
def health_check():
    return {"status": "ok"}


@router.post("/analyze")
async def analyze_document(file: UploadFile = File(...)):
    if not file.filename:
        raise HTTPException(status_code=400, detail="파일 이름이 없습니다.")

    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="PDF 파일만 업로드할 수 있습니다.")

    file_bytes = await file.read()
    file_size = len(file_bytes)

    parse_result = call_document_parse(file_bytes=file_bytes, filename=file.filename)
    extracted_text = extract_text_from_parse_result(parse_result)

    preview_text = extracted_text[:1500] if extracted_text else ""
    candidate_items = extract_candidate_items(extracted_text, max_items=10)
    review_items = review_candidate_items(candidate_items)

    high_count = sum(1 for item in review_items if item["severity"] == "HIGH")
    medium_count = sum(1 for item in review_items if item["severity"] == "MEDIUM")

    return {
        "filename": file.filename,
        "file_size": file_size,
        "document_type": "업로드된 PDF 문서",
        "parse_preview": preview_text,
        "parse_text_length": len(extracted_text),
        "raw_keys": list(parse_result.keys()),
        "candidate_items": candidate_items,
        "summary": {
            "total_items": len(review_items),
            "high": high_count,
            "medium": medium_count,
        },
        "items": review_items,
    }