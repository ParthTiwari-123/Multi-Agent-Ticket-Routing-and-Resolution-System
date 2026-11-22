
# from langgraph.graph import StateGraph, START, END

# from backend.workflow.state import TicketState

# from backend.agents.triage_agent import triage_ticket
# from backend.agents.priority_agent import assign_priority
# from backend.agents.routing_agent import route_ticket
# from backend.agents.resolution_agent import generate_resolution
# from backend.agents.validation_agent import validate_resolution


# # NODE 1: TRIAGE
# def triage_node(state: TicketState):

#     result = triage_ticket(state["message"])

#     return {
#         "category": result["category"]
#     }


# # NODE 2: PRIORITY
# def priority_node(state: TicketState):

#     result = assign_priority(state["message"])

#     return {
#         "priority": result["priority"]
#     }


# # NODE 3: ROUTING
# def routing_node(state: TicketState):

#     result = route_ticket(state["category"])

#     return {
#         "assigned_department": result["assigned_department"]
#     }


# # NODE 4: RESOLUTION
# def resolution_node(state: TicketState):

#     result = generate_resolution(
#         state["message"],
#         state["category"],
#         state["assigned_department"]
#     )

#     return {
#         "resolution": result["resolution"]
#     }


# # NODE 5: VALIDATION
# def validation_node(state: TicketState):

#     result = validate_resolution(
#         state["resolution"],
#         state["category"]
#     )

#     return {
#         "is_valid": result["is_valid"],
#         "validation_feedback": result["feedback"],
#         "status": result["status"]
#     }


# # CREATE GRAPH
# workflow_builder = StateGraph(TicketState)


# # ADD NODES
# workflow_builder.add_node("triage", triage_node)
# workflow_builder.add_node("priority", priority_node)
# workflow_builder.add_node("routing", routing_node)
# workflow_builder.add_node("resolution", resolution_node)
# workflow_builder.add_node("validation", validation_node)


# # ADD EDGES
# workflow_builder.add_edge(START, "triage")
# workflow_builder.add_edge("triage", "priority")
# workflow_builder.add_edge("priority", "routing")
# workflow_builder.add_edge("routing", "resolution")
# workflow_builder.add_edge("resolution", "validation")
# workflow_builder.add_edge("validation", END)


# # COMPILE GRAPH
# workflow = workflow_builder.compile()


from langgraph.graph import StateGraph, START, END

from backend.workflow.state import TicketState

from backend.agents.triage_agent import triage_ticket
from backend.agents.priority_agent import assign_priority
from backend.agents.routing_agent import route_ticket
from backend.agents.resolution_agent import generate_resolution
from backend.agents.validation_agent import validate_resolution


MAX_RESOLUTION_ATTEMPTS = 3


# 1. Triage Agent
def triage_node(state: TicketState):
    result = triage_ticket(state["message"])
    return {"category": result["category"]}


# 2. Priority Agent
def priority_node(state: TicketState):
    result = assign_priority(state["message"])
    return {"priority": result["priority"]}


# 3. Routing Agent
def routing_node(state: TicketState):
    result = route_ticket(state["category"])
    return {"assigned_department": result["assigned_department"]}


# 4. Resolution Agent
def resolution_node(state: TicketState):

    current_attempt = state.get("retry_count", 0) + 1

    feedback = ""

    if current_attempt > 1:
        feedback = state.get("validation_feedback", "")

    result = generate_resolution(
        state["message"],
        state["category"],
        state["assigned_department"],
        feedback
    )

    return {
        "resolution": result["resolution"],
        "retry_count": current_attempt
    }


# 5. Validation Agent
def validation_node(state: TicketState):

    result = validate_resolution(
        state["resolution"],
        state["category"]
    )

    return {
        "is_valid": result["is_valid"],
        "validation_feedback": result["feedback"],
        "status": result["status"]
    }


# 6. Decide whether to retry
def should_retry(state: TicketState):

    if state["is_valid"]:
        return "end"

    if state.get("retry_count", 0) >= MAX_RESOLUTION_ATTEMPTS:
        return "end"

    return "retry"


# Build workflow
workflow_builder = StateGraph(TicketState)

workflow_builder.add_node("triage", triage_node)
workflow_builder.add_node("priority", priority_node)
workflow_builder.add_node("routing", routing_node)
workflow_builder.add_node("resolution", resolution_node)
workflow_builder.add_node("validation", validation_node)

workflow_builder.add_edge(START, "triage")
workflow_builder.add_edge("triage", "priority")
workflow_builder.add_edge("priority", "routing")
workflow_builder.add_edge("routing", "resolution")
workflow_builder.add_edge("resolution", "validation")

workflow_builder.add_conditional_edges(
    "validation",
    should_retry,
    {
        "retry": "resolution",
        "end": END
    }
)

workflow = workflow_builder.compile()
