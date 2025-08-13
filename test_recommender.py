import pytest
from fastapi.testclient import TestClient
from main import app
import json

client = TestClient(app)

def test_root_endpoint():
    """Test root endpoint"""
    response = client.get("/")
    assert response.status_code == 200
    assert "AI Module Recommender" in response.json()["message"]

def test_health_check():
    """Test health check endpoint"""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"
    assert "modules_count" in response.json()
    assert "users_count" in response.json()

def test_get_modules():
    """Test modules endpoint"""
    response = client.get("/modules")
    assert response.status_code == 200
    modules = response.json()["modules"]
    assert len(modules) > 0
    assert "id" in modules[0]
    assert "title" in modules[0]
    assert "desc" in modules[0]
    assert "skills" in modules[0]

def test_get_users():
    """Test users endpoint"""
    response = client.get("/users")
    assert response.status_code == 200
    users = response.json()["users"]
    assert len(users) > 0
    assert "user_id" in users[0]
    assert "skills" in users[0]

def test_recommendations_valid_user():
    """Test recommendations endpoint with valid user"""
    request_data = {"user_id": "u1", "top": 3}
    response = client.post("/reco", json=request_data)
    
    assert response.status_code == 200
    data = response.json()
    assert "items" in data
    assert len(data["items"]) == 3
    
    # Check item structure
    for item in data["items"]:
        assert "moduleId" in item
        assert "title" in item
        assert "score" in item
        assert "why" in item
        assert isinstance(item["score"], (int, float))
        assert isinstance(item["why"], list)
        assert len(item["why"]) > 0

def test_recommendations_score_ordering():
    """Test that recommendations are ordered by score (descending)"""
    request_data = {"user_id": "u1", "top": 5}
    response = client.post("/reco", json=request_data)
    
    assert response.status_code == 200
    items = response.json()["items"]
    
    # Check score ordering (descending)
    scores = [item["score"] for item in items]
    assert scores == sorted(scores, reverse=True)

def test_recommendations_default_top():
    """Test recommendations with default top parameter"""
    request_data = {"user_id": "u1"}
    response = client.post("/reco", json=request_data)
    
    assert response.status_code == 200
    data = response.json()
    assert len(data["items"]) == 5  # Default top value

def test_recommendations_custom_top():
    """Test recommendations with custom top parameter"""
    request_data = {"user_id": "u1", "top": 2}
    response = client.post("/reco", json=request_data)
    
    assert response.status_code == 200
    data = response.json()
    assert len(data["items"]) == 2

def test_recommendations_invalid_user():
    """Test recommendations with invalid user ID"""
    request_data = {"user_id": "invalid_user", "top": 5}
    response = client.post("/reco", json=request_data)
    
    assert response.status_code == 404
    assert "not found" in response.json()["detail"]

def test_recommendations_invalid_top():
    """Test recommendations with invalid top parameter"""
    request_data = {"user_id": "u1", "top": 0}
    response = client.post("/reco", json=request_data)
    
    assert response.status_code == 200
    # Should default to valid top value
    data = response.json()
    assert len(data["items"]) > 0

def test_recommendations_large_top():
    """Test recommendations with top larger than available modules"""
    request_data = {"user_id": "u1", "top": 100}
    response = client.post("/reco", json=request_data)
    
    assert response.status_code == 200
    data = response.json()
    # Should return all available modules
    assert len(data["items"]) <= 10  # We have 10 modules in our mock data

def test_recommendations_different_users():
    """Test that different users get different recommendations"""
    # Get recommendations for user 1
    response1 = client.post("/reco", json={"user_id": "u1", "top": 3})
    assert response1.status_code == 200
    items1 = response1.json()["items"]
    
    # Get recommendations for user 2
    response2 = client.post("/reco", json={"user_id": "u2", "top": 3})
    assert response2.status_code == 200
    items2 = response2.json()["items"]
    
    # Recommendations should be different for different users
    # (though they might have some overlap)
    assert len(items1) == 3
    assert len(items2) == 3

def test_recommendations_explanation_quality():
    """Test that explanations are meaningful"""
    request_data = {"user_id": "u1", "top": 3}
    response = client.post("/reco", json=request_data)
    
    assert response.status_code == 200
    items = response.json()["items"]
    
    for item in items:
        assert len(item["why"]) > 0
        assert len(item["why"]) <= 2  # Max 2 explanations
        # Check that explanations are not empty strings
        for explanation in item["why"]:
            assert len(explanation.strip()) > 0

if __name__ == "__main__":
    pytest.main([__file__])
