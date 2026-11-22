
from backend.agents.validation_agent import validate_resolution


test_cases = [
    {
        "resolution": "Please share your transaction ID so we can help you understand the duplicate payment.",
        "category": "BILLING"
    },
    {
        "resolution": "Dear [Customer], we will investigate your issue.",
        "category": "BILLING"
    },
    {
        "resolution": "We are investigating your payment issue and will resolve it.",
        "category": "BILLING"
    },
    {
        "resolution": "",
        "category": "BILLING"
    },
    {
        "resolution": "Okay",
        "category": "BILLING"
    },
    {
        "resolution": "Please share your details so we can help.",
        "category": "INVALID"
    }
]


for index, case in enumerate(test_cases, start=1):

    result = validate_resolution(
        case["resolution"],
        case["category"]
    )

    print(f"\n========== TEST {index} ==========")
    print("Resolution:", case["resolution"])
    print("Result:", result)
