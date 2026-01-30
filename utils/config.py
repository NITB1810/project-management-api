from pydantic_settings import BaseSettings


class Settings(BaseSettings):

    SECRET_KEY: str = "asdfghjkl"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    DATABASE_URL: str =  "mysql+pymysql://root@localhost:3306/patient_db"

    class Config:
        env_file = ".env"

settings = Settings()

