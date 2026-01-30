from pydantic import BaseModel, Field, validator
from typing import Optional
from app.schemas.user_schemas import UserResponse

class ImageResponse(BaseModel):
    id: int
    image_url: str
    display_order: int
    
    class Config:
        from_attributes = True

class TagResponse(BaseModel):
    id: int
    tag: str
    
    class Config:
        from_attributes = True

class PostResponse(BaseModel):
    id: int
    user_id: int
    caption: Optional[str]
    location: Optional[str]
    created_at: str
    updated_at: str
    images: list[ImageResponse]
    tags: list[TagResponse]
    author: UserResponse
    
    class Config:
        from_attributes = True

class PostUpdateRequest(BaseModel):
    caption: Optional[str] = Field(None, max_length=2000)
    location: Optional[str] = Field(None, max_length=200)
    
    @validator('caption')
    def sanitize_caption(cls, v):
        if v:
            return v.replace('<', '&lt;').replace('>', '&gt;')
        return v

class PostListResponse(BaseModel):
    posts: list[PostResponse]
    next_cursor: Optional[str]
