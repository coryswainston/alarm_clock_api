import os

from dotenv import load_dotenv

load_dotenv()

TP_USERNAME = os.getenv("TP_USERNAME", "")
TP_PASSWORD = os.getenv("TP_PASSWORD", "")
