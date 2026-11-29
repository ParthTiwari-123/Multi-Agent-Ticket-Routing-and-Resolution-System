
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

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field, ConfigDict

from backend.database.db import SessionLocal
from backend.database.models import Ticket
from backend.workflow.graph import workflow

router = APIRouter()


class TicketRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    customer_id: int = Field(gt=0)
    message: str = Field(min_length=5, max_length=2000)

class TicketStatusUpdate(BaseModel):
    status: str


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

        failed_ticket = db.query(Ticket).filter(
            Ticket.id == new_ticket.id
        ).first()

        if failed_ticket:
            failed_ticket.status = "FAILED"
            db.commit()

        raise HTTPException(
            status_code=500,
            detail="Ticket processing failed. Please try again later."
        )




@router.get("/tickets")
def get_tickets(
    priority: str = None,
    category: str = None,
    status: str = None,
    assigned_department: str = None,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=10, ge=1, le=100),
    db: Session = Depends(get_db)
):

    query = db.query(Ticket)

    if priority:
        query = query.filter(
            Ticket.priority == priority.upper()
        )

    if category:
        query = query.filter(
            Ticket.category == category.upper()
        )

    if status:
        query = query.filter(
            Ticket.status == status.upper()
        )

    if assigned_department:
        query = query.filter(
            Ticket.assigned_department == assigned_department.upper()
        )

    
    # Count matching tickets before pagination
    total = query.count()

    # Fetch the requested page
    tickets = query.order_by(
        Ticket.id.desc()
    ).offset(skip).limit(limit).all()

    # Calculate pagination metadata
    has_next = skip + len(tickets) < total
    page = (skip // limit) + 1

    return {
        "total": total,
        "page": page,
        "skip": skip,
        "limit": limit,
        "has_next": has_next,
        "tickets": [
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
    }

@router.get("/tickets/{ticket_id}")
def get_ticket_by_id(
    ticket_id: int,
    db: Session = Depends(get_db)
):

    ticket = db.query(Ticket).filter(
        Ticket.id == ticket_id
    ).first()

    if not ticket:
        raise HTTPException(
            status_code=404,
            detail="Ticket not found"
        )

    return {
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

@router.patch("/tickets/{ticket_id}/status")
def update_ticket_status(
    ticket_id: int,
    update: TicketStatusUpdate,
    db: Session = Depends(get_db)
):

    ticket = db.query(Ticket).filter(
        Ticket.id == ticket_id
    ).first()

    if not ticket:
        raise HTTPException(
            status_code=404,
            detail="Ticket not found"
        )

    status_transitions = {
        "OPEN": {"PROCESSING", "CLOSED"},
        "PROCESSING": {"APPROVED", "REJECTED", "FAILED"},
        "APPROVED": {"CLOSED"},
        "REJECTED": {"CLOSED"},
        "FAILED": {"CLOSED"},
        "CLOSED": set()
    }

    new_status = update.status.upper().strip()

    if new_status not in status_transitions:
        raise HTTPException(
            status_code=400,
            detail="Invalid ticket status"
        )

    if new_status not in status_transitions[ticket.status]:
        raise HTTPException(
            status_code=400,
            detail=f"Cannot change ticket status from {ticket.status} to {new_status}"
        )

    ticket.status = new_status

    db.commit()
    db.refresh(ticket)

    return {
        "message": "Ticket status updated successfully",
        "ticket_id": ticket.id,
        "status": ticket.status
    }

@router.delete("/tickets/{ticket_id}")
def delete_ticket(
    ticket_id: int,
    db: Session = Depends(get_db)
):

    ticket = db.query(Ticket).filter(
        Ticket.id == ticket_id
    ).first()

    if not ticket:
        raise HTTPException(
            status_code=404,
            detail="Ticket not found"
        )

    db.delete(ticket)
    db.commit()

    return {
        "message": "Ticket deleted successfully",
        "ticket_id": ticket_id
    }

