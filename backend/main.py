
from fastapi import FastAPI

from backend.database.db import engine, Base, migrate_ticket_table
from backend.database import models
from backend.routes.ticket_routes import router as ticket_router


Base.metadata.create_all(bind=engine)

migrate_ticket_table()

app = FastAPI(title="Multi-Agent Ticket System")

app.include_router(ticket_router)


@app.get("/")
def home():
    return {"message": "Ticket System API is running"}
