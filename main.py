from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.tickets import router

app = FastAPI(
    title="Smart-Ticket-Router Server",
    description="Smart-Ticket-router main app",
    version="1.0.0"
    )

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_headers=["*"],
    allow_methods=["*"]
)

app.include_router(router)

@app.get("/")
def home():
    return {"message": "CORS enabled"}

@app.get("/health")
def health_check():
    return {"status": "ok"}
