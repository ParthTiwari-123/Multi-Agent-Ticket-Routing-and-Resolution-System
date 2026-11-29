from unittest.mock import patch
from fastapi.testclient import TestClient

from backend.main import app
from backend.database.db import SessionLocal
from backend.database.models import Ticket

client = TestClient(app)

with patch(
    "backend.routes.ticket_routes.workflow.invoke",
    side_effect=Exception("Simulated workflow failure")
):
    response = client.post(
        "/tickets",
        json={
            "customer_id": 101,
            "message": "My payment was deducted twice."
        }
    )

print("\n========== API FAILURE TEST ==========")
print("HTTP Status:", response.status_code)
print("Response:", response.json())

db = SessionLocal()

ticket = db.query(Ticket).order_by(Ticket.id.desc()).first()

print("\n========== DATABASE CHECK ==========")

if ticket:
    print("Ticket ID:", ticket.id)
    print("Ticket Status:", ticket.status)

db.close()