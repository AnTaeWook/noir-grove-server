from sqlalchemy import Column, Integer, String, Enum, DateTime
from sqlalchemy.orm import relationship
from app.models.base import Base, SoftDeleteMixin
from datetime import datetime

class User(Base, SoftDeleteMixin):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    username = Column(String(30), unique=True, nullable=False, index=True)
    name = Column(String(100), nullable=False)
    user_type = Column(Enum('regular', 'artist'), nullable=False)
    profile_picture_url = Column(String(500), nullable=True)
    team_affiliation = Column(String(100), nullable=True)
    follower_count = Column(Integer, default=0)
    following_count = Column(Integer, default=0)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Social relationships
    following_relationships = relationship("Follow", foreign_keys="Follow.follower_id", back_populates="follower", cascade="all, delete-orphan")
    follower_relationships = relationship("Follow", foreign_keys="Follow.following_id", back_populates="following", cascade="all, delete-orphan")
    likes = relationship("Like", back_populates="user", cascade="all, delete-orphan")
    favorites = relationship("Favorite", back_populates="user", cascade="all, delete-orphan")
    comments = relationship("Comment", back_populates="user", cascade="all, delete-orphan")
    
    # Artist relationships
    timeline_events = relationship("ArtistTimeline", back_populates="user", cascade="all, delete-orphan")
