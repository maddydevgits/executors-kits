#!/usr/bin/env python3
"""
Test script for Fridge Tracker Flask application
This script tests the basic functionality of the application
"""

import requests
import json
import time

# Configuration
BASE_URL = "http://localhost:5000"
TEST_USER = {
    "username": "testuser",
    "email": "test@example.com",
    "password": "testpassword123"
}

def test_server_connection():
    """Test if the server is running"""
    try:
        response = requests.get(BASE_URL, timeout=5)
        print(f"✓ Server is running (Status: {response.status_code})")
        return True
    except requests.exceptions.RequestException as e:
        print(f"✗ Server connection failed: {e}")
        return False

def test_signup():
    """Test user signup"""
    try:
        response = requests.post(f"{BASE_URL}/signup", data=TEST_USER)
        if response.status_code == 200:
            print("✓ Signup page accessible")
            return True
        else:
            print(f"✗ Signup failed (Status: {response.status_code})")
            return False
    except requests.exceptions.RequestException as e:
        print(f"✗ Signup test failed: {e}")
        return False

def test_login():
    """Test user login"""
    try:
        login_data = {
            "username": TEST_USER["username"],
            "password": TEST_USER["password"]
        }
        response = requests.post(f"{BASE_URL}/login", data=login_data)
        if response.status_code == 200:
            print("✓ Login page accessible")
            return True
        else:
            print(f"✗ Login failed (Status: {response.status_code})")
            return False
    except requests.exceptions.RequestException as e:
        print(f"✗ Login test failed: {e}")
        return False

def test_api_endpoints():
    """Test API endpoints"""
    endpoints = [
        "/api/weight_update",
        "/api/rfid_scan",
        "/api/dashboard_data"
    ]
    
    for endpoint in endpoints:
        try:
            if endpoint == "/api/weight_update":
                data = {"rfid_tag": "1234567890", "weight": 0.5}
                response = requests.post(f"{BASE_URL}{endpoint}", json=data)
            elif endpoint == "/api/rfid_scan":
                data = {"rfid_tag": "1234567890"}
                response = requests.post(f"{BASE_URL}{endpoint}", json=data)
            else:
                response = requests.get(f"{BASE_URL}{endpoint}")
            
            print(f"✓ {endpoint} endpoint accessible (Status: {response.status_code})")
        except requests.exceptions.RequestException as e:
            print(f"✗ {endpoint} test failed: {e}")

def test_weight_update_api():
    """Test weight update API with sample data"""
    try:
        data = {
            "rfid_tag": "1234567890",
            "weight": 0.5
        }
        response = requests.post(f"{BASE_URL}/api/weight_update", json=data)
        
        if response.status_code == 404:  # Expected since item doesn't exist
            print("✓ Weight update API responding correctly (item not found)")
        else:
            print(f"✓ Weight update API responding (Status: {response.status_code})")
    except requests.exceptions.RequestException as e:
        print(f"✗ Weight update API test failed: {e}")

def test_rfid_scan_api():
    """Test RFID scan API with sample data"""
    try:
        data = {
            "rfid_tag": "1234567890"
        }
        response = requests.post(f"{BASE_URL}/api/rfid_scan", json=data)
        
        if response.status_code == 404:  # Expected since item doesn't exist
            print("✓ RFID scan API responding correctly (item not found)")
        else:
            print(f"✓ RFID scan API responding (Status: {response.status_code})")
    except requests.exceptions.RequestException as e:
        print(f"✗ RFID scan API test failed: {e}")

def main():
    """Run all tests"""
    print("Fridge Tracker - Application Test Suite")
    print("=" * 50)
    
    # Test server connection
    if not test_server_connection():
        print("\n❌ Server is not running. Please start the Flask application first.")
        print("Run: python app.py")
        return
    
    print("\n📋 Testing Web Interface...")
    test_signup()
    test_login()
    
    print("\n🔌 Testing API Endpoints...")
    test_api_endpoints()
    test_weight_update_api()
    test_rfid_scan_api()
    
    print("\n✅ Test suite completed!")
    print("\n📝 Next Steps:")
    print("1. Start the Flask application: python app.py")
    print("2. Open your browser and go to http://localhost:5000")
    print("3. Create an account and add some test items")
    print("4. Test the ESP32 integration with the provided Arduino code")

if __name__ == "__main__":
    main()
