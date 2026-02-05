"""
Test script for Honeypot API
Run this to test your deployed API
"""
import requests
import json
from datetime import datetime
import time

# ============================================
# CONFIGURATION - UPDATE THESE!
# ============================================
API_URL = "http://localhost:8000"  # Change to your Railway URL
API_KEY = "your-secret-api-key-change-this"  # Your API key from .env

# ============================================
# Test Cases
# ============================================

def test_health():
    """Test health endpoint"""
    print("\n" + "="*60)
    print("TEST 1: Health Check")
    print("="*60)
    
    url = f"{API_URL}/api/health"
    response = requests.get(url)
    
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    
    return response.status_code == 200


def test_bank_fraud():
    """Test bank fraud detection"""
    print("\n" + "="*60)
    print("TEST 2: Bank Fraud Detection")
    print("="*60)
    
    session_id = f"test-bank-{int(time.time())}"
    
    payload = {
        "sessionId": session_id,
        "message": {
            "sender": "scammer",
            "text": "URGENT: Your bank account will be blocked today. Update KYC immediately at bit.ly/kyc-update or call 9876543210",
            "timestamp": datetime.utcnow().isoformat() + "Z"
        },
        "conversationHistory": [],
        "metadata": {
            "channel": "SMS",
            "language": "English",
            "locale": "IN"
        }
    }
    
    headers = {
        "x-api-key": API_KEY,
        "Content-Type": "application/json"
    }
    
    url = f"{API_URL}/api/message"
    response = requests.post(url, json=payload, headers=headers)
    
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    
    if response.status_code == 200:
        data = response.json()
        return data.get("scamDetected", False)
    return False


def test_upi_fraud():
    """Test UPI fraud detection"""
    print("\n" + "="*60)
    print("TEST 3: UPI Fraud Detection")
    print("="*60)
    
    session_id = f"test-upi-{int(time.time())}"
    
    payload = {
        "sessionId": session_id,
        "message": {
            "sender": "scammer",
            "text": "Congratulations! You have won Rs 50,000 cashback. Share your UPI ID to receive payment.",
            "timestamp": datetime.utcnow().isoformat() + "Z"
        },
        "conversationHistory": [],
        "metadata": {
            "channel": "WhatsApp",
            "language": "English",
            "locale": "IN"
        }
    }
    
    headers = {
        "x-api-key": API_KEY,
        "Content-Type": "application/json"
    }
    
    url = f"{API_URL}/api/message"
    response = requests.post(url, json=payload, headers=headers)
    
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    
    if response.status_code == 200:
        data = response.json()
        return data.get("scamDetected", False)
    return False


def test_multi_turn_conversation():
    """Test multi-turn conversation"""
    print("\n" + "="*60)
    print("TEST 4: Multi-Turn Conversation")
    print("="*60)
    
    session_id = f"test-multiturn-{int(time.time())}"
    conversation_history = []
    
    headers = {
        "x-api-key": API_KEY,
        "Content-Type": "application/json"
    }
    
    messages = [
        "Your UPI payment of Rs 5000 failed. Verify your account at paytm.secure-verify.com",
        "Click the link and enter your UPI PIN to verify",
        "Why are you not responding? Your account will be blocked!",
    ]
    
    for i, msg in enumerate(messages):
        print(f"\n--- Turn {i+1} ---")
        
        payload = {
            "sessionId": session_id,
            "message": {
                "sender": "scammer",
                "text": msg,
                "timestamp": datetime.utcnow().isoformat() + "Z"
            },
            "conversationHistory": conversation_history.copy(),
            "metadata": {
                "channel": "SMS",
                "language": "English",
                "locale": "IN"
            }
        }
        
        url = f"{API_URL}/api/message"
        response = requests.post(url, json=payload, headers=headers)
        
        print(f"Scammer: {msg}")
        
        if response.status_code == 200:
            data = response.json()
            agent_response = data.get("response", {}).get("text", "")
            print(f"Agent: {agent_response}")
            
            # Add to conversation history
            conversation_history.append({
                "sender": "scammer",
                "text": msg,
                "timestamp": datetime.utcnow().isoformat() + "Z"
            })
            conversation_history.append({
                "sender": "user",
                "text": agent_response,
                "timestamp": datetime.utcnow().isoformat() + "Z"
            })
            
            # Show extracted intelligence
            intel = data.get("extractedIntelligence", {})
            if any(intel.values()):
                print(f"Intelligence Extracted: {json.dumps(intel, indent=2)}")
        else:
            print(f"Error: {response.status_code}")
            print(response.text)
            return False
        
        time.sleep(1)  # Small delay between turns
    
    return True


