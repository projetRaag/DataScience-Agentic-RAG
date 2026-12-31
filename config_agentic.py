import os

from config import ROOT, LLM
from dotenv import load_dotenv


load_dotenv(ROOT / ".env")


AGENT_MODEL = LLM

DATABASE_PATH = (
    ROOT / "database" / "datascience.db"
)

TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")

WEB_MAX_RESULTS = 5

AGENT_RECURSION_LIMIT = 10

MAX_ITERATIONS = 5

MAX_SQL_ROWS = 100

AGENT_TIMEOUT = 60.0

AGENT_MAX_RETRIES = 3