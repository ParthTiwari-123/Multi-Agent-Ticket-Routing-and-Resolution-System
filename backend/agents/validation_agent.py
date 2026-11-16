
def validate_resolution(resolution: str, category: str):

    if not resolution or not resolution.strip():
        return {
            "is_valid": False,
            "feedback": "Generated response is empty.",
            "status": "REJECTED"
        }

    category_keywords = {
        "BILLING": ["payment", "transaction", "refund", "finance"],
        "AUTHENTICATION": ["account", "password", "login"],
        "SHIPPING": ["order", "delivery", "logistics"],
        "TECHNICAL": ["technical", "error", "issue", "team"],
        "GENERAL": ["support", "query", "assistance"]
    }

    keywords = category_keywords.get(category.upper(), [])

    if not any(word in resolution.lower() for word in keywords):
        return {
            "is_valid": False,
            "feedback": "Response does not match the ticket category.",
            "status": "REJECTED"
        }

    return {
        "is_valid": True,
        "feedback": "Response passed validation.",
        "status": "APPROVED"
    }
