from pydantic import BaseModel, validator
from typing import Optional, List
from datetime import datetime
from enum import Enum

class EventType(str, Enum):
    exhibition = "exhibition"
    award = "award"
    education = "education"
    other = "other"

class TimelineEventCreate(BaseModel):
    event_type: EventType
    title: str
    description: Optional[str] = None
    location: Optional[str] = None
    event_date: datetime
    
    @validator('title')
    def validate_title(cls, v):
        if not v or len(v.strip()) < 2:
            raise ValueError('Title must be at least 2 characters')
        if len(v.strip()) > 200:
            raise ValueError('Title cannot exceed 200 characters')
        return v.strip()

class TimelineEventUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    location: Optional[str] = None
    event_date: Optional[datetime] = None

class TimelineEventResponse(BaseModel):
    id: int
    user_id: int
    event_type: EventType
    title: str
    description: Optional[str]
    location: Optional[str]
    event_date: datetime
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

class ArtistGalleryResponse(BaseModel):
    posts: List['PostResponse']
    total_count: int

class ArtistTimelineResponse(BaseModel):
    events: List[TimelineEventResponse]
    total_count: int

# Import PostResponse
from app.schemas.post_schemas import PostResponse
ArtistGalleryResponse.model_rebuild()
