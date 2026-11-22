
# def triage_ticket(message: str):

#     message = message.lower()

#     if any(word in message for word in ["login", "password", "otp", "account"]):
#         category = "AUTHENTICATION"

#     elif any(word in message for word in ["payment", "refund", "charged", "billing"]):
#         category = "BILLING"

#     elif any(word in message for word in ["delivery", "shipping", "tracking", "order"]):
#         category = "SHIPPING"

#     elif any(word in message for word in ["error", "crash", "bug", "not working"]):
#         category = "TECHNICAL"

#     else:
#         category = "GENERAL"

#     return {
#         "category": category,
#         "original_message": message
#     }

from backend.utils.llm import get_llm_response


def triage_ticket(message: str):

    prompt = f"""
    You are an expert customer support ticket classification agent.

    Your task is to classify the customer's message into exactly
    ONE of the following categories:

    1. AUTHENTICATION
       Login issues, password problems, OTP issues, account access.

    2. BILLING
       Payment failures, refunds, duplicate charges, billing disputes.

    3. SHIPPING
       Delivery delays, missing orders, tracking, shipment issues.

    4. TECHNICAL
       Application crashes, software bugs, errors, technical failures.

    5. GENERAL
       General inquiries that do not fit the above categories.

    Customer message:
    {message}

    Return ONLY the category name.
    Do not provide explanations.
    """

    response = get_llm_response(prompt)

    category = response.strip().upper()

    allowed_categories = [
        "AUTHENTICATION",
        "BILLING",
        "SHIPPING",
        "TECHNICAL",
        "GENERAL"
    ]

    if category not in allowed_categories:
        category = "GENERAL"

    return {
        "category": category,
        "original_message": message
    }
