from app.constants import AgentPrompts
from ..state import ContentState
from .react_agent import get_ai_response

class SocialMediaAgents:
    def facebook_agent(state: ContentState) -> ContentState:
        result = get_ai_response(state, AgentPrompts.FACEBOOK_AGENT_PROMPT, state["social_media"].get('facebook_agent'), tools=[])
        state["social_media_response"]["facebook_agent"] = result
        state["visited_agents"].append("facebook_agent")
        return state

    def x_agent(state: ContentState) -> ContentState:
        result = get_ai_response(state, AgentPrompts.X_AGENT_PROMPT, state["social_media"].get('x_agent'), tools=[])
        state["social_media_response"]["x_agent"] = result
        state["visited_agents"].append("x_agent")
        return state

    def threads_agent(state: ContentState) -> ContentState:
        result = get_ai_response(state, AgentPrompts.THREADS_AGENT_PROMPT, state["social_media"].get('threads_agent'), tools=[])
        state["social_media_response"]["threads_agent"] = result
        state["visited_agents"].append("threads_agent")
        return state

    def linkedIn_agent(state: ContentState) -> ContentState:
        result = get_ai_response(state, AgentPrompts.LINKEDIN_AGENT_PROMPT, state["social_media"].get('linkedIn_agent'), tools=[])
        state["social_media_response"]["linkedIn_agent"] = result
        state["visited_agents"].append("linkedIn_agent")
        return state

    def finalize_social_media_output(state: ContentState) -> ContentState:
        state["visited_agents"].append("social_media_agent")
        return state