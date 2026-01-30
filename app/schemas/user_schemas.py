from pydantic import BaseModel, Field
from fastapi import UploadFile
from typing import Optional

class UserResponse(BaseModel):
    id: int
    email: str
    username: str
    name: str
    user_type: str
    profile_picture_url: Optional[str]
    team_affiliation: Optional[str]
    created_at: str
    
    class Config:
        from_attributes = True

class UserUpdateRequest(BaseModel):
    name: Optional[str] = Field(None, max_length=100)
    team_affiliation: Optional[str] = Field(None, max_length=100)

class UserSearchResponse(BaseModel):
    users: list[UserResponse]
    next_cursor: Optional[str]
