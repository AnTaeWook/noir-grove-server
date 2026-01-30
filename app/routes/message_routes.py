from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile, File, Form
from sqlalchemy.orm import Session
from typing import Optional
from app.utils.database import get_db_session
from app.services.message_service import MessageService
from app.schemas.message_schemas import (
    MessageCreateRequest, MessageResponse, ConversationListResponse,
    MessageListResponse, UserBasic
)
from app.middleware.jwt_middleware import get_current_user

router = APIRouter(prefix="/messages", tags=["messages"])

@router.post("/send", response_model=MessageResponse)
async def send_message(
    receiver_id: int = Form(...),
    content: Optional[str] = Form(None),
    image: Optional[UploadFile] = File(None),
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db_session)
):
    service = MessageService(db)
    
    try:
        message = service.send_message(
            current_user["user_id"], 
            receiver_id, 
            content,
            image
        )
        
        return MessageResponse(
            id=message.id,
            sender_id=message.sender_id,
            receiver_id=message.receiver_id,
            content=message.content,
            image_url=message.image_url,
            created_at=message.created_at,
            sender=UserBasic.from_orm(message.sender)
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/conversations", response_model=ConversationListResponse)
async def get_conversations(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db_session)
):
    service = MessageService(db)
    conversations = service.get_conversations(current_user["user_id"])
    
    return ConversationListResponse(conversations=conversations)

@router.get("/conversations/{user_id}", response_model=MessageListResponse)
async def get_conversation_messages(
    user_id: int,
    cursor: Optional[str] = Query(None),
    limit: int = Query(50, ge=1, le=100),
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db_session)
):
    service = MessageService(db)
    messages, next_cursor = service.get_conversation_messages(
        current_user["user_id"], 
        user_id, 
        cursor, 
        limit
    )
    
    return MessageListResponse(
        messages=[MessageResponse.from_orm(msg) for msg in messages],
        next_cursor=next_cursor,
        has_next=next_cursor is not None
    )
