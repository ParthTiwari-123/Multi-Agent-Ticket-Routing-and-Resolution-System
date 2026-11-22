
# from fastapi import APIRouter, Depends
# from sqlalchemy.orm import Session
# from pydantic import BaseModel

# from backend.database.db import SessionLocal
# from backend.database.models import Ticket

# router = APIRouter()


# class TicketRequest(BaseModel):
#     customer_id: int
#     message: str


# def get_db():
#     db = SessionLocal()
#     try:
#         yield db
#     finally:
#         db.close()


# @router.post("/tickets")
# def create_ticket(ticket: TicketRequest, db: Session = Depends(get_db)):

#     new_ticket = Ticket(
#         customer_id=ticket.customer_id,
#         message=ticket.message,
#         status="OPEN"
#     )

#     db.add(new_ticket)
#     db.commit()
#     db.refresh(new_ticket)

#     return {
#         "ticket_id": new_ticket.id,
#         "customer_id": new_ticket.customer_id,
#         "message": new_ticket.message,
#         "status": new_ticket.status
#     }


# @router.get("/tickets")
# def get_tickets(db: Session = Depends(get_db)):
#     tickets = db.query(Ticket).all()

#     return [
#         {
#             "ticket_id": ticket.id,
#             "customer_id": ticket.customer_id,
#             "message": ticket.message,
#             "status": ticket.status
#         }
#         for ticket in tickets
#     ]

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel

from backend.database.db import SessionLocal
from backend.database.models import Ticket
from backend.workflow.graph import workflow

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

    # Step 1: Save the original ticket
    new_ticket = Ticket(
        customer_id=ticket.customer_id,
        message=ticket.message,
        status="PROCESSING"
    )

    db.add(new_ticket)
    db.commit()
    db.refresh(new_ticket)

    try:

        # Step 2: Execute LangGraph workflow
        initial_state = {
            "ticket_id": new_ticket.id,
            "customer_id": new_ticket.customer_id,
            "message": new_ticket.message,
            "retry_count": 0
        }

        result = workflow.invoke(initial_state)

        # Step 3: Update database with workflow results
        new_ticket.category = result["category"]
        new_ticket.priority = result["priority"]
        new_ticket.assigned_department = result["assigned_department"]
        new_ticket.resolution = result["resolution"]
        new_ticket.is_valid = result["is_valid"]
        new_ticket.validation_feedback = result["validation_feedback"]
        new_ticket.status = result["status"]
        new_ticket.retry_count = result["retry_count"]

        db.commit()
        db.refresh(new_ticket)

        # Step 4: Return complete ticket
        return {
            "ticket_id": new_ticket.id,
            "customer_id": new_ticket.customer_id,
            "message": new_ticket.message,
            "category": new_ticket.category,
            "priority": new_ticket.priority,
            "assigned_department": new_ticket.assigned_department,
            "resolution": new_ticket.resolution,
            "is_valid": new_ticket.is_valid,
            "validation_feedback": new_ticket.validation_feedback,
            "status": new_ticket.status,
            "retry_count": result["retry_count"]
        }

    except Exception as e:

        db.rollback()

        new_ticket.status = "FAILED"
        db.commit()

        raise HTTPException(
            status_code=500,
            detail=f"Ticket processing failed: {str(e)}"
        )


@router.get("/tickets")
def get_tickets(db: Session = Depends(get_db)):

    tickets = db.query(Ticket).all()

    return [
        {
            "ticket_id": ticket.id,
            "customer_id": ticket.customer_id,
            "message": ticket.message,
            "category": ticket.category,
            "priority": ticket.priority,
            "assigned_department": ticket.assigned_department,
            "resolution": ticket.resolution,
            "is_valid": ticket.is_valid,
            "validation_feedback": ticket.validation_feedback,
            "status": ticket.status,
            "retry_count": ticket.retry_count
        }
        for ticket in tickets
    ]
