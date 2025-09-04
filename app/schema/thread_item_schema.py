from typing import Optional, List
from bson import ObjectId
from app.schema import BaseSchema

class ThreadItemSchema(BaseSchema):
    user_input: str
    title: str
    generated_output: str
    tags: List[str]
    social_media_response: Optional[dict] = None
    created_by: Optional[str] = None
    created_at: int = None
    updated_by: Optional[str] = None
    updated_at: int = None
    con_id: str
    agents_prompt: dict
    social_media: Optional[dict] = None
    seo_keywords: Optional[List[str]] = None
    search_url: Optional[List] = None
    llm_model: str = None
    llm_model_type: Optional[str] = None
    favorite: int
    type: int
    isPost: bool
    post_id: Optional[str] = None
    priority: int
    notes: Optional[List[str]] = None
    youtube: Optional[dict] = None

    class Config:
        json_encoders = {ObjectId: str}
        allow_population_by_field_name = True
