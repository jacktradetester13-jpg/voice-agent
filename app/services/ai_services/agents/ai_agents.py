from ..state import ContentState
from ..tools import extract_text_from_pdf, web_search, youtube_transcription, webpage_crawler
from .react_agent import get_ai_response
from app.constants import AgentPrompts
from langchain_core.messages.ai import AIMessage

class AIAgents:
    def seo_agent(state: ContentState) -> ContentState:
        prompt = state["agents_prompt"].get('seo_agent')
        result = get_ai_response(state, AgentPrompts.SEO_AGENT_PROMPT, prompt, tools=[])
        state["prompt"] = result
        state["visited_agents"].append("seo_agent")
        return state

    def research_agent(state: ContentState) -> ContentState:
        tools = [web_search]
        prompt = state["agents_prompt"].get('research_agent')
        state["prompt"] = get_ai_response(state, AgentPrompts.RESEARCH_AGENT_PROMPT, prompt, tools)
        state["visited_agents"].append("research_agent")
        return state

    def draft_agent(state: ContentState) -> ContentState:
        prompt = state["agents_prompt"].get('draft_agent')
        result = get_ai_response(state, AgentPrompts.SEO_AGENT_PROMPT, prompt, tools=[])
        state["prompt"] = result
        state["visited_agents"].append("draft_agent")
        return state
    
    def redraft_agent(state: ContentState) -> ContentState:
        prompt = state["agents_prompt"].get('redraft_agent')
        result = get_ai_response(state, AgentPrompts.REDRAFT_AGENT_PROMPT, prompt, tools=[])
        state["prompt"] = result
        state["visited_agents"].append("redraft_agent")
        return state

    def url_extraction_agent(state: ContentState) -> ContentState:
        urls = state["search_url"]
        prompt = state["agents_prompt"].get('url_extraction_agent') + "\n search url: " + str(urls)
        state["prompt"] = get_ai_response(state, AgentPrompts.URL_EXTRACTION_AGENT_PROMPT, prompt, tools=[webpage_crawler])
        state["visited_agents"].append("url_extraction_agent")
        return state

    def pdf_extraction_agent(state: ContentState) -> ContentState:
        pdfs = state.get('pdf_url')
        text = ""
        for url in pdfs:
            results = extract_text_from_pdf.invoke({"pdf_path": url, "state": state})
            # messages = results[0]["messages"]
            ai_message = [message.content for message in results if isinstance(message, AIMessage)]
            text += "\n".join(ai_message)

        state["visited_agents"].append("pdf_extraction_agent")
        state["prompt"] = get_ai_response(state, AgentPrompts.PDF_EXTRACTION_AGENT_PROMPT, state["agents_prompt"].get('pdf_extraction_agent') + "\n pdf extracted content: " + text, tools=[])
        return state
    
    def youtube_transcription_agent(state: ContentState) -> ContentState:
        youtube_data = state.get("youtube", {})
        url = youtube_data.get("url")
        language = youtube_data.get("lang", "en")
        # try:
        #     transcript = youtube_transcription.invoke({"url": url, "lang": language})
        #     print("\n transcript: " + str(transcript))
        # except Exception as e:
        #     print(e)
        #     transcript = e
        state["prompt"] = get_ai_response(state, AgentPrompts.YOUTUBE_TRANSCRIPTION_AGENT_PROMPT, state["agents_prompt"].get('youtube_transcription_agent') + "\n url: " + str(url) + "\nlang: " + str(language), tools=[youtube_transcription])
        state["visited_agents"].append("youtube_transcription_agent")
        return state

    def finalize_output(state: ContentState) -> ContentState:
        state["title"] = get_ai_response(state, AgentPrompts.OUTPUT_AGENT_PROMPT, 'Context: ' + (state.get("prompt") or state.get("user_input")), tools=[])
        state["generated_output"] = state.get("prompt", "")
        return state
