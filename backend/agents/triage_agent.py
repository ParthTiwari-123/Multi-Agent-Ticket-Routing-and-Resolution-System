
def triage_ticket(message: str):

    message = message.lower()

    if any(word in message for word in ["login", "password", "otp", "account"]):
        category = "AUTHENTICATION"

    elif any(word in message for word in ["payment", "refund", "charged", "billing"]):
        category = "BILLING"

    elif any(word in message for word in ["delivery", "shipping", "tracking", "order"]):
        category = "SHIPPING"

    elif any(word in message for word in ["error", "crash", "bug", "not working"]):
        category = "TECHNICAL"

    else:
        category = "GENERAL"

    return {
        "category": category,
        "original_message": message
    }
