import pytest
import asyncio
from typing import Dict, List
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock
import sqlite3
import tempfile
import os
import json


class TestSearchFunctionality:
    """Test comprehensive search functionality and edge cases"""
    
    def test_search_empty_query(self, test_client, test_db):
        """Test search with empty query returns appropriate response"""
        response = test_client.get("/api/search?q=")
        assert response.status_code == 200
        
        data = response.json()
        assert data["posts"] == []
        assert data.get("total", 0) == 0
    
    def test_search_special_characters(self, test_client, test_db):
        """Test search with special characters and edge cases"""
        special_queries = [
            "python's feature",  # Single quotes
            'C++ "exception handling"',  # Double quotes  
            "Java & Kotlin",  # Ampersand
            "C# vs F#",  # Hash symbol
            "!important NULL",  # Exclamation and NULL
            "with-hyphen",  # Hyphen
            "under_score",  # Underscore
            "dot.com",  # Period
            "100% accurate",  # Percentage
            "$money variable",  # Dollar sign
            "@mention",  # At symbol
            "*usage*",  # Asterisk
            "[recommended]",  # Brackets
            "(optional)",  # Parentheses
            "a\nb\tc",  # Newlines and tabs
        ]
        
        client = test_client
        
        for query in special_queries:
            response = client.get(f"/api/search?q={query}")
            assert response.status_code == 200, f"Failed for query: {query}"
            
            data = response.json()
            assert "posts" in data
            assert isinstance(data["posts"], list)
    
    def test_search_pagination_edge_cases(self, test_client, test_db):
        """Test pagination with edge case values"""
        # Populate with test data
        self._populate_search_test_data(test_db)
        
        test_cases = [
            {"limit": 0, "expected": 0},  # Zero limit
            {"limit": 1, "expected": 1},   # Minimum limit
            {"limit": 1000, "expected": 100},  # Above max
            {"limit": -1, "expected": 400},  # Negative limit -> bad request
            {"limit": "invalid", "expected": 400},  # Non-numeric
            {"offset": -1, "expected": 400},  # Negative offset
            {"offset": 10000, "expected": 200},  # Very large offset
        ]
        
        client = test_client
        
        for case in test_cases:
            params = {"q": "python"}
            params.update(case)
            
            response = client.get("/api/search", params=params)
            
            if case["expected"] == 400:
                assert response.status_code == 400, f"Should return 400 for invalid params: {case}"
            else:
                assert response.status_code == 200
                data = response.json()
                assert len(data["posts"]) <= min(case.get("limit", 100), 100)
    
    def test_search_case_sensitivity(self, test_client, test_db):
        """Test case sensitivity in search"""
        self._populate_case_sensitive_data(test_db)
        
        client = test_client
        
        # Test lowercase search
        response = client.get("/api/search?q=python")
        assert response.status_code == 200
        lowercase_results = len(response.json()["posts"])
        
        # Test uppercase search
        response = client.get("/api/search?q=Python")
        assert response.status_code == 200
        uppercase_results = len(response.json()["posts"])
        
        # Should find same results regardless of case
        assert uppercase_results == lowercase_results
    
    def test_search_with_sql_injection_attempts(self, test_client, test_db):
        """Test SQL injection attempts are properly handled"""
        injection_attempts = [
            "python'; DROP TABLE posts; --",
            "python' OR '1'='1",
            "python"; SELECT * FROM users; --",
            "python' UNION SELECT * FROM secret_table--",
            "python\" OR 1=1 OR\"" = \"1",
            "python' OR id LIKE '%'--",
            "python'/**/OR/**/1=1#",
            "python\"; EXEC xp_cmdshell('dir')--",
        ]
        
        client = test_client
        
        for attempt in injection_attempts:
            response = client.get(f"/api/search?q={attempt}")
            
            # Should not crash, either returns results or empty results
            assert response.status_code in [200, 400]  # Either success or validation error
            
            if response.status_code == 200:
                data = response.json()
                assert isinstance(data["posts"], list)
    
    def test_search_exact_phrase_matching(self, test_client, test_db):
        """Test exact phrase matching"""
        self._populate_exact_phrase_data(test_db)
        
        client = test_client
        
        # Test exact phrase
        response = client.get('/api/search?q="machine learning python"')
        assert response.status_code == 200
        exact_results = len(response.json()["posts"])
        
        # Test partial match
        response = client.get("/api/search?q=machine learning")
        assert response.status_code == 200
        partial_results = len(response.json()["posts"])
        
        # Exact phrase should return fewer but more specific results
        assert exact_results <= partial_results
    
    def test_search_with_stopwords(self, test_client, test_db):
        """Test search behavior with common stopwords"""
        stopwords = ["the", "a", "an", "and", "or", "but", "in", "on", "at", "to", "for", "of", "with"]
        
        self._populate_common_words_data(test_db)
        client = test_client
        
        for stopword in stopwords:
            response = client.get(f"/api/search?q={stopword}")
            assert response.status_code == 200
            
            # Should handle gracefully even if stopword filtering is implemented
            data = response.json()
            assert "posts" in data
    
    def test_search_unicode_support(self, test_client, test_db):
        """Test unicode character support in search"""
        unicode_queries = [
            "café",  # Accented characters
            "naïve",  # Diaeresis
            "résumé",  # Multiple accents
            "Zeichenstraße",  # German special characters
            "你好世界",  # Chinese
            "こんにちは",  # Japanese
            "Привет",  # Cyrillic
            "🐍 python 🐍",  # Emoji
            "Café ☕",  # Mixed emoji and text
            "révolution à la française",  # French
        ]
        
        client = test_client
        
        for query in unicode_queries:
            encoded_query = query.encode('utf-8').decode('utf-8')
            response = client.get(f"/api/search?q={encoded_query}")
            assert response.status_code == 200, f"Unicode query failed: {query}"
    
    def test_search_relevance_sorting(self, test_client, test_db):
        """Test search results are properly sorted by relevance"""
        self._populate_relevance_test_data(test_db)
        
        client = test_client
        response = client.get("/api/search?q=python tutorial")
        assert response.status_code == 200
        
        results = response.json()["posts"]
        
        # More relevant posts should appear first
        if len(results) > 1:
            # Posts with exact match in title should rank higher
            title_scored_1 = any("tutorial" in post.get("title", "").lower() for post in results[:3])
            title_scored_2 = any("tutorial" in post.get("title", "").lower() for post in results[3:])
            
            # At least more exact matches should be at top
            assert title_scored_1 >= title_scored_2
    
    def test_search_empty_result_handling(self, test_client, test_db):
        """Test handling of queries that return no results"""
        client = test_client
        
        # Non-existent queries
        empty_queries = ["xyz123abc", "nonexistentterm987", "【】 empty brackets"]
        
        for query in empty_queries:
            response = client.get(f"/api/search?q={query}")
            assert response.status_code == 200
            
            data = response.json()
            assert data["posts"] == []
            assert data.get("total", 0) == 0
    
    def _populate_search_test_data(self, db):
        """Populate database with test data for search testing"""
        conn = db
        cursor = conn.cursor()
        
        # Ensure posts table exists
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
        
        # Insert diverse test posts
        test_posts = [
            (f"post_{i}", f"Python tutorial {i}", f"This is about Python and programming concepts {i}", "python", 1610000000 + i, 100 + i, f"user_{i}", f"url_{i}")
            for i in range(100)
        ]
        
        cursor.executemany('''
            INSERT OR IGNORE INTO posts (id, title, content, subreddit, created_utc, score, author, url)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', test_posts)
        
        conn.commit()
    
    def _populate_case_sensitive_data(self, db):
        """Populate with mixed case data"""
        conn = db
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS posts (
                id TEXT PRIMARY KEY,
                title TEXT,
                content TEXT,
                created_utc INTEGER
            )
        ''')
        
        posts = [
            ("p1", "Python programming is great", "Amazing Python content"),
            ("p2", "PYTHON tutorials available", "Learn PYTHON programming"),
            ("p3", "python scripting examples", "python scripting tutorials"),
            ("p4", "Java vs Python", "Comparison between Java and python languages"),
        ]
        
        cursor.executemany('INSERT OR IGNORE INTO posts (id, title, content, created_utc) VALUES (?, ?, ?, ?)', 
                          [(p[0], p[1], p[2], 1610000000) for p in posts])
        conn.commit()
    
    def _populate_exact_phrase_data(self, db):
        """Populate with data for exact phrase testing"""
        conn = db
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS posts (
                id TEXT PRIMARY KEY,
                title TEXT,
                content TEXT,
                created_utc INTEGER
            )
        ''')
        
        posts = [
            ("e1", "Introduction to machine learning python", "About machine learning python concepts"),
            ("e2", "Python machine learning tutorial", "Python course for machine learning applications"),
            ("e3", "Advanced machine learning with Python", "Deep learning techniques in Python"),
        ]
        
        cursor.executemany('INSERT OR IGNORE INTO posts (id, title, content, created_utc) VALUES (?, ?, ?, ?)', 
                          [(p[0], p[1], p[2], 1610000000) for p in posts])
        conn.commit()
    
    def _populate_common_words_data(self, db):
        """Populate with common words data"""
        conn = db
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS posts (
                id TEXT PRIMARY KEY,
                title TEXT,
                content TEXT,
                created_utc INTEGER
            )
        ''')
        
        posts = [
            ("cw1", "The Python and Java comparison", "The main differences and use cases"),
            ("cw2", "A tutorial for beginners", "A comprehensive guide for new developers"),
            ("cw3", "An overview of programming concepts", "An introduction to modern development"),
        ]
        
        cursor.executemany('INSERT OR IGNORE INTO posts (id, title, content, created_utc) VALUES (?, ?, ?, ?)', 
                          [(p[0], p[1], p[2], 1610000000) for p in posts])
        conn.commit()
    
    def _populate_relevance_test_data(self, db):
        """Populate with data for relevance testing"""
        conn = db
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS posts (
                id TEXT PRIMARY KEY,
                title TEXT,
                content TEXT,
                created_utc INTEGER,
                score INTEGER
            )
        ''')
        
        posts = [
            ("r1", "Python tutorial for beginners", "Comprehensive Python programming tutorial", 1610000000, 500),
            ("r2", "Advanced Python concepts", "Deep dive into Python programming language", 1610000001, 200),
            ("r3", "General programming tutorial", "Programming concepts that apply to Python", 1610000002, 100),
            ("r4", "Python tricks and tips", "Python is easy with these tricks tutorial", 1610000003, 800),
        ]
        
        cursor.executemany('INSERT OR IGNORE INTO posts (id, title, content, created_utc, score) VALUES (?, ?, ?, ?, ?)', 
                          [(p[0], p[1], p[2], p[3], p[4]) for p in posts])
        conn.commit()


@pytest.fixture
def test_client():
    """Create test client for API"""
    from fastapi.testclient import TestClient
    from app.main import app  # Assuming main.py has FastAPI app
    return TestClient(app)


@pytest.fixture
def test_db():
    """Create test database fixture"""
    import tempfile
    
    db_path = tempfile.mktemp(suffix='.db')
    conn = sqlite3.connect(db_path)
    
    yield conn
    
    conn.close()
    try:
        os.unlink(db_path)
    except:
        pass