import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    upstage_api_key: str | None = os.getenv("UPSTAGE_API_KEY")
    upstage_base_url: str = os.getenv("UPSTAGE_BASE_URL", "https://api.upstage.ai/v1")
    upstage_chat_model: str = os.getenv("UPSTAGE_CHAT_MODEL", "solar-pro3")


settings = Settings()