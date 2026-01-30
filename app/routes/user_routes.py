from fastapi import APIRouter, Request, File, UploadFile, Form, HTTPException
from app.schemas.user_schemas import UserResponse, UserSearchResponse, UserUpdateRequest
from app.services.user_service import UserService
from typing import Optional

router = APIRouter(prefix="/users", tags=["Users"])

@router.get("/{user_id}", response_model=UserResponse)
def get_user(user_id: int):
    user = UserService.get_user_by_id(user_id)
    return UserResponse(
        id=user.id,
        email=user.email,
        username=user.username,
        name=user.name,
        user_type=user.user_type,
        profile_picture_url=user.profile_picture_url,
        team_affiliation=user.team_affiliation,
        created_at=user.created_at.isoformat()
    )

@router.put("/{user_id}", response_model=UserResponse)
def update_user(
    user_id: int,
    request: Request,
    name: Optional[str] = Form(None),
    profile_picture: Optional[UploadFile] = File(None),
    team_affiliation: Optional[str] = Form(None)
):
    if request.state.user_id != user_id:
        raise HTTPException(status_code=403, detail="Forbidden")
    
    user = UserService.update_user_profile(user_id, name, profile_picture, team_affiliation)
    return UserResponse(
        id=user.id,
        email=user.email,
        username=user.username,
        name=user.name,
        user_type=user.user_type,
        profile_picture_url=user.profile_picture_url,
        team_affiliation=user.team_affiliation,
        created_at=user.created_at.isoformat()
    )

@router.delete("/{user_id}")
def delete_user(user_id: int, request: Request):
    if request.state.user_id != user_id:
        raise HTTPException(status_code=403, detail="Forbidden")
    
    UserService.delete_user(user_id)
    return {"message": "User deleted successfully"}

@router.get("/search", response_model=UserSearchResponse)
def search_users(query: str, cursor: Optional[str] = None, limit: int = 20):
    result = UserService.search_users(query, cursor, limit)
    users = [UserResponse(
        id=u.id,
        email=u.email,
        username=u.username,
        name=u.name,
        user_type=u.user_type,
        profile_picture_url=u.profile_picture_url,
        team_affiliation=u.team_affiliation,
        created_at=u.created_at.isoformat()
    ) for u in result["users"]]
    return UserSearchResponse(users=users, next_cursor=result["next_cursor"])

@router.get("/{user_id}/followers", response_model=list[UserResponse])
def get_followers(user_id: int):
    users = UserService.get_followers(user_id)
    return [UserResponse(
        id=u.id,
        email=u.email,
        username=u.username,
        name=u.name,
        user_type=u.user_type,
        profile_picture_url=u.profile_picture_url,
        team_affiliation=u.team_affiliation,
        created_at=u.created_at.isoformat()
    ) for u in users]

@router.get("/{user_id}/following", response_model=list[UserResponse])
def get_following(user_id: int):
    users = UserService.get_following(user_id)
    return [UserResponse(
        id=u.id,
        email=u.email,
        username=u.username,
        name=u.name,
        user_type=u.user_type,
        profile_picture_url=u.profile_picture_url,
        team_affiliation=u.team_affiliation,
        created_at=u.created_at.isoformat()
    ) for u in users]
