"""Post and comment retrieval routes."""
from fastapi import APIRouter, Depends, HTTPException, Path
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from models import PostWithComments, PostResponse, CommentResponse
from database import get_db

router = APIRouter(prefix="/api", tags=["posts"])

@router.get("/post/{post_id}", response_model=PostWithComments)
async def get_post_with_comments(
    post_id: str = Path(..., description="Reddit post ID"),
    db: AsyncSession = Depends(get_db)
):
    """Get a single post with all its comments."""
    try:
        from models import Post, Comment
        
        # Get post
        post_result = await db.execute(
            select(Post).filter(Post.id == post_id)
        )
        post = post_result.scalar_one_or_none()
        
        if not post:
            raise HTTPException(status_code=404, detail="Post not found")
        
        # Get comments
        comments_result = await db.execute(
            select(Comment)
            .filter(Comment.post_id == post_id)
            .order_by(Comment.score.desc())
        )
        comments = comments_result.scalars().all()
        
        comment_responses = [CommentResponse.from_orm(comment) for comment in comments]
        
        post_data = PostWithComments.from_orm(post)
        post_data.comments = comment_responses
        
        return post_data
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/subreddits", response_model=dict)
async def list_subreddits(
    db: AsyncSession = Depends(get_db)
):
    """List all available subreddits in the database."""
    try:
        from models import Post
        
        result = await db.execute(
            select(Post.subreddit).distinct().order_by(Post.subreddit)
        )
        subreddits = [row[0] for row in result.fetchall()]
        
        return {"subreddits": subreddits}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))