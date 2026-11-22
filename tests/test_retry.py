
from unittest.mock import patch

from backend.workflow.graph import workflow


generation_count = 0


def mock_generate_resolution(message, category, department, feedback=""):
    global generation_count
    generation_count += 1

    if generation_count == 1:
        return {
            "resolution": "Dear [Customer], we will investigate your issue."
        }

    print("\nFeedback received by Resolution Agent:", feedback)

    return {
        "resolution": (
            "Please share your transaction ID so our team "
            "can help you understand the duplicate payment."
        )
    }


initial_state = {
    "ticket_id": 1,
    "customer_id": 101,
    "message": "My payment was deducted twice.",
    "retry_count": 0
}


with patch(
    "backend.workflow.graph.generate_resolution",
    side_effect=mock_generate_resolution
):
    result = workflow.invoke(initial_state)


print("\n========== RETRY TEST RESULT ==========")

for key, value in result.items():
    print(f"{key}: {value}")

print("\nTotal generation attempts:", generation_count)
