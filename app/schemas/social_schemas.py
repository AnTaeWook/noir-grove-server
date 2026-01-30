from pydantic import BaseModel, validator
from typing import Optional, List
from datetime import datetime

# Request schemas
class FollowRequest(BaseModel):
    following_id: int

class CommentCreateRequest(BaseModel):
    content: str
    parent_comment_id: Optional[int] = None
    
    @validator('content')
    def validate_content(cls, v):
        if not v or not v.strip():
            raise ValueError('Comment content cannot be empty')
        if len(v.strip()) > 500:
            raise ValueError('Comment content cannot exceed 500 characters')
        return v.strip()

# Response schemas
class UserBasic(BaseModel):
    id: int
    username: str
    name: str
    profile_picture_url: Optional[str]
    
    class Config:
        from_attributes = True

class FollowResponse(BaseModel):
    id: int
    follower_id: int
    following_id: int
    created_at: datetime
    
    class Config:
        from_attributes = True

class LikeResponse(BaseModel):
    liked: bool
    like_count: int

class FavoriteResponse(BaseModel):
    favorited: bool
    favorite_count: int

class CommentResponse(BaseModel):
    id: int
    user_id: int
    post_id: int
    parent_comment_id: Optional[int]
    content: str
    is_deleted: bool
    created_at: datetime
    user: UserBasic
    replies: List['CommentResponse'] = []
    
    class Config:
        from_attributes = True

CommentResponse.model_rebuild()

class PaginatedFollowers(BaseModel):
    users: List[UserBasic]
    next_cursor: Optional[str]
    has_next: bool

class PaginatedComments(BaseModel):
    comments: List[CommentResponse]
    total_count: int
