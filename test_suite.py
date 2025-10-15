#!/usr/bin/env python3
"""
Test suite for AI Customer Support Bot
"""

import unittest
import requests
import json
import time
import os
from unittest.mock import patch, MagicMock

class TestAISupportBot(unittest.TestCase):
    """Test cases for AI Customer Support Bot"""
    
    BASE_URL = "http://localhost:8000"
    
    def setUp(self):
        """Set up test environment"""
        self.session_id = f"test_session_{int(time.time())}"
        self.test_faq = {
            "question": "Test question for unit testing",
            "answer": "This is a test answer for unit testing purposes",
            "category": "Test",
            "keywords": ["test", "unit", "testing"]
        }
    
    def test_server_connection(self):
        """Test if server is running and accessible"""
        try:
            response = requests.get(f"{self.BASE_URL}/stats", timeout=5)
            self.assertEqual(response.status_code, 200)
        except requests.exceptions.ConnectionError:
            self.fail("Server is not running. Please start the server first.")
    
    def test_chat_endpoint(self):
        """Test basic chat functionality"""
        response = requests.post(f"{self.BASE_URL}/chat", json={
            "message": "Hello, I need help",
            "session_id": self.session_id
        })
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn("response", data)
        self.assertIn("session_id", data)
        self.assertIn("escalated", data)
        self.assertEqual(data["session_id"], self.session_id)
    
    def test_faq_response(self):
        """Test FAQ-based responses"""
        faq_questions = [
            "How do I reset my password?",
            "What are your business hours?",
            "How do I cancel my subscription?"
        ]
        
        for question in faq_questions:
            with self.subTest(question=question):
                response = requests.post(f"{self.BASE_URL}/chat", json={
                    "message": question,
                    "session_id": self.session_id
                })
                
                self.assertEqual(response.status_code, 200)
                data = response.json()
                self.assertIsInstance(data["response"], str)
                self.assertGreater(len(data["response"]), 10)  # Response should be meaningful
    
    def test_conversation_history(self):
        """Test conversation history retrieval"""
        # Send a message first
        requests.post(f"{self.BASE_URL}/chat", json={
            "message": "Test message for history",
            "session_id": self.session_id
        })
        
        # Retrieve history
        response = requests.get(f"{self.BASE_URL}/conversations/{self.session_id}")
        
        self.assertEqual(response.status_code, 200)
        history = response.json()
        self.assertIsInstance(history, list)
        self.assertGreater(len(history), 0)
        
        # Check message structure
        message = history[0]
        self.assertIn("user_message", message)
        self.assertIn("bot_response", message)
        self.assertIn("timestamp", message)
    
    def test_faq_management(self):
        """Test FAQ CRUD operations"""
        # Get existing FAQs
        response = requests.get(f"{self.BASE_URL}/faqs")
        self.assertEqual(response.status_code, 200)
        initial_faqs = response.json()
        initial_count = len(initial_faqs)
        
        # Add new FAQ
        response = requests.post(f"{self.BASE_URL}/faqs", json=self.test_faq)
        self.assertEqual(response.status_code, 200)
        new_faq = response.json()
        self.assertEqual(new_faq["question"], self.test_faq["question"])
        
        # Verify FAQ was added
        response = requests.get(f"{self.BASE_URL}/faqs")
        self.assertEqual(response.status_code, 200)
        updated_faqs = response.json()
        self.assertEqual(len(updated_faqs), initial_count + 1)
    
    def test_escalation_scenario(self):
        """Test escalation functionality"""
        escalation_message = "I need to speak to a manager immediately"
        
        response = requests.post(f"{self.BASE_URL}/chat", json={
            "message": escalation_message,
            "session_id": self.session_id
        })
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        
        # Check if escalation was triggered
        if data.get("escalated"):
            self.assertIn("escalation_reason", data)
            self.assertIsNotNone(data["escalation_reason"])
    
    def test_session_persistence(self):
        """Test session persistence across multiple messages"""
        messages = [
            "Hello, I need help",
            "I'm having trouble with my account",
            "Can you help me reset my password?"
        ]
        
        for message in messages:
            response = requests.post(f"{self.BASE_URL}/chat", json={
                "message": message,
                "session_id": self.session_id
            })
            self.assertEqual(response.status_code, 200)
        
        # Check that all messages are in history
        response = requests.get(f"{self.BASE_URL}/conversations/{self.session_id}")
        self.assertEqual(response.status_code, 200)
        history = response.json()
        self.assertEqual(len(history), len(messages))
    
    def test_statistics_endpoint(self):
        """Test statistics endpoint"""
        response = requests.get(f"{self.BASE_URL}/stats")
        
        self.assertEqual(response.status_code, 200)
        stats = response.json()
        
        self.assertIn("total_conversations", stats)
        self.assertIn("escalated_conversations", stats)
        self.assertIn("escalation_rate", stats)
        self.assertIn("total_faqs", stats)
        
        # Check data types
        self.assertIsInstance(stats["total_conversations"], int)
        self.assertIsInstance(stats["escalated_conversations"], int)
        self.assertIsInstance(stats["escalation_rate"], float)
        self.assertIsInstance(stats["total_faqs"], int)
    
    def test_error_handling(self):
        """Test error handling for invalid requests"""
        # Test empty message
        response = requests.post(f"{self.BASE_URL}/chat", json={
            "message": "",
            "session_id": self.session_id
        })
        self.assertEqual(response.status_code, 200)  # Should handle gracefully
        
        # Test invalid session ID
        response = requests.get(f"{self.BASE_URL}/conversations/invalid_session")
        self.assertEqual(response.status_code, 200)  # Should return empty list
    
    def test_response_format(self):
        """Test response format consistency"""
        response = requests.post(f"{self.BASE_URL}/chat", json={
            "message": "Test message",
            "session_id": self.session_id
        })
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        
        # Check required fields
        required_fields = ["response", "escalated", "session_id"]
        for field in required_fields:
            self.assertIn(field, data)
        
        # Check data types
        self.assertIsInstance(data["response"], str)
        self.assertIsInstance(data["escalated"], bool)
        self.assertIsInstance(data["session_id"], str)
    
    def test_contextual_memory(self):
        """Test contextual memory functionality"""
        # Send initial message
        requests.post(f"{self.BASE_URL}/chat", json={
            "message": "I'm having trouble logging in",
            "session_id": self.session_id
        })
        
        # Send follow-up message that should use context
        response = requests.post(f"{self.BASE_URL}/chat", json={
            "message": "I tried resetting my password but didn't get the email",
            "session_id": self.session_id
        })
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        
        # Response should be contextual and helpful
        self.assertGreater(len(data["response"]), 20)
        self.assertIsInstance(data["response"], str)

