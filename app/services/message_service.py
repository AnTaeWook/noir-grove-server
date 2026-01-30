from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, desc, func
from typing import Optional, List, Tuple, Dict
from app.models.direct_message import DirectMessage
from app.models.user import User
from app.schemas.message_schemas import MessageResponse, ConversationResponse, UserBasic
from app.utils.s3 import upload_image, delete_image
import base64
import json

class MessageService:
    def __init__(self, db: Session):
        self.db = db
    
    def send_message(self, sender_id: int, receiver_id: int, content: Optional[str] = None, image_file=None) -> DirectMessage:
        if not content and not image_file:
            raise ValueError("Message must have either content or image")
        
        image_url = None
        if image_file:
            image_url = upload_image(image_file, "messages")
        
        message = DirectMessage(
            sender_id=sender_id,
            receiver_id=receiver_id,
            content=content,
            image_url=image_url
        )
        
        self.db.add(message)
        self.db.commit()
        self.db.refresh(message)
        
        return message
    
    def get_conversations(self, user_id: int) -> List[ConversationResponse]:
        # Get latest message for each conversation
        subquery = self.db.query(
            func.greatest(DirectMessage.sender_id, DirectMessage.receiver_id).label('user1'),
            func.least(DirectMessage.sender_id, DirectMessage.receiver_id).label('user2'),
            func.max(DirectMessage.id).label('last_message_id')
        ).filter(
            or_(DirectMessage.sender_id == user_id, DirectMessage.receiver_id == user_id)
        ).group_by(
            func.greatest(DirectMessage.sender_id, DirectMessage.receiver_id),
            func.least(DirectMessage.sender_id, DirectMessage.receiver_id)
        ).subquery()
        
        # Get the actual last messages
        last_messages = self.db.query(DirectMessage).join(
            subquery, DirectMessage.id == subquery.c.last_message_id
        ).all()
        
        conversations = []
        for message in last_messages:
            other_user_id = message.receiver_id if message.sender_id == user_id else message.sender_id
            other_user = self.db.query(User).filter(User.id == other_user_id).first()
            
            if other_user:
                # Count unread messages (messages sent to current user that are newer than last seen)
                unread_count = self.db.query(DirectMessage).filter(
                    DirectMessage.sender_id == other_user_id,
                    DirectMessage.receiver_id == user_id
                ).count()  # Simplified - in real app, track last_seen_at
                
                conversations.append(ConversationResponse(
                    user=UserBasic.from_orm(other_user),
                    last_message=MessageResponse.from_orm(message) if message else None,
                    unread_count=min(unread_count, 99)  # Cap at 99
                ))
        
        return sorted(conversations, key=lambda x: x.last_message.created_at if x.last_message else datetime.min, reverse=True)
    
    def get_conversation_messages(self, user_id: int, other_user_id: int, cursor: Optional[str] = None, limit: int = 50) -> Tuple[List[DirectMessage], Optional[str]]:
        query = self.db.query(DirectMessage).filter(
            or_(
                and_(DirectMessage.sender_id == user_id, DirectMessage.receiver_id == other_user_id),
                and_(DirectMessage.sender_id == other_user_id, DirectMessage.receiver_id == user_id)
            )
        ).order_by(DirectMessage.created_at.desc(), DirectMessage.id.desc())
        
        if cursor:
            cursor_data = json.loads(base64.b64decode(cursor).decode())
            query = query.filter(
                or_(
                    DirectMessage.created_at < cursor_data['created_at'],
                    and_(
                        DirectMessage.created_at == cursor_data['created_at'],
                        DirectMessage.id < cursor_data['message_id']
                    )
                )
            )
        
        messages = query.limit(limit + 1).all()
        has_next = len(messages) > limit
        if has_next:
            messages = messages[:-1]
        
        next_cursor = None
        if has_next and messages:
            last_message = messages[-1]
            next_cursor = base64.b64encode(json.dumps({
                'created_at': last_message.created_at.isoformat(),
                'message_id': last_message.id
            }).encode()).decode()
        
        # Reverse to show oldest first
        return list(reversed(messages)), next_cursor
