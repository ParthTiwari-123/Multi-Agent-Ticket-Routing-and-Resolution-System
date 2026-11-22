
from typing import TypedDict


class TicketState(TypedDict, total=False):

    ticket_id: int
    customer_id: int
    message: str

    category: str
    priority: str
    assigned_department: str

    resolution: str
    is_valid: bool
    validation_feedback: str
    status: str

    retry_count: int
