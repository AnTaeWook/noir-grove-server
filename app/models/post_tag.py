from sqlalchemy import Column, Integer, String, ForeignKey, DateTime
from app.models.base import Base, SoftDeleteMixin
from datetime import datetime

class PostTag(Base, SoftDeleteMixin):
    __tablename__ = "post_tags"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    post_id = Column(Integer, ForeignKey('posts.id'), nullable=False, index=True)
    tag = Column(String(50), nullable=False, index=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
