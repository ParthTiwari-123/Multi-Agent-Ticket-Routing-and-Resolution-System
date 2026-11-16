
def route_ticket(category: str):

    routing_map = {
        "AUTHENTICATION": "ACCOUNT_SUPPORT",
        "BILLING": "FINANCE_SUPPORT",
        "SHIPPING": "LOGISTICS_SUPPORT",
        "TECHNICAL": "TECHNICAL_SUPPORT",
        "GENERAL": "CUSTOMER_SUPPORT"
    }

    category = category.upper()

    department = routing_map.get(category, "CUSTOMER_SUPPORT")

    return {
        "category": category,
        "assigned_department": department
    }
