from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # Database
    DATABASE_URL: str

    # JWT
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_HOURS: int = 24

    # Subscription
    TRIAL_DAYS: int = 30
    GROQ_API_KEY: str
    # Groq retires models from time to time — check https://console.groq.com/docs/models
    AI_MODEL: str = "openai/gpt-oss-120b"

    # Admin panel: comma-separated phone numbers that get admin access.
    ADMIN_PHONES: str = ""

    # Subscription renewal (manual bKash/Nagad payment, approved by admin)
    PAYMENT_NUMBER: str = ""          # number shops send money to
    PLAN_PRICE_1M: int = 300          # taka
    PLAN_PRICE_6M: int = 1500
    PLAN_PRICE_12M: int = 2800

    # Demo mode: "Try demo" on the login page creates a throwaway shop with sample data
    DEMO_ENABLED: bool = True
    DEMO_TTL_HOURS: int = 24          # demo shops are deleted after this
    DEMO_MAX_ACTIVE: int = 300        # demo shops kept at once; beyond this the oldest is recycled
    DEMO_PER_IP_PER_HOUR: int = 5     # demo shops one visitor (IP) can create per hour

    # Log every SQL statement (debug only)
    SQL_ECHO: bool = False

    # Shop timezone, used to decide which day a sale belongs to in reports.
    SHOP_TIMEZONE: str = "Asia/Dhaka"

    # Public address of the site, used in the sitemap and robots.txt (no trailing slash).
    SITE_URL: str = "https://banglaposai-1.onrender.com"

    @property
    def admin_phones(self) -> set[str]:
        return {p.strip() for p in self.ADMIN_PHONES.split(",") if p.strip()}

    @property
    def plan_prices(self) -> dict[int, int]:
        """months -> price in taka"""
        return {1: self.PLAN_PRICE_1M, 6: self.PLAN_PRICE_6M, 12: self.PLAN_PRICE_12M}

    @property
    def async_database_url(self) -> str:
        return self.DATABASE_URL.replace("postgresql://", "postgresql+asyncpg://").replace("?pgbouncer=true", "")
    class Config:
        env_file = ".env"

settings = Settings()