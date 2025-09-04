from langgraph.graph import StateGraph, END
from ..state import ContentState
from ..agents import CompetitorAnalysisAgents, AIAgents

def central_planner(state: ContentState) -> ContentState:
    state["competitor_analysis_response"] = {}
    return state

def dynamic_router(state: ContentState) -> str:
    agent = "competitor_analysis_agent"
    # for agent in agents:
    return f"{agent}"

def init_competitor_analysis_agents_graph():
    workflow = StateGraph(ContentState)

    # Graph nodes setup
    workflow.add_node("central_planner", central_planner)
    workflow.add_node("competitor_analysis_agent", CompetitorAnalysisAgents.productAnalysis)

    # Set the entry point of the graph
    workflow.set_entry_point("central_planner")

    # Conditional edges for routing based on dynamic logic
    workflow.add_conditional_edges("central_planner", dynamic_router, {
        "competitor_analysis_agent": "competitor_analysis_agent"
    })

    # Finalize output node pointing to the end of the workflow
    workflow.add_edge("competitor_analysis_agent", END)

    # Compile the graph
    graph = workflow.compile()
    return graph