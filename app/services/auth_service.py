from app.models.user import User
from app.utils.database import get_db_session
from app.utils.auth import hash_password, verify_password
from app.utils.jwt import create_access_token, create_refresh_token, decode_token
from fastapi import HTTPException

class AuthService:
    @staticmethod
    def register_user(email: str, password: str, username: str, user_type: str) -> dict:
        with get_db_session() as db:
            if db.query(User).filter(User.email == email.lower(), User.deleted_at.is_(None)).first():
                raise HTTPException(status_code=409, detail="Email already exists")
            
            if db.query(User).filter(User.username == username, User.deleted_at.is_(None)).first():
                raise HTTPException(status_code=409, detail="Username already exists")
            
            user = User(
                email=email.lower(),
                password_hash=hash_password(password),
                username=username,
                name=username,
                user_type=user_type
            )
            db.add(user)
            db.flush()
            
            access_token = create_access_token(user.id, user.user_type)
            refresh_token = create_refresh_token(user.id)
            
            return {
                "access_token": access_token,
                "refresh_token": refresh_token,
                "user": user
            }
    
    @staticmethod
    def login_user(email: str, password: str) -> dict:
        with get_db_session() as db:
            user = db.query(User).filter(User.email == email.lower(), User.deleted_at.is_(None)).first()
            if not user or not verify_password(password, user.password_hash):
                raise HTTPException(status_code=401, detail="Invalid credentials")
            
            access_token = create_access_token(user.id, user.user_type)
            refresh_token = create_refresh_token(user.id)
            
            return {
                "access_token": access_token,
                "refresh_token": refresh_token,
                "user": user
            }
    
    @staticmethod
    def refresh_token(refresh_token: str) -> dict:
        try:
            payload = decode_token(refresh_token)
            user_id = payload["user_id"]
        except Exception:
            raise HTTPException(status_code=401, detail="Invalid or expired token")
        
        with get_db_session() as db:
            user = db.query(User).filter(User.id == user_id, User.deleted_at.is_(None)).first()
            if not user:
                raise HTTPException(status_code=401, detail="User not found")
            
            access_token = create_access_token(user.id, user.user_type)
            return {"access_token": access_token}
