from pydantic import BaseModel, validator
from typing import Optional, List
from datetime import datetime

class MessageCreateRequest(BaseModel):
    receiver_id: int
    content: Optional[str] = None
    
    @validator('content')
    def validate_content(cls, v):
        if v and len(v.strip()) > 1000:
            raise ValueError('Message content cannot exceed 1000 characters')
        return v.strip() if v else None

class MessageResponse(BaseModel):
    id: int
    sender_id: int
    receiver_id: int
    content: Optional[str]
    image_url: Optional[str]
    created_at: datetime
    sender: 'UserBasic'
    
    class Config:
        from_attributes = True

class ConversationResponse(BaseModel):
    user: 'UserBasic'
    last_message: Optional[MessageResponse]
    unread_count: int

class ConversationListResponse(BaseModel):
    conversations: List[ConversationResponse]

class MessageListResponse(BaseModel):
    messages: List[MessageResponse]
    next_cursor: Optional[str]
    has_next: bool

# Import UserBasic from social schemas
from app.schemas.social_schemas import UserBasic
MessageResponse.model_rebuild()
ConversationResponse.model_rebuild()
