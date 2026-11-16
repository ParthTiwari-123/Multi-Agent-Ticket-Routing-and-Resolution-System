
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel

from backend.database.db import SessionLocal
from backend.database.models import Ticket

router = APIRouter()


class TicketRequest(BaseModel):
    customer_id: int
    message: str


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/tickets")
def create_ticket(ticket: TicketRequest, db: Session = Depends(get_db)):

    new_ticket = Ticket(
        customer_id=ticket.customer_id,
        message=ticket.message,
        status="OPEN"
    )

    db.add(new_ticket)
    db.commit()
    db.refresh(new_ticket)

    return {
        "ticket_id": new_ticket.id,
        "customer_id": new_ticket.customer_id,
        "message": new_ticket.message,
        "status": new_ticket.status
    }


@router.get("/tickets")
def get_tickets(db: Session = Depends(get_db)):
    tickets = db.query(Ticket).all()

    return [
        {
            "ticket_id": ticket.id,
            "customer_id": ticket.customer_id,
            "message": ticket.message,
            "status": ticket.status
        }
        for ticket in tickets
    ]
