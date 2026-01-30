from app.models.user import User
from app.models.follow import Follow
from app.utils.database import get_db_session
from app.utils.s3 import upload_image, delete_image
from fastapi import HTTPException, UploadFile
from datetime import datetime
from typing import Optional

class UserService:
    @staticmethod
    def get_user_by_id(user_id: int) -> User:
        with get_db_session() as db:
            user = db.query(User).filter(User.id == user_id, User.deleted_at.is_(None)).first()
            if not user:
                raise HTTPException(status_code=404, detail="User not found")
            return user
    
    @staticmethod
    def update_user_profile(user_id: int, name: Optional[str], profile_picture: Optional[UploadFile], team_affiliation: Optional[str]) -> User:
        with get_db_session() as db:
            user = db.query(User).filter(User.id == user_id, User.deleted_at.is_(None)).first()
            if not user:
                raise HTTPException(status_code=404, detail="User not found")
            
            if name:
                user.name = name
            
            if profile_picture:
                if user.profile_picture_url:
                    delete_image(user.profile_picture_url)
                user.profile_picture_url = upload_image(profile_picture, "profiles")
            
            if team_affiliation and user.user_type == 'artist':
                user.team_affiliation = team_affiliation
            
            user.updated_at = datetime.utcnow()
            return user
    
    @staticmethod
    def search_users(query: str, cursor: Optional[str] = None, limit: int = 20) -> dict:
        with get_db_session() as db:
            q = db.query(User).filter(User.deleted_at.is_(None))
            q = q.filter((User.username.like(f'{query}%')) | (User.name.like(f'{query}%')))
            
            if cursor:
                cursor_time = datetime.fromisoformat(cursor)
                q = q.filter(User.created_at < cursor_time)
            
            q = q.order_by(User.created_at.desc())
            users = q.limit(limit + 1).all()
            
            has_more = len(users) > limit
            if has_more:
                users = users[:limit]
                next_cursor = users[-1].created_at.isoformat()
            else:
                next_cursor = None
            
            return {"users": users, "next_cursor": next_cursor}
    
    @staticmethod
    def get_followers(user_id: int) -> list[User]:
        with get_db_session() as db:
            follows = db.query(Follow).filter(Follow.following_id == user_id, Follow.deleted_at.is_(None)).all()
            follower_ids = [f.follower_id for f in follows]
            return db.query(User).filter(User.id.in_(follower_ids), User.deleted_at.is_(None)).all()
    
    @staticmethod
    def get_following(user_id: int) -> list[User]:
        with get_db_session() as db:
            follows = db.query(Follow).filter(Follow.follower_id == user_id, Follow.deleted_at.is_(None)).all()
            following_ids = [f.following_id for f in follows]
            return db.query(User).filter(User.id.in_(following_ids), User.deleted_at.is_(None)).all()
    
    @staticmethod
    def delete_user(user_id: int):
        with get_db_session() as db:
            user = db.query(User).filter(User.id == user_id, User.deleted_at.is_(None)).first()
            if not user:
                raise HTTPException(status_code=404, detail="User not found")
            
            user.soft_delete()
            db.query(Follow).filter(
                (Follow.follower_id == user_id) | (Follow.following_id == user_id)
            ).update({"deleted_at": datetime.utcnow()})
