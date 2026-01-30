from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.utils.database import get_db_session
from app.services.artist_service import ArtistService
from app.schemas.artist_schemas import (
    TimelineEventCreate, TimelineEventUpdate, TimelineEventResponse,
    ArtistGalleryResponse, ArtistTimelineResponse
)
from app.schemas.post_schemas import PostResponse
from app.middleware.jwt_middleware import get_current_user

router = APIRouter(prefix="/artists", tags=["artists"])

@router.get("/{user_id}/gallery", response_model=ArtistGalleryResponse)
async def get_artist_gallery(
    user_id: int,
    db: Session = Depends(get_db_session)
):
    service = ArtistService(db)
    
    try:
        posts = service.get_artist_gallery(user_id)
        return ArtistGalleryResponse(
            posts=[PostResponse.from_orm(post) for post in posts],
            total_count=len(posts)
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

@router.get("/{user_id}/timeline", response_model=ArtistTimelineResponse)
async def get_artist_timeline(
    user_id: int,
    db: Session = Depends(get_db_session)
):
    service = ArtistService(db)
    
    try:
        events = service.get_artist_timeline(user_id)
        return ArtistTimelineResponse(
            events=[TimelineEventResponse.from_orm(event) for event in events],
            total_count=len(events)
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

@router.post("/timeline", response_model=TimelineEventResponse)
async def create_timeline_event(
    event_data: TimelineEventCreate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db_session)
):
    service = ArtistService(db)
    
    try:
        event = service.create_timeline_event(current_user["user_id"], event_data)
        return TimelineEventResponse.from_orm(event)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.put("/timeline/{event_id}", response_model=TimelineEventResponse)
async def update_timeline_event(
    event_id: int,
    event_data: TimelineEventUpdate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db_session)
):
    service = ArtistService(db)
    
    try:
        event = service.update_timeline_event(current_user["user_id"], event_id, event_data)
        return TimelineEventResponse.from_orm(event)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except PermissionError as e:
        raise HTTPException(status_code=403, detail=str(e))

@router.delete("/timeline/{event_id}")
async def delete_timeline_event(
    event_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db_session)
):
    service = ArtistService(db)
    
    try:
        success = service.delete_timeline_event(current_user["user_id"], event_id)
        if not success:
            raise HTTPException(status_code=404, detail="Timeline event not found")
        
        return {"message": "Timeline event deleted successfully"}
    except PermissionError as e:
        raise HTTPException(status_code=403, detail=str(e))
