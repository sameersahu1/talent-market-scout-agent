
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver

from state import ScoutState

from nodes import (
    validate_request,
    clarification_node,
    plan_search_node,
    fetch_postings_node,
    check_postings_node,
    broaden_search_node,
    analyse_postings_node,
    generate_brief_node
)


def route_request(state):

    if not state.get("clarification_complete", False):
        return "clarify"

    return "plan"


def route_postings(state):

    if state.get("enough_postings", False):
        return "analyse"

    attempts = state.get("search_attempts", 0)

    if attempts < 3:
        return "broaden"

    return "analyse"


def build_graph():

    workflow = StateGraph(ScoutState)

    # Register nodes
    workflow.add_node("validate", validate_request)
    workflow.add_node("clarify", clarification_node)
    workflow.add_node("plan", plan_search_node)
    workflow.add_node("fetch", fetch_postings_node)
    workflow.add_node("check", check_postings_node)
    workflow.add_node("broaden", broaden_search_node)
    workflow.add_node("analyse", analyse_postings_node)
    workflow.add_node("brief", generate_brief_node)

    # Starting point
    workflow.add_edge(START, "validate")

    # First conditional decision
    workflow.add_conditional_edges(
        "validate",
        route_request,
        {
            "clarify": "clarify",
            "plan": "plan"
        }
    )

    # Resume after clarification
    workflow.add_edge("clarify", "plan")

    # Search workflow
    workflow.add_edge("plan", "fetch")
    workflow.add_edge("fetch", "check")

    # Second conditional decision
    workflow.add_conditional_edges(
        "check",
        route_postings,
        {
            "broaden": "broaden",
            "analyse": "analyse"
        }
    )

    workflow.add_edge("broaden", "fetch")

    # Analysis and final report
    workflow.add_edge("analyse", "brief")
    workflow.add_edge("brief", END)

    # Checkpointing
    memory = MemorySaver()

    return workflow.compile(
        checkpointer=memory
    )


graph = build_graph()
