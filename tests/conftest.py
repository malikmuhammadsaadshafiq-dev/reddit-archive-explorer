import pytest
import tempfile
import os
import sqlite3
from typing import Generator
from fastapi.testclient import TestClient
from unittest.mock import patch


@pytest.fixture
def test_db() -> Generator[sqlite3.Connection, None, None]:
    """Create a test database with proper structure"""
    db_path = tempfile.mktemp(suffix='.db')
    conn = sqlite3.connect(db_path)
    
    # Create full posts table structure
    conn.execute('''
        CREATE TABLE IF NOT EXISTS posts (
            id TEXT PRIMARY KEY,
            title TEXT,
            content TEXT,
            subreddit TEXT,
            created_utc INTEGER,
            score INTEGER,
            author TEXT,
            url TEXT,
            num_comments INTEGER DEFAULT 0,
            selftext TEXT,
            domain TEXT,
            permalink TEXT
        )
    ''')
    
    # Create required indexes
    conn.execute('CREATE INDEX IF NOT EXISTS idx_post_subreddit ON posts(subreddit)')
    conn.execute('CREATE INDEX IF NOT EXISTS idx_post_created ON posts(created_utc)')
    conn.execute('CREATE INDEX IF NOT EXISTS idx_post_title ON posts(title)')
    conn.execute('CREATE INDEX IF NOT EXISTS idx_post_content ON posts(content)')
    
    conn.commit()
    yield conn
    conn.close()
    
    try:
        os.unlink(db_path)
    except OSError:
        pass


@pytest.fixture
def app_instance():
    """Create FastAPI app instance"""
    from app.main import app
    return app


@pytest.fixture
def test_client(app_instance, test_db):
    """Create TestClient with mocked database"""
    with patch('app.database.get_db_connection', return_value=test_db):
        client = TestClient(app_instance)
        yield client


@pytest.fixture
def populated_db(test_db):
    """Database with test data"""
    conn = test_db
    
    test_posts = [
        ("post_1", "Python Best Practices", "Learn Python programming best practices", "python", 1609459200, 150, "user1", "reddit.com/r/python/p1"),
        ("post_2", "JavaScript Tutorial", "Complete JavaScript tutorial for beginners", "javascript", 1609459260, 200, "user2", "reddit.com/r/javascript/p2"),
        ("post_3", "Python vs JavaScript", "Comparison of Python and JavaScript", "programming", 1609459320, 300, "user3", "reddit.com/r/programming/p3"),
        ("post_4", "Advanced Python Topics", "Explore advanced Python concepts", "python", 1609459380, 100, "user4", "reddit.com/r/python/p4"),
        ("post_5", "Machine Learning Python", "Python libraries for machine learning", "machinelearning", 1609459440, 250, "user5", "reddit.com/r/ml/p5"),
    ]
    
    conn.executemany('''
        INSERT OR IGNORE INTO posts 
        (id, title, content, subreddit, created_utc, score, author, url)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', test_posts)
    
    conn.commit()
    return conn


@pytest.fixture
def performance_db():
    """Database with large dataset for performance testing"""
    db_path = tempfile.mktemp(suffix='_perf.db')
    conn = sqlite3.connect(db_path)
    
    conn.execute('''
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
    
    conn.execute('CREATE INDEX IF NOT EXISTS idx_post_subreddit ON posts(subreddit)')
    conn.execute('CREATE INDEX IF NOT EXISTS idx_post_created ON posts(created_utc)')
    
    # Insert 10K records for performance testing
    batch_size = 1000
    for batch_start in range(0, 10000, batch_size):
        batch_data = []
        for i in range(batch_size):
            post_id = f"perf_{batch_start + i}"
            subreddits = ["python", "javascript", "programming", "machinelearning", "datascience"]
            subreddit = subreddits[(batch_start + i) % len(subreddits)]
            
            batch_data.append((
                post_id,
                f"Test Post {batch_start + i} about {subreddit}",
                f"This is the content for post {batch_start + i} discussing {subreddit} programming concepts",
                subreddit,
                1609459200 + (batch_start + i),
                50 + (batch_start + i) // 100,
                f"user_{batch_start + i}",
                f"https://reddit.com/{post_id}"
            ))
        
        conn.executemany('''
            INSERT INTO posts 
            (id, title, content, subreddit, created_utc, score, author, url)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', batch_data)
        conn.commit()
    
    yield conn
    conn.close()
    
    try:
        os.unlink(db_path)
    except OSError:
        pass


@pytest.fixture(autouse=True)
def setup_test_environment():
    """Set up environment variables for testing"""
    original_env = dict(os.environ)
    
    os.environ.update({
        'TESTING': 'true',
        'DATABASE_URL': 'sqlite:///:memory:',
        'STATIC_EXPORT_DIR': '/tmp/test_static',
        'PERFORMANCE_MODE': 'true'
    })
    
    yield
    
    # Restore original environment
    os.environ.clear()
    os.environ.update(original_env)