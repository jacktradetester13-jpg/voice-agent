from typing import TypedDict, List

class ContentState(TypedDict, total=False):
    user_input: str
    prompt: str
    visited_agents: List[str]
    keywords: List[str]
    seo_keywords: List[str]
    research_data: str
    draft_content: str
    generated_output: str
    tags: List[str]
    search_url: List[str]
    title: str
    llm_model: str
    llm_model_type: str
    social_media: dict
    social_media_response: dict
    con_id: str
    history: List
    transcription: str
    youtube: dict
    agents_prompt: dict
    pdf_url: List[str]