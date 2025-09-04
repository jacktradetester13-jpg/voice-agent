from typing import Optional, List
from datetime import datetime
from bson import ObjectId
from pydantic import Field
from . import BaseSchema, PyObjectId

class ConversationSchema(BaseSchema):
    id: Optional[PyObjectId] = Field(alias="_id")
    title: str
    created_by: str
    created_at: int
    updated_by: str
    updated_at: int

    class Config:
        json_encoders = {ObjectId: str}
        allow_population_by_field_name = True
