from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from sqlalchemy import text, and_, or_
from typing import Optional, List, Dict, Tuple
from app.models.follow import Follow
from app.models.like import Like
from app.models.favorite import Favorite
from app.models.comment import Comment
from app.models.user import User
from app.models.post import Post
from app.schemas.social_schemas import CommentResponse, UserBasic
import base64
import json

class SocialService:
    def __init__(self, db: Session):
        self.db = db
    
    # Follow operations
    def follow_user(self, follower_id: int, following_id: int) -> bool:
        if follower_id == following_id:
            raise ValueError("Cannot follow yourself")
        
        # Check if already following
        existing = self.db.query(Follow).filter(
            Follow.follower_id == follower_id,
            Follow.following_id == following_id
        ).first()
        
        if existing:
            return False  # Already following
        
        try:
            # Create follow relationship
            follow = Follow(follower_id=follower_id, following_id=following_id)
            self.db.add(follow)
            
            # Update counters
            self.db.execute(
                text("UPDATE users SET following_count = following_count + 1 WHERE id = :follower_id"),
                {"follower_id": follower_id}
            )
            self.db.execute(
                text("UPDATE users SET follower_count = follower_count + 1 WHERE id = :following_id"),
                {"following_id": following_id}
            )
            
            self.db.commit()
            return True
        except IntegrityError:
            self.db.rollback()
            return False
    
    def unfollow_user(self, follower_id: int, following_id: int) -> bool:
        follow = self.db.query(Follow).filter(
            Follow.follower_id == follower_id,
            Follow.following_id == following_id
        ).first()
        
        if not follow:
            return False
        
        self.db.delete(follow)
        
        # Update counters
        self.db.execute(
            text("UPDATE users SET following_count = GREATEST(following_count - 1, 0) WHERE id = :follower_id"),
            {"follower_id": follower_id}
        )
        self.db.execute(
            text("UPDATE users SET follower_count = GREATEST(follower_count - 1, 0) WHERE id = :following_id"),
            {"following_id": following_id}
        )
        
        self.db.commit()
        return True
    
    def is_following(self, follower_id: int, following_id: int) -> bool:
        return self.db.query(Follow).filter(
            Follow.follower_id == follower_id,
            Follow.following_id == following_id
        ).first() is not None
    
    def get_followers(self, user_id: int, cursor: Optional[str] = None, limit: int = 20) -> Tuple[List[User], Optional[str]]:
        query = self.db.query(User).join(Follow, Follow.follower_id == User.id).filter(
            Follow.following_id == user_id
        ).order_by(Follow.created_at.desc(), User.id.desc())
        
        if cursor:
            cursor_data = json.loads(base64.b64decode(cursor).decode())
            query = query.filter(
                or_(
                    Follow.created_at < cursor_data['created_at'],
                    and_(Follow.created_at == cursor_data['created_at'], User.id < cursor_data['user_id'])
                )
            )
        
        followers = query.limit(limit + 1).all()
        has_next = len(followers) > limit
        if has_next:
            followers = followers[:-1]
        
        next_cursor = None
        if has_next and followers:
            last_follow = self.db.query(Follow).filter(
                Follow.following_id == user_id,
                Follow.follower_id == followers[-1].id
            ).first()
            next_cursor = base64.b64encode(json.dumps({
                'created_at': last_follow.created_at.isoformat(),
                'user_id': followers[-1].id
            }).encode()).decode()
        
        return followers, next_cursor
    
    def get_following(self, user_id: int, cursor: Optional[str] = None, limit: int = 20) -> Tuple[List[User], Optional[str]]:
        query = self.db.query(User).join(Follow, Follow.following_id == User.id).filter(
            Follow.follower_id == user_id
        ).order_by(Follow.created_at.desc(), User.id.desc())
        
        if cursor:
            cursor_data = json.loads(base64.b64decode(cursor).decode())
            query = query.filter(
                or_(
                    Follow.created_at < cursor_data['created_at'],
                    and_(Follow.created_at == cursor_data['created_at'], User.id < cursor_data['user_id'])
                )
            )
        
        following = query.limit(limit + 1).all()
        has_next = len(following) > limit
        if has_next:
            following = following[:-1]
        
        next_cursor = None
        if has_next and following:
            last_follow = self.db.query(Follow).filter(
                Follow.follower_id == user_id,
                Follow.following_id == following[-1].id
            ).first()
            next_cursor = base64.b64encode(json.dumps({
                'created_at': last_follow.created_at.isoformat(),
                'user_id': following[-1].id
            }).encode()).decode()
        
        return following, next_cursor
    
    # Like operations
    def toggle_like(self, user_id: int, post_id: int) -> Tuple[bool, int]:
        existing_like = self.db.query(Like).filter(
            Like.user_id == user_id,
            Like.post_id == post_id
        ).first()
        
        if existing_like:
            # Unlike
            self.db.delete(existing_like)
            self.db.execute(
                text("UPDATE posts SET like_count = GREATEST(like_count - 1, 0) WHERE id = :post_id"),
                {"post_id": post_id}
            )
            self.db.commit()
            
            # Get updated count
            post = self.db.query(Post).filter(Post.id == post_id).first()
            return False, post.like_count if post else 0
        else:
            # Like
            try:
                like = Like(user_id=user_id, post_id=post_id)
                self.db.add(like)
                self.db.execute(
                    text("UPDATE posts SET like_count = like_count + 1 WHERE id = :post_id"),
                    {"post_id": post_id}
                )
                self.db.commit()
                
                # Get updated count
                post = self.db.query(Post).filter(Post.id == post_id).first()
                return True, post.like_count if post else 0
            except IntegrityError:
                self.db.rollback()
                # Race condition - return current state
                post = self.db.query(Post).filter(Post.id == post_id).first()
                is_liked = self.db.query(Like).filter(
                    Like.user_id == user_id, Like.post_id == post_id
                ).first() is not None
                return is_liked, post.like_count if post else 0
    
    def is_liked(self, user_id: int, post_id: int) -> bool:
        return self.db.query(Like).filter(
            Like.user_id == user_id,
            Like.post_id == post_id
        ).first() is not None
    
    # Favorite operations
    def toggle_favorite(self, user_id: int, post_id: int) -> Tuple[bool, int]:
        existing_favorite = self.db.query(Favorite).filter(
            Favorite.user_id == user_id,
            Favorite.post_id == post_id
        ).first()
        
        if existing_favorite:
            # Unfavorite
            self.db.delete(existing_favorite)
            self.db.execute(
                text("UPDATE posts SET favorite_count = GREATEST(favorite_count - 1, 0) WHERE id = :post_id"),
                {"post_id": post_id}
            )
            self.db.commit()
            
            post = self.db.query(Post).filter(Post.id == post_id).first()
            return False, post.favorite_count if post else 0
        else:
            # Favorite
            try:
                favorite = Favorite(user_id=user_id, post_id=post_id)
                self.db.add(favorite)
                self.db.execute(
                    text("UPDATE posts SET favorite_count = favorite_count + 1 WHERE id = :post_id"),
                    {"post_id": post_id}
                )
                self.db.commit()
                
                post = self.db.query(Post).filter(Post.id == post_id).first()
                return True, post.favorite_count if post else 0
            except IntegrityError:
                self.db.rollback()
                post = self.db.query(Post).filter(Post.id == post_id).first()
                is_favorited = self.db.query(Favorite).filter(
                    Favorite.user_id == user_id, Favorite.post_id == post_id
                ).first() is not None
                return is_favorited, post.favorite_count if post else 0
    
    def get_favorites(self, user_id: int, cursor: Optional[str] = None, limit: int = 20) -> Tuple[List[Post], Optional[str]]:
        query = self.db.query(Post).join(Favorite, Favorite.post_id == Post.id).filter(
            Favorite.user_id == user_id
        ).order_by(Favorite.created_at.desc(), Post.id.desc())
        
        if cursor:
            cursor_data = json.loads(base64.b64decode(cursor).decode())
            query = query.filter(
                or_(
                    Favorite.created_at < cursor_data['created_at'],
                    and_(Favorite.created_at == cursor_data['created_at'], Post.id < cursor_data['post_id'])
                )
            )
        
        posts = query.limit(limit + 1).all()
        has_next = len(posts) > limit
        if has_next:
            posts = posts[:-1]
        
        next_cursor = None
        if has_next and posts:
            last_favorite = self.db.query(Favorite).filter(
                Favorite.user_id == user_id,
                Favorite.post_id == posts[-1].id
            ).first()
            next_cursor = base64.b64encode(json.dumps({
                'created_at': last_favorite.created_at.isoformat(),
                'post_id': posts[-1].id
            }).encode()).decode()
        
        return posts, next_cursor
    
    # Comment operations
    def create_comment(self, user_id: int, post_id: int, content: str, parent_comment_id: Optional[int] = None) -> Comment:
        # Validate nesting depth
        if parent_comment_id:
            depth = self._get_comment_depth(parent_comment_id)
            if depth >= 3:
                raise ValueError("Maximum comment nesting depth exceeded")
        
        comment = Comment(
            user_id=user_id,
            post_id=post_id,
            content=content,
            parent_comment_id=parent_comment_id
        )
        
        self.db.add(comment)
        self.db.execute(
            text("UPDATE posts SET comment_count = comment_count + 1 WHERE id = :post_id"),
            {"post_id": post_id}
        )
        self.db.commit()
        self.db.refresh(comment)
        
        return comment
    
    def delete_comment(self, user_id: int, comment_id: int) -> bool:
        comment = self.db.query(Comment).filter(Comment.id == comment_id).first()
        if not comment:
            return False
        
        # Check permission (author or post owner)
        post = self.db.query(Post).filter(Post.id == comment.post_id).first()
        if comment.user_id != user_id and post.user_id != user_id:
            raise PermissionError("Not authorized to delete this comment")
        
        # Check if comment has replies
        has_replies = self.db.query(Comment).filter(Comment.parent_comment_id == comment_id).first() is not None
        
        if has_replies:
            # Soft delete
            comment.content = "[삭제된 댓글]"
            comment.is_deleted = True
        else:
            # Hard delete
            self.db.delete(comment)
        
        self.db.execute(
            text("UPDATE posts SET comment_count = GREATEST(comment_count - 1, 0) WHERE id = :post_id"),
            {"post_id": comment.post_id}
        )
        self.db.commit()
        
        return True
    
    def get_comments(self, post_id: int) -> List[CommentResponse]:
        # Get all comments for the post
        comments = self.db.query(Comment).filter(
            Comment.post_id == post_id
        ).order_by(Comment.created_at.asc()).all()
        
        # Build comment tree
        comment_dict = {}
        root_comments = []
        
        for comment in comments:
            comment_response = CommentResponse(
                id=comment.id,
                user_id=comment.user_id,
                post_id=comment.post_id,
                parent_comment_id=comment.parent_comment_id,
                content=comment.content,
                is_deleted=comment.is_deleted,
                created_at=comment.created_at,
                user=UserBasic(
                    id=comment.user.id,
                    username=comment.user.username,
                    name=comment.user.name,
                    profile_picture_url=comment.user.profile_picture_url
                ),
                replies=[]
            )
            
            comment_dict[comment.id] = comment_response
            
            if comment.parent_comment_id is None:
                root_comments.append(comment_response)
            else:
                if comment.parent_comment_id in comment_dict:
                    comment_dict[comment.parent_comment_id].replies.append(comment_response)
        
        return root_comments
    
    def _get_comment_depth(self, comment_id: int) -> int:
        depth = 0
        current_id = comment_id
        
        while current_id and depth < 4:  # Safety limit
            comment = self.db.query(Comment).filter(Comment.id == current_id).first()
            if not comment or not comment.parent_comment_id:
                break
            current_id = comment.parent_comment_id
            depth += 1
        
        return depth
