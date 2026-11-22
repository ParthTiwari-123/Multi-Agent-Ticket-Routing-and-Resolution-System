
# def validate_resolution(resolution: str, category: str):

#     if not resolution or not resolution.strip():
#         return {
#             "is_valid": False,
#             "feedback": "Generated response is empty.",
#             "status": "REJECTED"
#         }

#     category_keywords = {
#         "BILLING": ["payment", "transaction", "refund", "finance"],
#         "AUTHENTICATION": ["account", "password", "login"],
#         "SHIPPING": ["order", "delivery", "logistics"],
#         "TECHNICAL": ["technical", "error", "issue", "team"],
#         "GENERAL": ["support", "query", "assistance"]
#     }

#     keywords = category_keywords.get(category.upper(), [])

#     if not any(word in resolution.lower() for word in keywords):
#         return {
#             "is_valid": False,
#             "feedback": "Response does not match the ticket category.",
#             "status": "REJECTED"
#         }

#     return {
#         "is_valid": True,
#         "feedback": "Response passed validation.",
#         "status": "APPROVED"
#     }

# def validate_resolution(resolution: str, category: str):

#     feedback = []

#     if not resolution or not resolution.strip():
#         feedback.append("Resolution is empty.")

#     if len(resolution.strip()) < 20:
#         feedback.append("Resolution is too short.")

#     if category not in [
#         "AUTHENTICATION",
#         "BILLING",
#         "SHIPPING",
#         "TECHNICAL",
#         "GENERAL"
#     ]:
#         feedback.append("Invalid ticket category.")

#     is_valid = len(feedback) == 0

#     return {
#         "is_valid": is_valid,
#         "feedback": (
#             "Response passed validation."
#             if is_valid
#             else " ".join(feedback)
#         ),
#         "status": "APPROVED" if is_valid else "REJECTED"
#     }


def validate_resolution(resolution: str, category: str):

    feedback = []

    resolution = (resolution or "").strip()
    normalized_resolution = resolution.lower()
    category = category.upper().strip()

    allowed_categories = {
        "AUTHENTICATION",
        "BILLING",
        "SHIPPING",
        "TECHNICAL",
        "GENERAL"
    }

    # Check 1: Empty response
    if not resolution:
        feedback.append("Resolution is empty.")

    # Check 2: Response length
    elif len(resolution) < 20:
        feedback.append("Resolution is too short.")

    # Check 3: Invalid category
    if category not in allowed_categories:
        feedback.append("Invalid ticket category.")

    # Check 4: Unwanted placeholders
    placeholders = [
        "[customer]",
        "[your name]",
        "[customer name]",
        "[order id]"
    ]

    for placeholder in placeholders:
        if placeholder in normalized_resolution:
            feedback.append("Response contains an unresolved placeholder.")
            break

    # Check 5: Unsupported action claims
    forbidden_phrases = [
        "we'll investigate",
        "we will investigate",
        "we are investigating",
        "investigation has started",
        "we have initiated your refund",
        "your refund has been processed",
        "we have reversed your payment",
        "we have placed your order",
        "taking the necessary action to ensure",
        "ensure your package reaches"
    ]

    for phrase in forbidden_phrases:
        if phrase in normalized_resolution:
            feedback.append("Response contains an unsupported action claim.")
            break

    is_valid = len(feedback) == 0

    return {
        "is_valid": is_valid,
        "feedback": (
            "Response passed validation."
            if is_valid
            else " ".join(feedback)
        ),
        "status": "APPROVED" if is_valid else "REJECTED"
    }
