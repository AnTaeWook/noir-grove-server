from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional
from app.utils.database import get_db_session
from app.services.social_service import SocialService
from app.models.follow import Follow
from app.schemas.social_schemas import (
    FollowRequest, CommentCreateRequest, FollowResponse, 
    LikeResponse, FavoriteResponse, CommentResponse,
    PaginatedFollowers, PaginatedComments, UserBasic
)
from app.schemas.post_schemas import PostResponse
from app.middleware.jwt_middleware import get_current_user

router = APIRouter(prefix="/social", tags=["social"])

# Follow endpoints
@router.post("/follow", response_model=FollowResponse)
async def follow_user(
    request: FollowRequest,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db_session)
):
    service = SocialService(db)
    
    try:
        success = service.follow_user(current_user["user_id"], request.following_id)
        if not success:
            raise HTTPException(status_code=400, detail="Already following this user")
        
        # Return follow relationship info
        follow = db.query(Follow).filter(
            Follow.follower_id == current_user["user_id"],
            Follow.following_id == request.following_id
        ).first()
        
        return FollowResponse(
            id=follow.id,
            follower_id=follow.follower_id,
            following_id=follow.following_id,
            created_at=follow.created_at
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.delete("/follow/{following_id}")
async def unfollow_user(
    following_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db_session)
):
    service = SocialService(db)
    
    success = service.unfollow_user(current_user["user_id"], following_id)
    if not success:
        raise HTTPException(status_code=404, detail="Follow relationship not found")
    
    return {"message": "Successfully unfollowed user"}

@router.get("/users/{user_id}/followers", response_model=PaginatedFollowers)
async def get_followers(
    user_id: int,
    cursor: Optional[str] = Query(None),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db_session)
):
    service = SocialService(db)
    followers, next_cursor = service.get_followers(user_id, cursor, limit)
    
    return PaginatedFollowers(
        users=[UserBasic.from_orm(user) for user in followers],
        next_cursor=next_cursor,
        has_next=next_cursor is not None
    )

@router.get("/users/{user_id}/following", response_model=PaginatedFollowers)
async def get_following(
    user_id: int,
    cursor: Optional[str] = Query(None),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db_session)
):
    service = SocialService(db)
    following, next_cursor = service.get_following(user_id, cursor, limit)
    
    return PaginatedFollowers(
        users=[UserBasic.from_orm(user) for user in following],
        next_cursor=next_cursor,
        has_next=next_cursor is not None
    )

# Like endpoints
@router.post("/posts/{post_id}/like", response_model=LikeResponse)
async def toggle_like(
    post_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db_session)
):
    service = SocialService(db)
    liked, like_count = service.toggle_like(current_user["user_id"], post_id)
    
    return LikeResponse(liked=liked, like_count=like_count)

@router.get("/posts/{post_id}/like-status")
async def get_like_status(
    post_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db_session)
):
    service = SocialService(db)
    is_liked = service.is_liked(current_user["user_id"], post_id)
    
    # Get current like count
    from app.models.post import Post
    post = db.query(Post).filter(Post.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    
    return LikeResponse(liked=is_liked, like_count=post.like_count)

# Favorite endpoints
@router.post("/posts/{post_id}/favorite", response_model=FavoriteResponse)
async def toggle_favorite(
    post_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db_session)
):
    service = SocialService(db)
    favorited, favorite_count = service.toggle_favorite(current_user["user_id"], post_id)
    
    return FavoriteResponse(favorited=favorited, favorite_count=favorite_count)

@router.get("/favorites")
async def get_favorites(
    cursor: Optional[str] = Query(None),
    limit: int = Query(20, ge=1, le=100),
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db_session)
):
    service = SocialService(db)
    posts, next_cursor = service.get_favorites(current_user["user_id"], cursor, limit)
    
    return {
        "posts": [PostResponse.from_orm(post) for post in posts],
        "next_cursor": next_cursor,
        "has_next": next_cursor is not None
    }

# Comment endpoints
@router.post("/posts/{post_id}/comments", response_model=CommentResponse)
async def create_comment(
    post_id: int,
    request: CommentCreateRequest,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db_session)
):
    service = SocialService(db)
    
    try:
        comment = service.create_comment(
            current_user["user_id"], 
            post_id, 
            request.content, 
            request.parent_comment_id
        )
        
        return CommentResponse(
            id=comment.id,
            user_id=comment.user_id,
            post_id=comment.post_id,
            parent_comment_id=comment.parent_comment_id,
            content=comment.content,
            is_deleted=comment.is_deleted,
            created_at=comment.created_at,
            user=UserBasic.from_orm(comment.user),
            replies=[]
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/posts/{post_id}/comments", response_model=PaginatedComments)
async def get_comments(
    post_id: int,
    db: Session = Depends(get_db_session)
):
    service = SocialService(db)
    comments = service.get_comments(post_id)
    
    return PaginatedComments(
        comments=comments,
        total_count=len(comments)
    )

@router.delete("/comments/{comment_id}")
async def delete_comment(
    comment_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db_session)
):
    service = SocialService(db)
    
    try:
        success = service.delete_comment(current_user["user_id"], comment_id)
        if not success:
            raise HTTPException(status_code=404, detail="Comment not found")
        
        return {"message": "Comment deleted successfully"}
    except PermissionError as e:
        raise HTTPException(status_code=403, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
