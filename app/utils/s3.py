from fastapi import UploadFile, HTTPException
from app.config import settings
import uuid
import os
from pathlib import Path

# 로컬 개발용 - 파일 시스템 저장
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

POSTS_DIR = UPLOAD_DIR / "posts"
PROFILES_DIR = UPLOAD_DIR / "profiles"
POSTS_DIR.mkdir(parents=True, exist_ok=True)
PROFILES_DIR.mkdir(parents=True, exist_ok=True)

ALLOWED_TYPES = ['image/jpeg', 'image/png', 'image/gif']
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB

def validate_image(file: UploadFile) -> bool:
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(status_code=400, detail="Invalid image format. Only JPEG, PNG, GIF allowed")
    
    # Check file size
    file.file.seek(0, 2)
    size = file.file.tell()
    file.file.seek(0)
    
    if size > MAX_FILE_SIZE:
        raise HTTPException(status_code=400, detail="Image too large (max 10MB)")
    
    return True

def upload_post_image(file: UploadFile) -> str:
    validate_image(file)
    file_extension = file.filename.split('.')[-1]
    file_name = f"{uuid.uuid4()}.{file_extension}"
    file_path = POSTS_DIR / file_name
    
    with open(file_path, "wb") as f:
        f.write(file.file.read())
    
    return f"/uploads/posts/{file_name}"

def upload_image(file: UploadFile, folder: str = "posts") -> str:
    validate_image(file)
    file_extension = file.filename.split('.')[-1]
    file_name = f"{uuid.uuid4()}.{file_extension}"
    
    if folder == "profiles":
        file_path = PROFILES_DIR / file_name
    else:
        file_path = POSTS_DIR / file_name
    
    with open(file_path, "wb") as f:
        f.write(file.file.read())
    
    return f"/uploads/{folder}/{file_name}"

def delete_post_image(image_url: str) -> bool:
    if image_url.startswith("/uploads/"):
        file_path = Path(image_url.lstrip("/"))
        if file_path.exists():
            file_path.unlink()
    return True

def delete_image(image_url: str) -> bool:
    return delete_post_image(image_url)
