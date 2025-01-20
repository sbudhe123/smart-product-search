from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from agents.retail_agent import RetailAgent
from schemas import QueryResponse, HealthResponse
from utils.text import is_greeting, is_thanks
from utils.logger import get_logger
from config import config

logger = get_logger(__name__)

app = FastAPI(title="Smart Product Search", version="1.0.0")

app.mount("/frontend", StaticFiles(directory="frontend"), name="frontend")

app.add_middleware(
    CORSMiddleware,
    allow_origins=config.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

agent: RetailAgent = None


@app.get("/")
def home():
    return FileResponse("frontend/index.html")


@app.get("/health", response_model=HealthResponse)
def health():
    return HealthResponse(
        status="ok",
        agent_loaded=agent is not None,
        model=config.embedding_model if agent else None
    )


@app.get("/query", response_model=QueryResponse)
def query(q: str):
    global agent

    if agent is None:
        logger.info("Cold start — loading RetailAgent")
        agent = RetailAgent()

    if is_greeting(q):
        return QueryResponse(answer=(
            "Hi! I'm your Smart Product Search assistant.\n\n"
            "Try asking:\n"
            "• Dinner ideas\n"
            "• Popular snacks\n"
            "• Gluten-free options\n"
            "• Products for kids\n\n"
            "How can I help you today?"
        ))

    if is_thanks(q):
        return QueryResponse(answer="You're welcome!")

    try:
        result = agent.run(q)
    except Exception as e:
        logger.error("Agent error: %s", e)
        return QueryResponse(answer="Internal error. Please try again.")

    if isinstance(result, dict) and "answer" in result:
        return QueryResponse(answer=result["answer"])

    return QueryResponse(answer="No results found.")
