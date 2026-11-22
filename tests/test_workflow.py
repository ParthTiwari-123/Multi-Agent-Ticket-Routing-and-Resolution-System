
from backend.workflow.graph import workflow

initial_state = {
    "ticket_id": 1,
    "customer_id": 101,
    "message": "My payment was deducted twice but my order was not placed"
}

result = workflow.invoke(initial_state)

print("\n========== FINAL TICKET RESULT ==========\n")

for key, value in result.items():
    print(f"{key}: {value}")
