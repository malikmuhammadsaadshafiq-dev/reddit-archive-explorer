import pytest
import tempfile
import json
import os
from unittest.mock import patch, MagicMock
from pathlib import Path


class TestOfflineFunctionality:
    """Test that the static export works completely offline"""
    
    def test_post_detail_renders_without_internet(self, setup_test_data):
        """Test that post detail page renders correctly without internet connection"""
        # Mock offline scenario by blocking all network requests
        with patch('requests.get') as mock_get:
            mock_get.side_effect = Exception("Network unavailable - offline mode")
            
            # Test accessing post detail page
            client = setup_test_data['client']
            
            # Get a sample post
            response = client.get("/api/posts/test-post-1")
            assert response.status_code == 200
            
            post_data = response.json()
            
            # Verify essential fields are present in offline mode
            required_fields = ['id', 'title', 'content', 'author', 'created_utc', 'score']
            for field in required_fields:
                assert field in post_data, f"Required field '{field}' missing in offline mode"
    
    def test_static_export_completes_offline(self, app_instance):
        """Test that static export runs completely offline"""
        import subprocess
        import sys
        
        # Create a temporary directory for static export
        with tempfile.TemporaryDirectory() as temp_dir:
            # Mock network failure during static export
            env = os.environ.copy()
            env['PYTHONPATH'] = str(Path.cwd())
            
            # Simulate offline environment
            with patch('urllib.request.urlopen') as mock_urlopen:
                mock_urlopen.side_effect = Exception("Network unavailable")
                
                # Run static export script
                result = subprocess.run([
                    sys.executable, '-m', 'static_export', '--output-dir', temp_dir
                ], capture_output=True, text=True, env=env)
                
                # Export should complete successfully
                assert result.returncode == 0, f"Static export failed: {result.stderr}"
                
                # Verify output exists
                output_path = Path(temp_dir)
                assert (output_path / "index.html").exists()
                assert (output_path / "posts").exists()
                
                # Check that all static files are self-contained
                index_content = (output_path / "index.html").read_text()
                assert "cdn." not in index_content.lower(), "Should not rely on CDN"
                assert "googleapis." not in index_content.lower(), "Should not rely on external APIs"
    
    def test_search_works_offline(self, setup_offline_database):
        """Test search functionality in offline mode"""
        with patch('requests.get') as mock_get:
            mock_get.side_effect = Exception("Network unavailable")
            
            client = setup_offline_database['client']
            
            # Test search works locally
            response = client.get("/api/search?q=python&limit=5")
            assert response.status_code == 200
            
            results = response.json()
            assert "posts" in results
            assert isinstance(results["posts"], list)
            
            # Test pagination in offline mode
            response = client.get("/api/search?q=python&limit=10&offset=20")
            assert response.status_code == 200
    
    def test_cached_data_access(self, setup_cache):
        """Test access to cached data when offline"""
        # Simulate cache retrieval
        with patch('sqlite3.connect') as mock_connect:
            mock_conn = MagicMock()
            mock_cursor = MagicMock()
            
            mock_connect.return_value = mock_conn
            mock_conn.cursor.return_value = mock_cursor
            mock_cursor.fetchall.return_value = [
                ('1', 'Test Post', 'Content', 'python', 1610000000, 100, 'test_user', 'test_url')
            ]
            
            client = setup_cache['client']
            
            # Test getting post from cache
            response = client.get("/api/posts/1")
            assert response.status_code == 200
            
            post = response.json()
            assert post['id'] == '1'
            assert post['title'] == 'Test Post'
            assert post['subreddit'] == 'python'
    
    def test_static_files_are_self_contained(self, static_export_dir):
        """Verify all static files are self-contained"""
        static_path = static_export_dir['path']
        
        # Walk through all HTML files
        html_files = static_path.glob("**/*.html")
        
        for html_file in html_files:
            content = html_file.read_text()
            
            # Check for external dependencies
            forbidden_patterns = [
                'cdnjs.cloudflare.com',
                'fonts.googleapis.com',
                'ajax.googleapis.com',
                'https://',  # All external HTTPS references should be removed
                'http://url.com'  # Specific placeholder URLs
            ]
            
            for pattern in forbidden_patterns:
                assert pattern not in content, f"Found external dependency in {html_file}: {pattern}"
            
            # Check that all resources are relative or local
            assert 'src="/static/' in content or 'href="/static/' in content or 'src="./' in content


@pytest.fixture
def setup_test_data():
    """Setup with test data"""
    from fastapi.testclient import TestClient
    from app.main import app
    import sqlite3
    import tempfile
    
    # Create test database
    db_path = tempfile.mktemp(suffix='.db')
    conn = sqlite3.connect(db_path)
    
    # Setup test data
    conn.execute('''
        CREATE TABLE IF NOT EXISTS posts (
            id TEXT PRIMARY KEY,
            title TEXT,
            content TEXT,
            author TEXT,
            created_utc INTEGER,
            score INTEGER,
            url TEXT
        )
    ''')
    
    conn.execute("""
        INSERT OR IGNORE INTO posts (id, title, content, author, created_utc, score, url)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, ("test-post-1", "Python Discussion", "Content about Python", "user123", 1610000000, 150, "test-url"))
    
    conn.commit()
    
    with patch('sqlite3.connect', return_value=conn):
        client = TestClient(app)
        yield {'client': client, 'db_path': db_path}
    
    conn.close()
    try:
        os.unlink(db_path)
    except:
        pass


@pytest.fixture
def setup_offline_database():
    """Setup with pre-populated offline database"""
    from fastapi.testclient import TestClient
    from app.main import app
    import sqlite3
    import tempfile
    
    db_path = tempfile.mktemp(suffix='.db')
    conn = sqlite3.connect(db_path)
    
    # Create and populate database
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
    
    # Add sample data
    for i in range(100):
        conn.execute("""
            INSERT OR IGNORE INTO posts (id, title, content, subreddit, created_utc, score, author, url)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (f"post_{i}", f"Python Post {i}", f"Content about Python and programming {i}", "python", 1610000000 + i, 100 + i, f"user_{i}", f"https://reddit.com/{i}"))
    
    conn.commit()
    
    with patch('sqlite3.connect', return_value=conn):
        client = TestClient(app)
        yield {'client': client, 'db_path': db_path}
    
    conn.close()
    try:
        os.unlink(db_path)
    except:
        pass


@pytest.fixture
def setup_cache():
    """Setup with mock cache"""
    from fastapi.testclient import TestClient
    from app.main import app
    
    client = TestClient(app)
    return {'client': client}


@pytest.fixture
def static_export_dir():
    """Create temporary static export directory"""
    import tempfile
    import shutil
    from pathlib import Path
    
    temp_dir = tempfile.mkdtemp()
    static_path = Path(temp_dir) / "static_export"
    static_path.mkdir()
    
    # Create sample static files
    (static_path / "index.html").write_text("""
        <!DOCTYPE html>
        <html>
        <head>
            <link rel="stylesheet" href="./static/style.css">
        </head>
        <body>
            <div id="root"></div>
            <script src="./static/app.js"></script>
        </body>
        </html>
    """)
    
    (static_path / "posts").mkdir()
    (static_path / "posts" / "post1.html").write_text("Post content")
    
    yield {'path': static_path}
    
    shutil.rmtree(temp_dir)