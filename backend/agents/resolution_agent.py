
def generate_resolution(message: str, category: str, department: str):

    message = message.lower()

    if category == "BILLING":
        response = (
            "We understand your payment concern. "
            "Please share your transaction ID so our "
            "finance team can investigate the issue "
            "and assist you further."
        )

    elif category == "AUTHENTICATION":
        response = (
            "We are sorry you are having trouble accessing "
            "your account. Please try resetting your password. "
            "If the issue continues, our account support team "
            "will assist you."
        )

    elif category == "SHIPPING":
        response = (
            "We apologize for the inconvenience. "
            "Please share your order ID so our logistics "
            "team can check the delivery status."
        )

    elif category == "TECHNICAL":
        response = (
            "We apologize for the technical issue. "
            "Please share the error details and any screenshots "
            "so our technical team can investigate."
        )

    else:
        response = (
            "Thank you for contacting our support team. "
            "We have received your query and our customer "
            "support team will assist you shortly."
        )

    return {
        "original_message": message,
        "category": category,
        "assigned_department": department,
        "resolution": response,
        "status": "RESOLVED"
    }
