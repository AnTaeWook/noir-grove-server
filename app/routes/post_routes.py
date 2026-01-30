from fastapi import APIRouter, Request, File, UploadFile, Form
from app.schemas.post_schemas import PostResponse, PostUpdateRequest, PostListResponse
from app.schemas.user_schemas import UserResponse
from app.services.post_service import PostService
from typing import Optional

router = APIRouter(prefix="/posts", tags=["Posts"])

@router.post("", response_model=PostResponse)
def create_post(
    request: Request,
    caption: Optional[str] = Form(None),
    location: Optional[str] = Form(None),
    images: list[UploadFile] = File(...)
):
    user_id = request.state.user_id
    post = PostService.create_post(user_id, caption, location, images)
    
    return PostResponse(
        id=post.id,
        user_id=post.user_id,
        caption=post.caption,
        location=post.location,
        created_at=post.created_at.isoformat(),
        updated_at=post.updated_at.isoformat(),
        images=[{"id": img.id, "image_url": img.image_url, "display_order": img.display_order} for img in post.images if not img.deleted_at],
        tags=[{"id": tag.id, "tag": tag.tag} for tag in post.tags if not tag.deleted_at],
        author=UserResponse(
            id=post.author.id,
            email=post.author.email,
            username=post.author.username,
            name=post.author.name,
            user_type=post.author.user_type,
            profile_picture_url=post.author.profile_picture_url,
            team_affiliation=post.author.team_affiliation,
            created_at=post.author.created_at.isoformat()
        )
    )

@router.get("/{post_id}", response_model=PostResponse)
def get_post(post_id: int):
    post = PostService.get_post(post_id)
    
    return PostResponse(
        id=post.id,
        user_id=post.user_id,
        caption=post.caption,
        location=post.location,
        created_at=post.created_at.isoformat(),
        updated_at=post.updated_at.isoformat(),
        images=[{"id": img.id, "image_url": img.image_url, "display_order": img.display_order} for img in post.images if not img.deleted_at],
        tags=[{"id": tag.id, "tag": tag.tag} for tag in post.tags if not tag.deleted_at],
        author=UserResponse(
            id=post.author.id,
            email=post.author.email,
            username=post.author.username,
            name=post.author.name,
            user_type=post.author.user_type,
            profile_picture_url=post.author.profile_picture_url,
            team_affiliation=post.author.team_affiliation,
            created_at=post.author.created_at.isoformat()
        )
    )

@router.put("/{post_id}", response_model=PostResponse)
def update_post(post_id: int, request: Request, update_data: PostUpdateRequest):
    user_id = request.state.user_id
    post = PostService.update_post(post_id, user_id, update_data.caption, update_data.location)
    
    return PostResponse(
        id=post.id,
        user_id=post.user_id,
        caption=post.caption,
        location=post.location,
        created_at=post.created_at.isoformat(),
        updated_at=post.updated_at.isoformat(),
        images=[{"id": img.id, "image_url": img.image_url, "display_order": img.display_order} for img in post.images if not img.deleted_at],
        tags=[{"id": tag.id, "tag": tag.tag} for tag in post.tags if not tag.deleted_at],
        author=UserResponse(
            id=post.author.id,
            email=post.author.email,
            username=post.author.username,
            name=post.author.name,
            user_type=post.author.user_type,
            profile_picture_url=post.author.profile_picture_url,
            team_affiliation=post.author.team_affiliation,
            created_at=post.author.created_at.isoformat()
        )
    )

@router.delete("/{post_id}")
def delete_post(post_id: int, request: Request):
    user_id = request.state.user_id
    PostService.delete_post(post_id, user_id)
    return {"message": "Post deleted successfully"}

@router.get("/feed", response_model=PostListResponse)
def get_feed(request: Request, cursor: Optional[str] = None, limit: int = 20):
    user_id = request.state.user_id
    result = PostService.get_feed(user_id, cursor, limit)
    
    posts = [
        PostResponse(
            id=p.id,
            user_id=p.user_id,
            caption=p.caption,
            location=p.location,
            created_at=p.created_at.isoformat(),
            updated_at=p.updated_at.isoformat(),
            images=[{"id": img.id, "image_url": img.image_url, "display_order": img.display_order} for img in p.images if not img.deleted_at],
            tags=[{"id": tag.id, "tag": tag.tag} for tag in p.tags if not tag.deleted_at],
            author=UserResponse(
                id=p.author.id,
                email=p.author.email,
                username=p.author.username,
                name=p.author.name,
                user_type=p.author.user_type,
                profile_picture_url=p.author.profile_picture_url,
                team_affiliation=p.author.team_affiliation,
                created_at=p.author.created_at.isoformat()
            )
        )
        for p in result["posts"]
    ]
    
    return PostListResponse(posts=posts, next_cursor=result["next_cursor"])
