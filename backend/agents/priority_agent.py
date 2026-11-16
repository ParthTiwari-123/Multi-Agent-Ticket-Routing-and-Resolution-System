
def assign_priority(message: str):

    message = message.lower()

    if any(word in message for word in [
        "hacked", "security breach", "account compromised",
        "data leak", "system outage"
    ]):
        priority = "CRITICAL"

    elif any(word in message for word in [
        "urgent", "immediately", "payment failed",
        "charged twice", "crashing", "cannot access",
        "not working"
    ]):
        priority = "HIGH"

    elif any(word in message for word in [
        "delay", "refund", "order", "problem",
        "issue", "error"
    ]):
        priority = "MEDIUM"

    else:
        priority = "LOW"

    return {
        "priority": priority,
        "original_message": message
    }
