import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "").strip()
    RAZORPAY_KEY_ID: str = os.getenv("RAZORPAY_KEY_ID", "").strip()
    RAZORPAY_KEY_SECRET: str = os.getenv("RAZORPAY_KEY_SECRET", "").strip()
    PORT: int = int(os.getenv("PORT", 8000))
    ENVIRONMENT: str = os.getenv("ENVIRONMENT", "development").strip().lower()
    # Free mode is deliberately opt-in and is only valid outside production.
    DOWNLOAD_MODE: str = os.getenv("DOWNLOAD_MODE", "paid").strip().lower()
    FREE_TESTING_MODE: bool = os.getenv("FREE_TESTING_MODE", "false").strip().lower() in {"1", "true", "yes", "on"}

    @property
    def free_downloads_enabled(self) -> bool:
        return self.FREE_TESTING_MODE or self.DOWNLOAD_MODE == "free"

    @property
    def simulated_payments_enabled(self) -> bool:
        return self.free_downloads_enabled and self.ENVIRONMENT in {"development", "dev", "test", "testing"}

    @property
    def download_mode_label(self) -> str:
        return "free" if self.free_downloads_enabled else "paid"
    
    # Pricing in INR (Paise for Razorpay: 49 INR = 4900 Paise)
    RESUME_PRICE_INR: int = 49
    RESUME_PRICE_PAISE: int = 4900

settings = Settings()
