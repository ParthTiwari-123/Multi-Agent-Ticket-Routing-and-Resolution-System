
from backend.agents.priority_agent import assign_priority


test_messages = [
    "My account has been hacked and someone is stealing my data.",
    "I was charged twice for the same transaction. Please fix this immediately.",
    "My refund has been delayed for several days.",
    "I want to know how to change my profile picture."
]


for message in test_messages:

    result = assign_priority(message)

    print("\nCustomer:", message)
    print("Priority:", result["priority"])
