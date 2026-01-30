from sqlalchemy import Column, Integer, String, ForeignKey, DateTime
from app.models.base import Base, SoftDeleteMixin
from datetime import datetime

class PostImage(Base, SoftDeleteMixin):
    __tablename__ = "post_images"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    post_id = Column(Integer, ForeignKey('posts.id'), nullable=False, index=True)
    image_url = Column(String(500), nullable=False)
    display_order = Column(Integer, nullable=False)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
