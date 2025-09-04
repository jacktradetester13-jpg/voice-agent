from langgraph.graph import StateGraph, END
from ..state import ContentState
from ..agents import SocialMediaAgents

def central_planner(state: ContentState) -> ContentState:
    state["social_media_response"] = {}
    return state

def dynamic_router(state: ContentState) -> str:
    agents = list(state["social_media"].keys())
    for agent in agents:
        if agent not in state["visited_agents"]:
            return f"{agent}"
    return "finalize_social_media_output"

def init_social_media_agents_graph():
    workflow = StateGraph(ContentState)

    # Graph nodes setup
    workflow.add_node("central_planner", central_planner)
    workflow.add_node("facebook_agent", SocialMediaAgents.facebook_agent)
    workflow.add_node("x_agent", SocialMediaAgents.x_agent)
    workflow.add_node("threads_agent", SocialMediaAgents.threads_agent)
    workflow.add_node("linkedIn_agent", SocialMediaAgents.linkedIn_agent)
    workflow.add_node("finalize_social_media_output", SocialMediaAgents.finalize_social_media_output)

    # Set the entry point of the graph
    workflow.set_entry_point("central_planner")

    # Conditional edges for routing based on dynamic logic
    workflow.add_conditional_edges("central_planner", dynamic_router, {
        "facebook_agent": "facebook_agent",
        "x_agent": "x_agent",
        "threads_agent": "threads_agent",
        "linkedIn_agent": "linkedIn_agent",
        "finalize_social_media_output": "finalize_social_media_output"
    })

    # Add edges for each agent node to handle their respective conditions
    for agent in ["facebook_agent", "x_agent", "threads_agent", "linkedIn_agent"]:
        workflow.add_conditional_edges(agent, dynamic_router, {
           "facebook_agent": "facebook_agent",
           "x_agent": "x_agent",
           "threads_agent": "threads_agent",
           "linkedIn_agent": "linkedIn_agent",
           "finalize_social_media_output": "finalize_social_media_output"
        })

    # Finalize output node pointing to the end of the workflow
    workflow.add_edge("finalize_social_media_output", END)

    # Compile the graph
    graph = workflow.compile()
    return graph