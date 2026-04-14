from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers.analyze import router as analyze_router

app = FastAPI(
    title="ClauseLens API",
    version="0.1.0",
    description="Document ambiguity review backend"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 개발 단계용
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(analyze_router, prefix="/api")


@app.get("/")
def read_root():
    return {"message": "ClauseLens backend is running"}