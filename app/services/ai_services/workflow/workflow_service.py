from typing import Dict, List, Optional, Any
from langgraph.graph import StateGraph, END
from ..state import ContentState
from ..agents import AIAgents, JTAgents
from .social_media_agents_workflow import init_social_media_agents_graph
from .competitor_analysis_workflow import init_competitor_analysis_agents_graph

class Workflow:
    AVAILABLE_AGENTS: List[str] = [
        "seo_agent",
        "research_agent",
        "draft_agent",
        "redraft_agent",
        "url_extraction_agent",
        "social_media_agent",
        "pdf_extraction_agent",
        "youtube_transcription_agent",
        "competitor_analysis_agent",
        "supervisor_agent"
    ]

    def __init__(self):
        """Initialize the workflow with default settings"""
        self.workflow: Optional[StateGraph] = None
        self.social_media_graph = None
        self.competitor_analysis_graph = None

    def central_planner(self, state: ContentState) -> ContentState:
        """
        Initialize the workflow state
        """
        try:
            if not isinstance(state, dict):
                raise ValueError("State must be a dictionary")
                
            state["visited_agents"] = []
            return state
            
        except Exception as e:
            raise ValueError(f"Error in central planner: {str(e)}")

    def dynamic_router(self, state: ContentState) -> str:
        """
        Determine the next agent to execute based on the current state
        """
        try:
            if not isinstance(state, dict):
                raise ValueError("State must be a dictionary")
                
            if "agents_prompt" not in state:
                raise ValueError("No agents specified in state")
                
            if "visited_agents" not in state:
                raise ValueError("Visited agents not initialized")
            
            agents = list(state["agents_prompt"].keys())
            
            for agent in agents:
                if agent not in state["visited_agents"]:
                    if agent not in self.AVAILABLE_AGENTS:
                        raise ValueError(f"Unknown agent: {agent}")
                    return agent
            return "finalize_output"
            
        except Exception as e:
            raise ValueError(f"Error in dynamic router: {str(e)}")

    def _setup_agent_nodes(self, workflow: StateGraph) -> None:
        """
        Set up all agent nodes in the workflow graph
        """
        # Add central planner and finalize output nodes
        workflow.add_node("central_planner", self.central_planner)
        workflow.add_node("finalize_output", AIAgents.finalize_output)
        
        # Add all agent nodes
        agent_mapping = {
            "seo_agent": AIAgents.seo_agent,
            "research_agent": AIAgents.research_agent,
            "draft_agent": AIAgents.draft_agent,
            "redraft_agent": AIAgents.redraft_agent,
            "url_extraction_agent": AIAgents.url_extraction_agent,
            "social_media_agent": self.social_media_graph,
            "competitor_analysis_agent": self.competitor_analysis_graph,
            "pdf_extraction_agent": AIAgents.pdf_extraction_agent,
            "youtube_transcription_agent": AIAgents.youtube_transcription_agent,
            "supervisor_agent": JTAgents.supervisor_agent
        }
        
        for agent_name, agent_func in agent_mapping.items():
            workflow.add_node(agent_name, agent_func)

    def _setup_workflow_edges(self, workflow: StateGraph) -> None:
        """
        Set up all edges in the workflow graph
        """
        # Create edge mapping for all possible transitions
        edge_mapping = {
            agent: agent for agent in self.AVAILABLE_AGENTS
        }
        edge_mapping["finalize_output"] = "finalize_output"
        
        # Add conditional edges from central planner
        workflow.add_conditional_edges(
            "central_planner",
            self.dynamic_router,
            edge_mapping
        )
        
        # Add conditional edges from each agent
        for agent in self.AVAILABLE_AGENTS:
            workflow.add_conditional_edges(
                agent,
                self.dynamic_router,
                edge_mapping
            )
        
        # Add final edge to END
        workflow.add_edge("finalize_output", END)

    def init_graph(self) -> StateGraph:
        """
        Initialize and configure the workflow graph
        """
        try:
            # Initialize social media graph
            self.social_media_graph = init_social_media_agents_graph()
            self.competitor_analysis_graph = init_competitor_analysis_agents_graph()
            
            # Create new workflow graph
            workflow = StateGraph(ContentState)
            
            # Set up nodes and edges
            self._setup_agent_nodes(workflow)
            self._setup_workflow_edges(workflow)
            
            # Set entry point
            workflow.set_entry_point("central_planner")
            
            # Compile and return the graph
            return workflow.compile()
            
        except Exception as e:
            raise ValueError(f"Failed to initialize workflow graph: {str(e)}")
