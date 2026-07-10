"""LangGraph conversation graph: intent → booking | faq | fallback."""

from langgraph.graph import END, StateGraph

from agents.nodes import (
    CallState,
    classify_intent,
    fallback,
    handle_booking,
    handle_faq,
)


def _route(state: CallState) -> str:
    intent = state.get("intent", "unknown")
    if intent in ("book", "cancel", "reschedule"):
        return "booking"
    if intent == "faq":
        return "faq"
    return "fallback"


def build_graph():
    graph = StateGraph(CallState)
    graph.add_node("intent", classify_intent)
    graph.add_node("booking", handle_booking)
    graph.add_node("faq", handle_faq)
    graph.add_node("fallback", fallback)

    graph.set_entry_point("intent")
    graph.add_conditional_edges("intent", _route, {
        "booking": "booking",
        "faq": "faq",
        "fallback": "fallback",
    })
    graph.add_edge("booking", END)
    graph.add_edge("faq", END)
    graph.add_edge("fallback", END)
    return graph.compile()


_compiled = None


def run_turn(state: CallState) -> CallState:
    """Run one conversation turn through the compiled graph."""
    global _compiled
    if _compiled is None:
        _compiled = build_graph()
    return _compiled.invoke(state)
