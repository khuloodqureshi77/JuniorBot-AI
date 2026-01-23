import requests
import json

def test_casual_message(message):
    """Test casual message handling"""
    url = "http://localhost:8000/chat/query"
    
    # You'll need to replace this with a valid token from your system
    headers = {
        "Authorization": "Bearer YOUR_TOKEN_HERE",
        "Content-Type": "application/json"
    }
    
    data = {
        "query": message,
        "intelligence_level": "intermediate"
    }
    
    try:
        response = requests.post(url, headers=headers, json=data)
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Success for '{message}':")
            print(f"   Response: {result['response']}")
            print(f"   Topic: {result.get('topic', 'N/A')}")
            print(f"   Has clips: {bool(result.get('relevant_clips'))}")
            print(f"   Has 3D model: {bool(result.get('relevant_model'))}")
        else:
            print(f"❌ Error for '{message}': {response.status_code}")
            print(f"   Response: {response.text}")
    except Exception as e:
        print(f"❌ Exception for '{message}': {e}")

if __name__ == "__main__":
    print("Testing casual message handling...")
    print("=" * 50)
    
    # Test various casual messages
    casual_messages = [
        "hi",
        "what's up",
        "thanks",
        "goodbye",
        "how are you",
        "cool",
        "hello there"
    ]
    
    for msg in casual_messages:
        test_casual_message(msg)
        print("-" * 30)
    
    print("\nNote: You need to replace 'YOUR_TOKEN_HERE' with a valid token from your system")
