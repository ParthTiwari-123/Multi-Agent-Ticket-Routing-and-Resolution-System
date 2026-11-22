
from backend.agents.resolution_agent import generate_resolution


test_cases = [
    {
        "message": "My payment was deducted twice but my order was not placed.",
        "category": "BILLING",
        "department": "FINANCE_SUPPORT"
    },
    {
        "message": "I cannot receive the OTP to log into my account.",
        "category": "AUTHENTICATION",
        "department": "ACCOUNT_SUPPORT"
    },
    {
        "message": "My parcel has not arrived even after 7 days.",
        "category": "SHIPPING",
        "department": "LOGISTICS_SUPPORT"
    }
]


for case in test_cases:

    result = generate_resolution(
        case["message"],
        case["category"],
        case["department"]
    )

    print("\n==========", case["category"], "==========")
    print(result["resolution"])