class TestAIIntegration(unittest.TestCase):
    """Test AI integration and prompt handling"""
    
    def test_gemini_integration(self):
        """Test Google Gemini API integration"""
        # This test requires a valid Gemini API key
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key or api_key == "your_gemini_api_key_here":
            self.skipTest("Gemini API key not configured")
        
        # Test with a simple request
        response = requests.post("http://localhost:8000/chat", json={
            "message": "Hello, can you help me?",
            "session_id": f"ai_test_{int(time.time())}"
        })
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIsInstance(data["response"], str)
        self.assertGreater(len(data["response"]), 5)

def run_performance_test():
    """Run performance tests"""
    print("\n🚀 Running Performance Tests...")
    
    session_id = f"perf_test_{int(time.time())}"
    start_time = time.time()
    
    # Send multiple messages rapidly
    for i in range(10):
        response = requests.post("http://localhost:8000/chat", json={
            "message": f"Performance test message {i}",
            "session_id": session_id
        })
        
        if response.status_code != 200:
            print(f"❌ Performance test failed at message {i}")
            return False
    
    end_time = time.time()
    total_time = end_time - start_time
    
    print(f"✅ Sent 10 messages in {total_time:.2f} seconds")
    print(f"📊 Average response time: {total_time/10:.2f} seconds per message")
    
    return total_time < 30  # Should complete within 30 seconds

def run_integration_test():
    """Run integration tests"""
    print("\n🔗 Running Integration Tests...")
    
    # Test full workflow
    session_id = f"integration_test_{int(time.time())}"
    
    # 1. Start conversation
    response = requests.post("http://localhost:8000/chat", json={
        "message": "I need help with my account",
        "session_id": session_id
    })
    
    if response.status_code != 200:
        print("❌ Failed to start conversation")
        return False
    
    # 2. Check conversation history
    response = requests.get(f"http://localhost:8000/conversations/{session_id}")
    if response.status_code != 200 or len(response.json()) == 0:
        print("❌ Failed to retrieve conversation history")
        return False
    
    # 3. Check statistics
    response = requests.get("http://localhost:8000/stats")
    if response.status_code != 200:
        print("❌ Failed to retrieve statistics")
        return False
    
    # 4. Test FAQ management
    test_faq = {
        "question": "Integration test question",
        "answer": "Integration test answer",
        "category": "Test",
        "keywords": ["integration", "test"]
    }
    
    response = requests.post("http://localhost:8000/faqs", json=test_faq)
    if response.status_code != 200:
        print("❌ Failed to add FAQ")
        return False
    
    print("✅ All integration tests passed")
    return True

if __name__ == "__main__":
    print("🧪 AI Customer Support Bot Test Suite")
    print("=" * 50)
    
    # Check if server is running
    try:
        response = requests.get("http://localhost:8000/stats", timeout=5)
        if response.status_code != 200:
            print("❌ Server is not responding correctly")
            exit(1)
    except requests.exceptions.ConnectionError:
        print("❌ Server is not running. Please start the server first.")
        print("Run: python start.py")
        exit(1)
    
    # Run unit tests
    print("\n📋 Running Unit Tests...")
    unittest.main(argv=[''], exit=False, verbosity=2)
    
    # Run performance tests
    perf_result = run_performance_test()
    
    # Run integration tests
    integration_result = run_integration_test()
    
    # Summary
    print("\n📊 Test Summary:")
    print(f"Performance Test: {'✅ PASS' if perf_result else '❌ FAIL'}")
    print(f"Integration Test: {'✅ PASS' if integration_result else '❌ FAIL'}")
    
    if perf_result and integration_result:
        print("\n🎉 All tests completed successfully!")
    else:
        print("\n⚠️  Some tests failed. Please check the issues above.")
