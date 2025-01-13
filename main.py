from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from agents.retail_agent import RetailAgent

app = FastAPI(title="Smart Product Search")

app.mount("/frontend", StaticFiles(directory="frontend"), name="frontend")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Lazy-load agent on first request to keep startup fast
agent = None


@app.get("/")
def home():
    return FileResponse("frontend/index.html")


@app.get("/query")
def query(q: str):

    global agent

    if agent is None:
        print("Loading RetailAgent...")
        agent = RetailAgent()

    q_lower = q.lower().strip()
    words = q_lower.split()

    greetings = ["hi", "hello", "hey"]

    if any(g == w for g in greetings for w in words):
        return {
            "answer": (
                "Hi! I'm your Smart Product Search assistant.\n\n"
                "Try asking:\n"
                "• Dinner ideas\n"
                "• Popular snacks\n"
                "• Fruits under $5\n"
                "• Product recommendations\n\n"
                "How can I help you today?"
            )
        }

    if "thank" in q_lower:
        return {"answer": "You're welcome!"}

    try:
        result = agent.run(q)
    except Exception as e:
        print("AGENT ERROR:", e)
        return {"answer": "Internal error. Please try again."}

    if isinstance(result, str):
        return {"answer": result}

    if isinstance(result, dict) and "answer" in result:
        return {"answer": result["answer"]}

    if not isinstance(result, dict) or "recommendations" not in result:
        return {"answer": "No results found."}

    items = result["recommendations"]
    answer = "Here's what I found:\n\n"
    for i, r in enumerate(items[:5], 1):
        answer += f"{i}. {r.get('product_name', '')}\n"

    return {"answer": answer}
