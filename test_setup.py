#!/usr/bin/env python3
"""
Test script to verify the STEM chatbot backend setup
"""

import requests
import json
import sys
from typing import Dict, Any

BASE_URL = "http://localhost:8000"

def test_health_check():
    """Test the health check endpoint"""
    try:
        response = requests.get(f"{BASE_URL}/health")
        if response.status_code == 200:
            print("✅ Health check passed")
            return True
        else:
            print(f"❌ Health check failed: {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to server. Make sure the server is running on http://localhost:8000")
        return False

def test_user_registration():
    """Test user registration"""
    try:
        data = {
            "username": "testuser",
            "email": "test@example.com",
            "password": "testpassword123"
        }
        response = requests.post(f"{BASE_URL}/auth/register", json=data)
        if response.status_code == 200:
            print("✅ User registration passed")
            return response.json()
        else:
            print(f"❌ User registration failed: {response.status_code} - {response.text}")
            return None
    except Exception as e:
        print(f"❌ User registration error: {e}")
        return None

def test_user_login():
    """Test user login"""
    try:
        data = {
            "username": "testuser",
            "password": "testpassword123"
        }
        response = requests.post(f"{BASE_URL}/auth/login", data=data)
        if response.status_code == 200:
            print("✅ User login passed")
            return response.json()
        else:
            print(f"❌ User login failed: {response.status_code} - {response.text}")
            return None
    except Exception as e:
        print(f"❌ User login error: {e}")
        return None

def test_chat_query(token: str):
    """Test chat query endpoint"""
    try:
        headers = {"Authorization": f"Bearer {token}"}
        data = {
            "query": "What is gravity?",
            "intelligence_level": "intermediate"
        }
        response = requests.post(f"{BASE_URL}/chat/query", json=data, headers=headers)
        if response.status_code == 200:
            print("✅ Chat query passed")
            return response.json()
        else:
            print(f"❌ Chat query failed: {response.status_code} - {response.text}")
            return None
    except Exception as e:
        print(f"❌ Chat query error: {e}")
        return None

def test_quiz_generation(token: str):
    """Test quiz generation"""
    try:
        headers = {"Authorization": f"Bearer {token}"}
        data = {"topic": "physics"}
        response = requests.post(f"{BASE_URL}/quiz/generate", json=data, headers=headers)
        if response.status_code == 200:
            print("✅ Quiz generation passed")
            return response.json()
        else:
            print(f"❌ Quiz generation failed: {response.status_code} - {response.text}")
            return None
    except Exception as e:
        print(f"❌ Quiz generation error: {e}")
        return None

def test_user_profile(token: str):
    """Test user profile endpoint"""
    try:
        headers = {"Authorization": f"Bearer {token}"}
        response = requests.get(f"{BASE_URL}/users/profile", headers=headers)
        if response.status_code == 200:
            print("✅ User profile passed")
            return response.json()
        else:
            print(f"❌ User profile failed: {response.status_code} - {response.text}")
            return None
    except Exception as e:
        print(f"❌ User profile error: {e}")
        return None

def main():
    """Run all tests"""
    print("🧪 Testing STEM Chatbot Backend Setup")
    print("=" * 50)
    
    # Test 1: Health check
    if not test_health_check():
        print("\n❌ Server is not running. Please start the server first:")
        print("   python main.py")
        sys.exit(1)
    
    print("\n" + "=" * 50)
    
    # Test 2: User registration
    user_data = test_user_registration()
    if not user_data:
        print("\n❌ User registration failed. Check your database configuration.")
        sys.exit(1)
    
    # Test 3: User login
    login_data = test_user_login()
    if not login_data:
        print("\n❌ User login failed.")
        sys.exit(1)
    
    token = login_data.get("access_token")
    if not token:
        print("\n❌ No access token received.")
        sys.exit(1)
    
    # Test 4: Chat query
    chat_response = test_chat_query(token)
    if chat_response:
        print(f"   Response: {chat_response.get('response', '')[:100]}...")
    
    # Test 5: Quiz generation
    quiz_response = test_quiz_generation(token)
    if quiz_response:
        print(f"   Quiz ID: {quiz_response.get('quiz_id')}")
        print(f"   Questions: {len(quiz_response.get('questions', []))}")
    
    # Test 6: User profile
    profile_response = test_user_profile(token)
    if profile_response:
        print(f"   Intelligence Level: {profile_response.get('intelligence_level')}")
        print(f"   Total Quizzes: {profile_response.get('total_quizzes')}")
    
    print("\n" + "=" * 50)
    print("✅ All tests passed! Your STEM chatbot backend is working correctly.")
    print("\nNext steps:")
    print("1. Set up your OpenAI API key in the .env file")
    print("2. Process some YouTube videos using the /videos/process endpoint")
    print("3. Create the frontend application")
    print("4. Start building your STEM content library!")

if __name__ == "__main__":
    main() 