def test_intelligence_extraction():
    """Test intelligence extraction"""
    print("\n" + "="*60)
    print("TEST 5: Intelligence Extraction")
    print("="*60)
    
    session_id = f"test-intel-{int(time.time())}"
    
    # Message with multiple intelligence items
    payload = {
        "sessionId": session_id,
        "message": {
            "sender": "scammer",
            "text": "Transfer money to SBIN0001234, account 123456789012. Or use UPI: scammer@paytm. Visit http://phishing-site.com or call +919876543210 immediately!",
            "timestamp": datetime.utcnow().isoformat() + "Z"
        },
        "conversationHistory": [],
        "metadata": {
            "channel": "SMS",
            "language": "English",
            "locale": "IN"
        }
    }
    
    headers = {
        "x-api-key": API_KEY,
        "Content-Type": "application/json"
    }
    
    url = f"{API_URL}/api/message"
    response = requests.post(url, json=payload, headers=headers)
    
    print(f"Status Code: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        intel = data.get("extractedIntelligence", {})
        
        print(f"\nExtracted Intelligence:")
        print(f"  Bank Accounts: {intel.get('bankAccounts', [])}")
        print(f"  UPI IDs: {intel.get('upiIds', [])}")
        print(f"  Phishing Links: {intel.get('phishingLinks', [])}")
        print(f"  Phone Numbers: {intel.get('phoneNumbers', [])}")
        print(f"  Keywords: {intel.get('suspiciousKeywords', [])}")
        
        # Check if at least some intelligence was extracted
        has_intel = any([
            intel.get('bankAccounts'),
            intel.get('upiIds'),
            intel.get('phishingLinks'),
            intel.get('phoneNumbers')
        ])
        
        return has_intel
    
    print(f"Error: {response.text}")
    return False


def test_authentication():
    """Test API authentication"""
    print("\n" + "="*60)
    print("TEST 6: Authentication")
    print("="*60)
    
    payload = {
        "sessionId": "test-auth",
        "message": {
            "sender": "scammer",
            "text": "Test message",
            "timestamp": datetime.utcnow().isoformat() + "Z"
        },
        "conversationHistory": []
    }
    
    # Test without API key
    print("\nTesting without API key...")
    url = f"{API_URL}/api/message"
    response = requests.post(url, json=payload)
    print(f"Status Code: {response.status_code}")
    
    if response.status_code == 401:
        print("✅ Authentication working - rejected request without API key")
        return True
    else:
        print("❌ Authentication issue - should reject without API key")
        return False


def run_all_tests():
    """Run all tests"""
    print("\n" + "="*60)
    print("HONEYPOT API TEST SUITE")
    print("="*60)
    print(f"API URL: {API_URL}")
    print(f"API Key: {API_KEY[:10]}..." if len(API_KEY) > 10 else "NOT SET")
    
    results = {}
    
    # Run tests
    results["Health Check"] = test_health()
    time.sleep(1)
    
    results["Authentication"] = test_authentication()
    time.sleep(1)
    
    results["Bank Fraud Detection"] = test_bank_fraud()
    time.sleep(2)
    
    results["UPI Fraud Detection"] = test_upi_fraud()
    time.sleep(2)
    
    results["Intelligence Extraction"] = test_intelligence_extraction()
    time.sleep(2)
    
    results["Multi-Turn Conversation"] = test_multi_turn_conversation()
    
    # Print summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    
    for test_name, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{test_name:.<40} {status}")
    
    print("="*60)
    print(f"Results: {passed}/{total} tests passed")
    print("="*60)
    
    if passed == total:
        print("\n🎉 All tests passed! Your API is ready for submission!")
    else:
        print("\n⚠️ Some tests failed. Please check the errors above.")


if __name__ == "__main__":
    # Update these before running!
    if API_URL == "http://localhost:8000":
        print("⚠️  WARNING: Using localhost URL")
        print("   For deployment testing, update API_URL to your Railway/Render URL")
        print()
    
    if API_KEY == "your-secret-api-key-change-this":
        print("❌ ERROR: Please update API_KEY in this script!")
        print("   Set it to the value in your .env file")
        exit(1)
    
    try:
        run_all_tests()
    except KeyboardInterrupt:
        print("\n\nTests interrupted by user")
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
