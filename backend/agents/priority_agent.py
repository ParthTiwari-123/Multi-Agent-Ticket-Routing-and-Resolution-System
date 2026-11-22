
# def assign_priority(message: str):

#     message = message.lower()

#     if any(word in message for word in [
#         "hacked", "security breach", "account compromised",
#         "data leak", "system outage"
#     ]):
#         priority = "CRITICAL"

#     elif any(word in message for word in [
#         "urgent", "immediately", "payment failed",
#         "charged twice", "crashing", "cannot access",
#         "not working"
#     ]):
#         priority = "HIGH"

#     elif any(word in message for word in [
#         "delay", "refund", "order", "problem",
#         "issue", "error"
#     ]):
#         priority = "MEDIUM"

#     else:
#         priority = "LOW"

#     return {
#         "priority": priority,
#         "original_message": message
#     }


from backend.utils.llm import get_llm_response


def assign_priority(message: str):

    prompt = f"""
    You are an expert customer support priority classification agent.

    Analyze the customer's message and assign exactly ONE priority.

    PRIORITY DEFINITIONS:

    CRITICAL:
    - Account hacked or compromised.
    - Security breaches or data leaks.
    - Major system outages affecting many users.

    HIGH:
    - Duplicate payment charges.
    - Payment failures requiring urgent attention.
    - Complete inability to access essential services.
    - Explicitly urgent problems.

    MEDIUM:
    - Refund delays.
    - Delivery delays.
    - Missing orders.
    - Normal technical issues.
    - Customer complaints requiring investigation.

    LOW:
    - General questions.
    - Product information requests.
    - Feature inquiries.
    - Non-urgent informational requests.

    IMPORTANT RULES:

    1. A delayed refund is MEDIUM, not LOW.
    2. A delayed delivery is MEDIUM unless explicitly urgent.
    3. Do not classify a problem as LOW merely because
       the customer does not use urgent language.
    4. LOW is reserved primarily for informational inquiries.

    EXAMPLES:

    Message: My account has been hacked.
    Priority: CRITICAL

    Message: I was charged twice.
    Priority: HIGH

    Message: My refund has been delayed for several days.
    Priority: MEDIUM

    Message: My parcel is arriving late.
    Priority: MEDIUM

    Message: How can I update my profile picture?
    Priority: LOW

    CUSTOMER MESSAGE:
    {message}

    Return ONLY one value:
    CRITICAL, HIGH, MEDIUM, or LOW.

    Do not provide explanations.
    """

    response = get_llm_response(prompt)

    priority = response.strip().upper()

    allowed_priorities = [
        "CRITICAL",
        "HIGH",
        "MEDIUM",
        "LOW"
    ]

    if priority not in allowed_priorities:
        priority = "LOW"

    return {
        "priority": priority,
        "original_message": message
    }
