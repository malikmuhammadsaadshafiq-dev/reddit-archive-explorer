"""Download service routes for adding subreddit/post to download queue."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
import re
import uuid

from models import DownloadRequest, DownloadResponse, PostCreate, Post
from database import get_db

router = APIRouter(prefix="/api/download", tags=["download"])

@router.post("/", response_model=DownloadResponse)
async def add_download(
    request: DownloadRequest,
    db: AsyncSession = Depends(get_db)
):
    """Add a subreddit or post to the download queue."""
    try:
        # Extract post ID from Reddit URL
        url = request.url
        
        # Handle different Reddit URL formats
        post_id = None
        subreddit = None
        
        # Pattern for new Reddit URLs
        post_pattern = r'reddit\.com/r/([^/]+)/comments/([a-zA-Z0-9]+)/'
        old_post_pattern = r'reddit\.com/r/([^/]+)/comments/([a-zA-Z0-9]+)$'
        
        # Pattern for subreddit URLs
        subreddit_pattern = r'reddit\.com/r/([^/]+)/?$'
        
        post_match = re.search(post_pattern, url) or re.search(old_post_pattern, url)
        if post_match:
            subreddit = post_match.group(1)
            post_id = post_match.group(2)
        else:
            subreddit_match = re.search(subreddit_pattern, url)
            if subreddit_match:
                subreddit = subreddit_match.group(1)
        
        if not subreddit and not request.subreddit:
            return DownloadResponse(
                success=False,
                message="Could not determine subreddit from URL"
            )
        
        final_subreddit = subreddit or request.subreddit
        
        # For demo purposes, we'll just return success
        # In real implementation, this would queue the download
        dummy_post_id = post_id or f"dummy_{uuid.uuid4().hex[:8]}"
        
        return DownloadResponse(
            success=True,
            message=f"Queued download for {'post' if post_id else f'r/{final_subreddit}'}",
            post_id=dummy_post_id
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))