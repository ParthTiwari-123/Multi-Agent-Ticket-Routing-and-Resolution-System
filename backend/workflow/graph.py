
from langgraph.graph import StateGraph, START, END

from backend.workflow.state import TicketState

from backend.agents.triage_agent import triage_ticket
from backend.agents.priority_agent import assign_priority
from backend.agents.routing_agent import route_ticket
from backend.agents.resolution_agent import generate_resolution
from backend.agents.validation_agent import validate_resolution


# NODE 1: TRIAGE
def triage_node(state: TicketState):

    result = triage_ticket(state["message"])

    return {
        "category": result["category"]
    }


# NODE 2: PRIORITY
def priority_node(state: TicketState):

    result = assign_priority(state["message"])

    return {
        "priority": result["priority"]
    }


# NODE 3: ROUTING
def routing_node(state: TicketState):

    result = route_ticket(state["category"])

    return {
        "assigned_department": result["assigned_department"]
    }


# NODE 4: RESOLUTION
def resolution_node(state: TicketState):

    result = generate_resolution(
        state["message"],
        state["category"],
        state["assigned_department"]
    )

    return {
        "resolution": result["resolution"]
    }


# NODE 5: VALIDATION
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


# CREATE GRAPH
workflow_builder = StateGraph(TicketState)


# ADD NODES
workflow_builder.add_node("triage", triage_node)
workflow_builder.add_node("priority", priority_node)
workflow_builder.add_node("routing", routing_node)
workflow_builder.add_node("resolution", resolution_node)
workflow_builder.add_node("validation", validation_node)


# ADD EDGES
workflow_builder.add_edge(START, "triage")
workflow_builder.add_edge("triage", "priority")
workflow_builder.add_edge("priority", "routing")
workflow_builder.add_edge("routing", "resolution")
workflow_builder.add_edge("resolution", "validation")
workflow_builder.add_edge("validation", END)


# COMPILE GRAPH
workflow = workflow_builder.compile()
