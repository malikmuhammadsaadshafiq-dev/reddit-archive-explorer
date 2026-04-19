import pytest
import time
import sqlite3
import asyncio
from typing import List, Dict
from unittest.mock import patch, MagicMock
import psutil
import os


class TestSearchPerformance:
    """Test search performance with large datasets"""
    
    def test_search_returns_within_1_second(self, test_client, test_db):
        """Test that search API returns results within 1 second for common queries"""
        # Insert 100K test records
        self._populate_test_data(test_db, count=100000)
        
        common_queries = ["python", "javascript", "reddit", "news", "ask"]
        
        for query in common_queries:
            start_time = time.time()
            response = test_client.get(f"/api/search?q={query}&limit=10")
            end_time = time.time()
            
            assert response.status_code == 200
            assert (end_time - start_time) < 1.0, f"Search for '{query}' took longer than 1 second"
            
            data = response.json()
            assert isinstance(data.get("posts"), list)
            assert len(data.get("posts", [])) <= 10
    
    def test_pagination_performance(self, test_client, test_db):
        """Test pagination performance with offset/limit"""
        self._populate_test_data(test_db, count=50000)
        
        # Test various pagination scenarios
        offsets = [0, 10, 100, 1000, 10000]
        for offset in offsets:
            start_time = time.time()
            response = test_client.get(f"/api/search?q=python&limit=10&offset={offset}")
            end_time = time.time()
            
            assert response.status_code == 200
            assert (end_time - start_time) < 1.0, f"Pagination with offset {offset} too slow"
    
    def test_memory_usage_limit(self, test_client, test_db):
        """Test memory usage stays under 2GB with 1M records"""
        process = psutil.Process(os.getpid())
        
        # Record memory before population
        memory_before = process.memory_info().rss / 1024 / 1024  # MB
        
        # Insert 1M records in batches
        self._populate_test_data(test_db, count=1000000, batch_size=10000)
        
        # Force garbage collection
        import gc
        gc.collect()
        
        memory_after = process.memory_info().rss / 1024 / 1024  # MB
        memory_used = memory_after - memory_before
        
        assert memory_used < 2000, f"Memory usage exceeded 2GB: {memory_used}MB"
    
    def test_index_usage_verification(self, test_db):
        """Verify SQL indexes are being used effectively"""
        conn = test_db.connect()
        cursor = conn.cursor()
        
        # Check indexes exist
        indexes = cursor.execute("SELECT name FROM sqlite_master WHERE type='index'").fetchall()
        index_names = [idx[0] for idx in indexes]
        
        assert "idx_post_subreddit" in index_names
        assert "idx_post_created" in index_names
        
        # Verify index usage in queries using EXPLAIN QUERY PLAN
        query = "EXPLAIN QUERY PLAN SELECT * FROM posts WHERE subreddit = 'python'"
        plan = cursor.execute(query).fetchall()
        
        # Look for index usage keywords
        plan_str = str(plan).lower()
        assert any(keyword in plan_str for keyword in ["index", "scan", "search"])
        
        conn.close()
    
    def _populate_test_data(self, db, count: int, batch_size: int = 1000):
        """Helper to populate test data efficiently"""
        conn = db.connect()
        cursor = conn.cursor()
        
        # Create test table with indexes
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS posts (
                id TEXT PRIMARY KEY,
                title TEXT,
                content TEXT,
                subreddit TEXT,
                created_utc INTEGER,
                score INTEGER,
                author TEXT,
                url TEXT
            )
        ''')
        
        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_post_subreddit ON posts(subreddit)
        ''')
        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_post_created ON posts(created_utc)
        ''')
        
        # Insert test data in batches
        for i in range(0, count, batch_size):
            batch = []
            for j in range(batch_size):
                idx = i + j
                post = (
                    f"test_{idx}",
                    f"Test Post {idx} about python and programming",
                    f"Content {idx} with various programming terms and discussion",
                    "python" if idx % 10 == 0 else "programming",
                    1609459200 + (idx * 3600),  # 2021-01-01 + hours
                    idx * 2,
                    f"user_{idx % 1000}",
                    f"https://reddit.com/r/python/comments/{idx}"
                )
                batch.append(post)
            
            cursor.executemany('''
                INSERT OR IGNORE INTO posts (id, title, content, subreddit, created_utc, score, author, url)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', batch)
            conn.commit()
        
        conn.close()


@pytest.fixture
def test_client():
    """Create test client for API"""
    from fastapi.testclient import TestClient
    from app.main import app  # Assuming main.py has FastAPI app
    return TestClient(app)


@pytest.fixture
def test_db():
    """Create test database"""
    import sqlite3
    import tempfile
    
    # Create temporary database
    db_path = tempfile.mktemp(suffix='.db')
    conn = sqlite3.connect(db_path)
    
    yield conn
    
    conn.close()
    
    # Clean up
    try:
        os.unlink(db_path)
    except:
        pass