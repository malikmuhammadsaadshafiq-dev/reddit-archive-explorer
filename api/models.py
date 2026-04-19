from sqlalchemy import Column, Integer, String, Float, Text, ForeignKey, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from pydantic import BaseModel
from datetime import datetime

Base = declarative_base()

# SQLAlchemy models
class Post(Base):
    __tablename__ = "posts"
    
    id = Column(String, primary_key=True)
    title = Column(String, nullable=False)
    author = Column(String, nullable=True)
    subreddit = Column(String, nullable=False, index=True)
    score = Column(Integer, default=0)
    created_utc = Column(Integer, nullable=False, index=True)
    selftext = Column(Text, default="")
    url = Column(String, nullable=True)
    permalink = Column(String, nullable=True)
    json_full = Column(Text)
    
    comments = relationship("Comment", back_populates="post", cascade="all, delete-orphan")

class Comment(Base):
    __tablename__ = "comments"
    
    id = Column(String, primary_key=True)
    post_id = Column(String, ForeignKey("posts.id"), nullable=False)
    parent_id = Column(String, nullable=True)
    author = Column(String, nullable=True)
    body = Column(Text, default="")
    score = Column(Integer, default=0)
    created_utc = Column(Integer, nullable=False)
    json_full = Column(Text)
    
    post = relationship("Post", back_populates="comments")

# Pydantic models
class PostBase(BaseModel):
    title: str
    author: str | None = None
    subreddit: str
    score: int = 0
    created_utc: int
    selftext: str = ""
    url: str | None = None
    permalink: str | None = None

class PostCreate(PostBase):
    json_full: str | None = None

class PostResponse(PostBase):
    id: str
    json_full: str | None = None
    
    class Config:
        from_attributes = True

class CommentBase(BaseModel):
    author: str | None = None
    body: str = ""
    score: int = 0
    created_utc: int
    parent_id: str | None = None

class CommentCreate(CommentBase):
    id: str
    post_id: str
    json_full: str | None = None

class CommentResponse(CommentBase):
    id: str
    post_id: str
    json_full: str | None = None
    
    class Config:
        from_attributes = True

class PostWithComments(PostResponse):
    comments: list[CommentResponse]
    
    class Config:
        from_attributes = True

class DownloadRequest(BaseModel):
    url: str
    subreddit: str | None = None  # Will be extracted from URL if not provided

class DownloadResponse(BaseModel):
    success: bool
    message: str
    post_id: str | None = None

class SearchQuery(BaseModel):
    q: str = ""
    subreddit: str | None = None
    after: int | None = None
    before: int | None = None
    min_score: int | None = None
    limit: int = 50

class SearchResponse(BaseModel):
    posts: list[PostResponse]
    total: int
    query: str
    subreddit: str | None = None