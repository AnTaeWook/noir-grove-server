from sqlalchemy.orm import Session
from typing import List
from app.models.artist_timeline import ArtistTimeline
from app.models.post import Post
from app.models.user import User
from app.schemas.artist_schemas import TimelineEventCreate, TimelineEventUpdate

class ArtistService:
    def __init__(self, db: Session):
        self.db = db
    
    def get_artist_gallery(self, user_id: int) -> List[Post]:
        # Verify user is an artist
        user = self.db.query(User).filter(User.id == user_id).first()
        if not user or user.user_type != 'artist':
            raise ValueError("User is not an artist")
        
        # Get all posts by the artist, ordered by creation date
        posts = self.db.query(Post).filter(
            Post.user_id == user_id,
            Post.deleted_at.is_(None)
        ).order_by(Post.created_at.desc()).all()
        
        return posts
    
    def get_artist_timeline(self, user_id: int) -> List[ArtistTimeline]:
        # Verify user is an artist
        user = self.db.query(User).filter(User.id == user_id).first()
        if not user or user.user_type != 'artist':
            raise ValueError("User is not an artist")
        
        # Get timeline events ordered by event date (most recent first)
        events = self.db.query(ArtistTimeline).filter(
            ArtistTimeline.user_id == user_id,
            ArtistTimeline.deleted_at.is_(None)
        ).order_by(ArtistTimeline.event_date.desc()).all()
        
        return events
    
    def create_timeline_event(self, user_id: int, event_data: TimelineEventCreate) -> ArtistTimeline:
        # Verify user is an artist
        user = self.db.query(User).filter(User.id == user_id).first()
        if not user or user.user_type != 'artist':
            raise ValueError("Only artists can create timeline events")
        
        event = ArtistTimeline(
            user_id=user_id,
            event_type=event_data.event_type,
            title=event_data.title,
            description=event_data.description,
            location=event_data.location,
            event_date=event_data.event_date
        )
        
        self.db.add(event)
        self.db.commit()
        self.db.refresh(event)
        
        return event
    
    def update_timeline_event(self, user_id: int, event_id: int, event_data: TimelineEventUpdate) -> ArtistTimeline:
        event = self.db.query(ArtistTimeline).filter(
            ArtistTimeline.id == event_id,
            ArtistTimeline.deleted_at.is_(None)
        ).first()
        
        if not event:
            raise ValueError("Timeline event not found")
        
        if event.user_id != user_id:
            raise PermissionError("Not authorized to update this timeline event")
        
        # Update fields if provided
        if event_data.title is not None:
            event.title = event_data.title
        if event_data.description is not None:
            event.description = event_data.description
        if event_data.location is not None:
            event.location = event_data.location
        if event_data.event_date is not None:
            event.event_date = event_data.event_date
        
        self.db.commit()
        self.db.refresh(event)
        
        return event
    
    def delete_timeline_event(self, user_id: int, event_id: int) -> bool:
        event = self.db.query(ArtistTimeline).filter(
            ArtistTimeline.id == event_id,
            ArtistTimeline.deleted_at.is_(None)
        ).first()
        
        if not event:
            return False
        
        if event.user_id != user_id:
            raise PermissionError("Not authorized to delete this timeline event")
        
        # Soft delete
        event.soft_delete()
        self.db.commit()
        
        return True
