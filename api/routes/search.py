"""Search functionality for searching posts and comments."""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, or_, and_
from typing import Optional
import re

from models import SearchQuery, SearchResponse, PostResponse
from database import get_db

router = APIRouter(prefix="/api/search", tags=["search"])

@router.get("/", response_model=SearchResponse)
async def search_posts(
    q: str = Query("", description="Search keywords"),
    subreddit: Optional[str] = Query(None, description="Limit search to subreddit"),
    after: Optional[int] = Query(None, description="Posts after this Unix timestamp"),
    before: Optional[int] = Query(None, description="Posts before this Unix timestamp"),
    min_score: Optional[int] = Query(None, description="Minimum score threshold"),
    limit: Optional[int] = Query(50, ge=1, le=100, description="Number of results to return")
    ):
    """Full-text search across post titles, bodies, and authors."""
    return SearchQuery(q=q, subreddit=subreddit, after=after, before=before, min_score=min_score, limit=limit)

@router.get("/posts", response_model=SearchResponse)
async def search_posts_db(
    q: str = Query("", description="Search keywords"),
    subreddit: Optional[str] = Query(None, description="Limit search to subreddit"),
    after: Optional[int] = Query(None, description="Posts after this Unix timestamp"),
    before: Optional[int] = Query(None, description="Posts before this Unix timestamp"),
    min_score: Optional[int] = Query(None, description="Minimum score threshold"),
    limit: Optional[int] = Query(50, ge=1, le=100, description="Number of results to return"),
    db: AsyncSession = Depends(get_db)
):
    """Search the database for posts matching criteria."""
    try:
        from models import Post
        
        # Build query
        stmt = select(Post)
        
        # Apply filters
        if q:
            # Simple LIKE search - in production use full-text search
            search_terms = [f"%{term}%" for term in q.split()]
            conditions = []
            for term in search_terms:
                conditions.append(or_(
                    Post.title.ilike(term),
                    Post.selftext.ilike(term),
                    Post.author.ilike(term)
                ))
            stmt = stmt.filter(or_(*conditions))
        
        if subreddit:
            stmt = stmt.filter(Post.subreddit.ilike(subreddit))
            
        if after:
            stmt = stmt.filter(Post.created_utc >= after)
            
        if before:
            stmt = stmt.filter(Post.created_utc <= before)
            
        if min_score is not None:
            stmt = stmt.filter(Post.score >= min_score)
        
        # Get total count
        count_stmt = select(func.count(Post.id))
        # Apply same filters to count
        if q:
            search_terms = [f"%{term}%" for term in q.split()]
            conditions = []
            for term in search_terms:
                conditions.append(or_(
                    Post.title.ilike(term),
                    Post.selftext.ilike(term),
                    Post.author.ilike(term)
                ))
            count_stmt = count_stmt.filter(or_(*conditions))
        if subreddit:
            count_stmt = count_stmt.filter(Post.subreddit.ilike(subreddit))
        if after:
            count_stmt = count_stmt.filter(Post.created_utc >= after)
        if before:
            count_stmt = count_stmt.filter(Post.created_utc <= before)
        if min_score is not None:
            count_stmt = count_stmt.filter(Post.score >= min_score)
            
        total_result = await db.execute(count_stmt)
        total = total_result.scalar()
        
        # Get results with limit and order by score descending
        stmt = stmt.order_by(Post.score.desc()).limit(limit)
        result = await db.execute(stmt)
        posts = result.scalars().all()
        
        post_responses = [PostResponse.from_orm(post) for post in posts]
        
        return SearchResponse(
            posts=post_responses,
            total=total,
            query=q,
            subreddit=subreddit
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))