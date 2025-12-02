# app/main.py
from fastapi import FastAPI
from app.api.chat import router as chat_router


def create_app() -> FastAPI:
    app = FastAPI(
        title="Marathi SchoolMaster Support Bot",
        version="0.1.0",
    )
    app.include_router(chat_router, prefix="/chat", tags=["chat"])
    return app


app = create_app()
