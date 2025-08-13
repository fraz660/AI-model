#!/usr/bin/env python3
"""
Demo script for the AI Module Recommender API
Run this after starting the service with: python main.py
"""

import requests
import json
import time

# API base URL
BASE_URL = "http://localhost:8001"

def test_health():
    """Test the health endpoint"""
    print("🔍 Testing health endpoint...")
    try:
        response = requests.get(f"{BASE_URL}/health")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Service is healthy!")
            print(f"   Modules: {data['modules_count']}")
            print(f"   Users: {data['users_count']}")
        else:
            print(f"❌ Health check failed: {response.status_code}")
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to service. Make sure it's running on port 8001")
        return False
    return True

def test_modules():
    """Test the modules endpoint"""
    print("\n🔍 Testing modules endpoint...")
    try:
        response = requests.get(f"{BASE_URL}/modules")
        if response.status_code == 200:
            modules = response.json()["modules"]
            print(f"✅ Found {len(modules)} modules")
            for i, module in enumerate(modules[:3]):  # Show first 3
                print(f"   {i+1}. {module['title']} ({module['category']})")
        else:
            print(f"❌ Failed to get modules: {response.status_code}")
    except Exception as e:
        print(f"❌ Error: {e}")

def test_users():
    """Test the users endpoint"""
    print("\n🔍 Testing users endpoint...")
    try:
        response = requests.get(f"{BASE_URL}/users")
        if response.status_code == 200:
            users = response.json()["users"]
            print(f"✅ Found {len(users)} users")
            for user in users:
                print(f"   {user['user_id']}: {', '.join(user['skills'][:3])}...")
        else:
            print(f"❌ Failed to get users: {response.status_code}")
    except Exception as e:
        print(f"❌ Error: {e}")

def test_recommendations(user_id, top=3):
    """Test the recommendations endpoint"""
    print(f"\n🔍 Testing recommendations for user {user_id} (top {top})...")
    
    request_data = {
        "user_id": user_id,
        "top": top
    }
    
    try:
        response = requests.post(f"{BASE_URL}/reco", json=request_data)
        if response.status_code == 200:
            data = response.json()
            items = data["items"]
            print(f"✅ Got {len(items)} recommendations:")
            
            for i, item in enumerate(items, 1):
                print(f"\n   {i}. {item['title']}")
                print(f"      Score: {item['score']:.4f}")
                print(f"      Why: {'; '.join(item['why'])}")
        else:
            print(f"❌ Failed to get recommendations: {response.status_code}")
            print(f"   Response: {response.text}")
    except Exception as e:
        print(f"❌ Error: {e}")

def test_invalid_user():
    """Test error handling for invalid user"""
    print("\n🔍 Testing invalid user handling...")
    
    request_data = {
        "user_id": "invalid_user",
        "top": 5
    }
    
    try:
        response = requests.post(f"{BASE_URL}/reco", json=request_data)
        if response.status_code == 404:
            print("✅ Correctly handled invalid user (404)")
        else:
            print(f"❌ Expected 404, got {response.status_code}")
    except Exception as e:
        print(f"❌ Error: {e}")

def main():
    """Run all demo tests"""
    print("🚀 AI Module Recommender Demo")
    print("=" * 40)
    
    # Test if service is running
    if not test_health():
        print("\n💡 To start the service, run: python main.py")
        return
    
    # Test basic endpoints
    test_modules()
    test_users()
    
    # Test recommendations for different users
    test_recommendations("u1", 3)
    test_recommendations("u2", 2)
    
    # Test error handling
    test_invalid_user()
    
    print("\n🎉 Demo completed!")
    print("\n💡 Try different user IDs (u1, u2, u3, u4, u5) and top values")
    print("💡 Check the API documentation at: http://localhost:8001/docs")

if __name__ == "__main__":
    main()
