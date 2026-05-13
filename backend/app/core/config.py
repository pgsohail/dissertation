from pydantic import BaseModel
import os


class Settings(BaseModel):
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./app.db")
    JWT_SECRET: str = os.getenv("JWT_SECRET", "dev-secret-change-me")
    JWT_ALG: str = os.getenv("JWT_ALG", "HS256")
    JWT_EXPIRES_MIN: int = int(os.getenv("JWT_EXPIRES_MIN", "720"))
    # Dev frontend may be opened via localhost or 127.0.0.1
    CORS_ORIGINS: list[str] = os.getenv(
        "CORS_ORIGINS", "http://127.0.0.1:5173,http://localhost:5173"
    ).split(",")

    DATA_DIR: str = os.getenv("DATA_DIR", os.path.abspath("../data"))
    MODELS_DIR: str = os.getenv("MODELS_DIR", os.path.abspath("./models"))


settings = Settings()

