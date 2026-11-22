
from backend.agents.triage_agent import triage_ticket


test_messages = [
    "My money was deducted but my order was not placed.",
    "I am unable to receive the OTP to log into my account.",
    "My parcel has not arrived even after 7 days.",
    "The application crashes whenever I open it.",
    "I want to know more about your services."
]


for message in test_messages:

    result = triage_ticket(message)

    print("\nCustomer:", message)
    print("Category:", result["category"])
