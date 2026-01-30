import os
from dotenv import load_dotenv

load_dotenv("env")

DATABASE_URL = os.getenv("DATABASE_URL")
JWT_SECRET = os.getenv("JWT_SECRET")
