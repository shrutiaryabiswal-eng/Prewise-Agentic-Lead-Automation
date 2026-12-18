
from fastapi import FastAPI
from api.webhooks import router
from database import init_db

app = FastAPI(
    title="Prewise LeadFlow AI",
    description="Agentic AI Lead Qualification and Automation",
    version="1.0.0"
)

@app.on_event("startup")
def startup():
    init_db()

app.include_router(router)


@app.get("/")
def home():
    return {
        "project": "Prewise LeadFlow AI",
        "status": "running"
    }


@app.get("/health")
def health():
    return {"status": "healthy"}
