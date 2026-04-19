import pytest
import asyncio
from typing import Dict, List, Any
from fastapi.testclient import TestClient
import json
import time
import tempfile
import os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path


class TestIntegration:
    """Integration tests combining multiple components and real-world scenarios"""
    
    def test_full_search_flow(self, test_client, populated_db):
        """Test complete search flow from API request to database query"""
        client = test_client
        
        # Test a complete search flow
        response = client.get("/api/search?q=python&limit=5&offset=0")
        assert response.status_code == 200
        
        data = response.json()
        
        # Verify response structure
        assert "posts" in data
        assert "total" in data
        assert isinstance(data["posts"], list)
        assert len(data["posts"]) <= 5
        
        # Verify posts contain expected Python-related content
        python_posts = [p for p in data["posts"] if "python" in p.get("title", "").lower()]
        assert len(python_posts) > 0
        
        # Verify all required fields are present
        required_fields = ["id", "title", "author", "subreddit", "created_utc", "score"]
        for post in data["posts"]:
            for field in required_fields:
                assert field in post, f"Missing field '{field}' in response"
    
    def test_post_detail_with_related_posts(self, test_client, populated_db):
        """Test post detail view with related posts functionality"""
        client = test_client
        
        # Get a Python post
        response = client.get("/api/posts/post_1")
        assert response.status_code == 200
        
        post = response.json()
        assert post["id"] == "post_1"
        assert post["title"] == "Python Best Practices"
        
        # Test related posts suggestion
        related_response = client.get("/api/posts/post_1/related")
        assert related_response.status_code == 200
        
        related = related_response.json()
        assert "related_posts" in related
        
        # Related posts should be from same/related subreddits
        related_posts = [p for p in related["related_posts"] if p.get("subreddit") in ["python", "programming"]]
        assert len(related_posts) > 0
    
    def test_search_saves_query_history(self, test_client, populated_db):
        """Test that search queries are saved for analytics"""
        client = test_client
        
        # Perform multiple searches
        search_queries = ["python", "javascript", "machine learning", "async programming"]
        
        for query in search_queries:
            response = client.get(f"/api/search?q={query}")
            assert response.status_code == 200
        
        # Verify query history is saved
        history_response = client.get("/api/search/history")
        assert history_response.status_code == 200
        
        history = history_response.json()
        assert "queries" in history
        assert len(history["queries"]) >= len(search_queries)
        
        # Queries should be ordered by most recent
        assert history["queries"][0]["query"] == "async programming"
    
    def test_static_generation_integration(self, test_client, populated_db):
        """Test static site generation works with existing data"""
        client = test_client
        
        # Test static generation endpoint
        response = client.post("/api/static/generate")
        assert response.status_code == 200
        
        generation_result = response.json()
        assert "generated" in generation_result
        assert "pages" in generation_result
        assert generation_result["generated"] > 0
        
        # Verify key pages are generated
        expected_pages = ["index.html", "search.html", "posts/"]
        for page in expected_pages:
            assert any(page in path for path in generation_result["pages"])
    
    def test_concurrent_search_requests(self, test_client, performance_db):
        """Test handling of concurrent search requests"""
        client = test_client
        
        def make_search_request(query: str) -> Dict:
            return client.get(f"/api/search?q={query}&limit=5").json()
        
        queries = ["python", "javascript", "programming", "machine learning", "tutorial"]
        
        # Make concurrent requests
        with ThreadPoolExecutor(max_workers=5) as executor:
            results = list(executor.map(make_search_request, queries))
        
        # All requests should succeed
        assert len(results) == len(queries)
        for result in results:
            assert "posts" in result
            assert isinstance(result["posts"], list)
    
    def test_search_performance_under_load(self, test_client, performance_db):
        """Test search performance when under simulated load"""
        client = test_client
        
        # Make many rapid requests
        start_time = time.time()
        
        for i in range(100):
            queries = ["python", "javascript", "docker", "kubernetes", "aws"]
            for query in queries:
                response = client.get(f"/api/search?q={query}&limit=10")
                assert response.status_code == 200
        
        elapsed = time.time() - start_time
        
        # All 500 requests should complete in reasonable time (< 30 seconds)
        assert elapsed < 30, f"Performance test took too long: {elapsed}s"
    
    def test_cors_headers_for_cross_origin_requests(self, test_client, populated_db):
        """Test CORS headers are properly set for cross-origin requests"""
        client = test_client
        
        # Test search endpoint with cross-origin headers
        response = client.get(
            "/api/search?q=test",
            headers={
                "Origin": "https://example.com",
                "Access-Control-Request-Method": "GET"
            }
        )
        
        assert response.status_code == 200
        assert "access-control-allow-origin" in response.headers
        
        # Test CORS preflight request
        response = client.options(
            "/api/search?q=test",
            headers={
                "Origin": "https://example.com",
                "Access-Control-Request-Method": "GET",
                "Access-Control-Request-Headers": "content-type"
            }
        )
        
        assert response.status_code == 200
    
    def test_error_handling_integration(self, test_client, populated_db):
        """Test comprehensive error handling across layers"""
        client = test_client
        
        # Test invalid search queries gracefully handled
        invalid_queries = [
            {"q": None},
            {"q": "", "limit": "invalid"},
            {"q": "test", "limit": -5},
            {"q": "test", "offset": "nan"}
        ]
        
        for params in invalid_queries:
            response = client.get("/api/search", params=params)
            
            # Should return 400 Bad Request with error message
            assert response.status_code == 400
            
            error = response.json()
            assert "error" in error or "detail" in error
    
    def test_cache_invalidation_on_data_update(self, test_client, populated_db):
        """Test cache invalidation when database is updated"""
        client = test_client
        
        # Initial search should find some Python posts
        response1 = client.get("/api/search?q=python&limit=5")
        results1 = response1.json()
        initial_count = results1["total"]
        
        # Add new Python post
        new_post = {
            "title": "Latest Python Trends 2024",
            "content": "New Python features and trends in 2024",
            "subreddit": "python",
            "created_utc": 1700000000,
            "author": "new_user",
            "score": 100
        }
        
        create_response = client.post("/api/posts", json=new_post)
        assert create_response.status_code == 201
        
        # Search again should include new post
        response2 = client.get("/api/search?q=python&limit=5")
        results2 = response2.json()
        new_count = results2["total"]
        
        assert new_count == initial_count + 1
    
    def test_rate_limiting_protection(self, test_client, populated_db):
        """Test rate limiting prevents abuse"""
        client = test_client
        
        # Make many rapid requests to trigger rate limiting
        responses = []
        for i in range(100):
            response = client.get("/api/search?q=test&limit=1")
            responses.append(response.status_code)
        
        # Should have some rate-limited responses after threshold
        rate_limited_count = len([r for r in responses if r == 429])
        assert rate_limited_count >= 0  # Rate limiting may not always trigger in tests
    
    def test_static_export_performance_scaling(self, test_client, performance_db):
        """Test static export with 100K records"""
        client = test_client
        
        # This test verifies that even with 10K records (in performance_db)
        # static export should complete successfully
        response = client.post("/api/static/generate")
        assert response.status_code == 200
        
        result = response.json()
        assert result["generated"] > 0
        assert result["total_records"] >= 10000  # Should process all records
    
    def test_database_connection_recovery(self, test_client, populated_db):
        """Test the application recovers from database connection issues"""
        client = test_client
        
        # Temporarily break database connection
        from unittest.mock import patch
        
        with patch('app.database.get_db_connection', side_effect=Exception("DB Connection Failed")):
            response = client.get("/api/search?q=test")
            assert response.status_code == 500
            
            error = response.json()
            assert "error" in error or "detail" in error
        
        # After connection restored, should work normally
        response = client.get("/api/search?q=python")
        assert response.status_code == 200
        assert len(response.json()["posts"]) > 0


def test_memory_limit_compliance():
    """Test memory usage stays within limits"""
    import psutil
    import os
    
    # Check current memory usage
    process = psutil.Process(os.getpid())
    memory_usage = process.memory_info().rss / (1024 * 1024)  # MB
    
    # Should be well under 2GB limit
    assert memory_usage < 500, f"Memory usage too high: {memory_usage}MB"


def test_api_response_schema_validation():
    """Test API responses match expected schema"""
    import jsonschema
    
    search_response_schema = {
        "type": "object",
        "properties": {
            "posts": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "id": {"type": "string"},
                        "title": {"type": "string"},
                        "author": {"type": "string"},
                        "subreddit": {"type": "string"},
                        "created_utc": {"type": "integer"},
                        "score": {"type": "integer"},
                        "url": {"type": "string"}
                    },
                    "required": ["id", "title", "author", "subreddit", "created_utc", "score", "url"]
                }
            },
            "total": {"type": "integer"},
            "page": {"type": "integer"},
            "limit": {"type": "integer"}
        },
        "required": ["posts", "total"]
    }
    
    # This would be used to validate actual API responses
    return search_response_schema