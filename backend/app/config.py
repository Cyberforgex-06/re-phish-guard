import os
from functools import lru_cache


class Settings:
    # --- Groq (link safety checker) ---
    GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")
    GROQ_MODEL: str = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
    HEURISTIC_WEIGHT: float = float(os.getenv("HEURISTIC_WEIGHT", "0.5"))
    LLM_WEIGHT: float = float(os.getenv("LLM_WEIGHT", "0.5"))

    # --- Flutterwave (payments) ---
    # Get test keys free at https://dashboard.flutterwave.com/ (sandbox mode)
    FLW_SECRET_KEY: str = os.getenv("FLW_SECRET_KEY", "")
    FLW_PUBLIC_KEY: str = os.getenv("FLW_PUBLIC_KEY", "")
    FLW_BASE_URL: str = "https://api.flutterwave.com/v3"

    # Where Flutterwave should send the buyer back to after payment
    PAYMENT_REDIRECT_URL: str = os.getenv(
        "PAYMENT_REDIRECT_URL", "http://localhost:5173/payment-complete"
    )

    ALLOWED_ORIGINS: list[str] = os.getenv("ALLOWED_ORIGINS", "*").split(",")


@lru_cache
def get_settings() -> Settings:
    return Settings()
