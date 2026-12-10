import os
from dotenv import load_dotenv

load_dotenv()
APP_NAME = os.getenv("APP_NAME", "Planner API")
DATABASE_URL = os.getenv("DATABASE_URL", "memory://")
SECRET_KEY = os.getenv("SECRET_KEY", "dev-only-change-me")
