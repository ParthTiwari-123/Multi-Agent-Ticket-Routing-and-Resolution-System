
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

# from backend.utils.llm import get_llm_response


# def generate_resolution(message: str, category: str, department: str):

#     prompt = f"""
#     You are a professional customer support resolution agent.

#     Generate a helpful, polite, and concise response to the customer.

#     Customer message: {message}

#     Ticket category: {category}

#     Assigned department: {department}

#     Instructions:
#     1. Acknowledge the customer's problem.
#     2. Provide an appropriate next step.
#     3. Ask for relevant information if necessary.
#     4. Do not invent transaction IDs, order details, or actions.
#     5. Do not claim that an issue has been resolved unless confirmed.
#     6. Keep the response professional and concise.
#     7. Do not mention internal agent names or technical implementation.

#     Return only the customer-facing response.
#     """

#     resolution = get_llm_response(prompt)

#     return {
#         "resolution": resolution
#     }




from backend.utils.llm import get_llm_response


def generate_resolution(
    message: str,
    category: str,
    department: str,
    feedback: str = ""
):
    retry_instruction = ""

    if feedback:
        retry_instruction = f"""
        Your previous response was rejected by the validation system.

        VALIDATION FEEDBACK:
        {feedback}

        Rewrite your response to fix every issue mentioned above.
        Return only the corrected customer-facing response.
        """

    prompt = f"""
    You are a professional customer support response generator.

    Generate a helpful and accurate response to the customer's issue.

    CUSTOMER MESSAGE:
    {message}

    CATEGORY:
    {category}

    DEPARTMENT:
    {department}

    RULES:

    1. Directly acknowledge the customer's actual problem.
    2. Use natural, empathetic and professional language.
    3. Suggest one or two relevant next steps.
    4. Ask for specific information when necessary.
    5. Keep the response concise, ideally 2-4 sentences.
    6. Do not generate greetings, formal sign-offs or placeholders.
    7. Never claim an investigation has started or completed.
    8. Never claim a refund, payment reversal or order action
       has been performed.
    9. Never guarantee an outcome or delivery timeline.
    10. Never invent customer, order or transaction details.
    11. Do not promise actions that this system cannot perform.
    12. Avoid unnecessary apologies and repetitive statements.

    {retry_instruction}

    Return ONLY the customer-facing response.
    """

    resolution = get_llm_response(prompt)

    return {
        "resolution": resolution
    }
