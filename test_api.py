#!/usr/bin/env python3
"""
Quick test script for MoodMate API
"""
import requests
import json
import time

def test_api():
    base_url = "http://localhost:8000"
    
    print("🧪 Testing MoodMate AI API...")
    
    # Test health endpoint
    try:
        response = requests.get(f"{base_url}/api/health", timeout=5)
        if response.status_code == 200:
            print("✅ Health check passed")
            health_data = response.json()
            print(f"   Models loaded: {health_data.get('models_loaded', False)}")
        else:
            print("❌ Health check failed")
            return False
    except requests.exceptions.RequestException as e:
        print(f"❌ Cannot connect to server: {e}")
        print("💡 Make sure to run: python3 start_server.py")
        return False
    
    # Test chat endpoint
    test_messages = [
        "Hello, how are you?",
        "I'm feeling really anxious today",
        "I'm so happy!"
    ]
    
    for msg in test_messages:
        try:
            response = requests.post(
                f"{base_url}/api/chat",
                json={"message": msg},
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                print(f"✅ Message: '{msg}'")
                print(f"   Response: {data['reply'][:100]}...")
                if 'classification' in data:
                    print(f"   Classification: {data['classification']} ({data.get('confidence', 0):.3f})")
            else:
                print(f"❌ Chat test failed for: '{msg}'")
                
        except requests.exceptions.RequestException as e:
            print(f"❌ Request failed: {e}")
    
    print("\n🎉 API testing completed!")
    return True

if __name__ == "__main__":
    test_api()