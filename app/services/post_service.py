from app.models.post import Post
from app.models.post_image import PostImage
from app.models.post_tag import PostTag
from app.models.follow import Follow
from app.utils.database import get_db_session
from app.utils.s3 import upload_post_image, delete_post_image
from app.utils.hashtag import extract_hashtags
from fastapi import HTTPException, UploadFile
from datetime import datetime
from typing import Optional

class PostService:
    @staticmethod
    def create_post(user_id: int, caption: Optional[str], location: Optional[str], images: list[UploadFile]) -> Post:
        if not images or len(images) == 0:
            raise HTTPException(status_code=400, detail="At least 1 image required")
        
        if len(images) > 10:
            raise HTTPException(status_code=400, detail="Maximum 10 images allowed")
        
        uploaded_urls = []
        
        try:
            # Upload images
            for img in images:
                url = upload_post_image(img)
                uploaded_urls.append(url)
            
            # Create post
            with get_db_session() as db:
                post = Post(user_id=user_id, caption=caption, location=location)
                db.add(post)
                db.flush()
                
                # Create images
                for idx, url in enumerate(uploaded_urls):
                    post_image = PostImage(post_id=post.id, image_url=url, display_order=idx)
                    db.add(post_image)
                
                # Extract and create tags
                if caption:
                    tags = extract_hashtags(caption)
                    for tag in tags:
                        post_tag = PostTag(post_id=post.id, tag=tag)
                        db.add(post_tag)
                
                db.commit()
                db.refresh(post)
                return post
                
        except Exception as e:
            # Cleanup uploaded images on error
            for url in uploaded_urls:
                try:
                    delete_post_image(url)
                except:
                    pass
            raise
    
    @staticmethod
    def get_post(post_id: int) -> Post:
        with get_db_session() as db:
            post = db.query(Post).filter(Post.id == post_id, Post.deleted_at.is_(None)).first()
            if not post:
                raise HTTPException(status_code=404, detail="Post not found")
            return post
    
    @staticmethod
    def update_post(post_id: int, user_id: int, caption: Optional[str], location: Optional[str]) -> Post:
        with get_db_session() as db:
            post = db.query(Post).filter(Post.id == post_id, Post.deleted_at.is_(None)).first()
            if not post:
                raise HTTPException(status_code=404, detail="Post not found")
            
            if post.user_id != user_id:
                raise HTTPException(status_code=403, detail="Not authorized")
            
            # Update caption and location
            if caption is not None:
                post.caption = caption
                
                # Re-extract tags
                db.query(PostTag).filter(PostTag.post_id == post_id).update({"deleted_at": datetime.utcnow()})
                
                tags = extract_hashtags(caption)
                for tag in tags:
                    post_tag = PostTag(post_id=post.id, tag=tag)
                    db.add(post_tag)
            
            if location is not None:
                post.location = location
            
            post.updated_at = datetime.utcnow()
            db.commit()
            db.refresh(post)
            return post
    
    @staticmethod
    def delete_post(post_id: int, user_id: int):
        with get_db_session() as db:
            post = db.query(Post).filter(Post.id == post_id, Post.deleted_at.is_(None)).first()
            if not post:
                raise HTTPException(status_code=404, detail="Post not found")
            
            if post.user_id != user_id:
                raise HTTPException(status_code=403, detail="Not authorized")
            
            # Soft delete post
            post.soft_delete()
            
            # Cascade to images and tags
            db.query(PostImage).filter(PostImage.post_id == post_id).update({"deleted_at": datetime.utcnow()})
            db.query(PostTag).filter(PostTag.post_id == post_id).update({"deleted_at": datetime.utcnow()})
            
            db.commit()
    
    @staticmethod
    def get_user_posts(user_id: int, cursor: Optional[str] = None, limit: int = 20) -> dict:
        with get_db_session() as db:
            query = db.query(Post).filter(Post.user_id == user_id, Post.deleted_at.is_(None))
            
            if cursor:
                cursor_time = datetime.fromisoformat(cursor)
                query = query.filter(Post.created_at < cursor_time)
            
            posts = query.order_by(Post.created_at.desc()).limit(limit + 1).all()
            
            has_more = len(posts) > limit
            if has_more:
                posts = posts[:limit]
                next_cursor = posts[-1].created_at.isoformat()
            else:
                next_cursor = None
            
            return {"posts": posts, "next_cursor": next_cursor}
    
    @staticmethod
    def get_feed(user_id: int, cursor: Optional[str] = None, limit: int = 20) -> dict:
        with get_db_session() as db:
            # Get followed user IDs
            follows = db.query(Follow).filter(Follow.follower_id == user_id, Follow.deleted_at.is_(None)).all()
            following_ids = [f.following_id for f in follows]
            
            if not following_ids:
                return {"posts": [], "next_cursor": None}
            
            query = db.query(Post).filter(Post.user_id.in_(following_ids), Post.deleted_at.is_(None))
            
            if cursor:
                cursor_time = datetime.fromisoformat(cursor)
                query = query.filter(Post.created_at < cursor_time)
            
            posts = query.order_by(Post.created_at.desc()).limit(limit + 1).all()
            
            has_more = len(posts) > limit
            if has_more:
                posts = posts[:limit]
                next_cursor = posts[-1].created_at.isoformat()
            else:
                next_cursor = None
            
            return {"posts": posts, "next_cursor": next_cursor}
