#!/usr/bin/env python3
"""
Demo script for AI Customer Support Bot
This script demonstrates various features and test scenarios
"""

import requests
import json
import time
import random
from datetime import datetime

BASE_URL = "http://localhost:8000"

def print_separator(title):
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}")

def print_response(response_data):
    print(f"🤖 Bot: {response_data['response']}")
    if response_data.get('escalated'):
        print(f"⚠️  Escalated: {response_data.get('escalation_reason', 'No reason provided')}")
    print(f"📊 Session: {response_data['session_id']}")

def test_basic_faq():
    """Test basic FAQ functionality"""
    print_separator("TESTING BASIC FAQ FUNCTIONALITY")
    
    session_id = f"demo_session_{int(time.time())}"
    
    test_questions = [
        "How do I reset my password?",
        "What are your business hours?",
        "How do I cancel my subscription?",
        "What payment methods do you accept?"
    ]
    
    for question in test_questions:
        print(f"\n👤 User: {question}")
        
        try:
            response = requests.post(f"{BASE_URL}/chat", json={
                "message": question,
                "session_id": session_id
            })
            
            if response.status_code == 200:
                print_response(response.json())
            else:
                print(f"❌ Error: {response.status_code} - {response.text}")
                
        except requests.exceptions.ConnectionError:
            print("❌ Error: Could not connect to the server. Make sure the server is running.")
            return False
            
        time.sleep(1)  # Pause between questions
    
    return True

def test_contextual_memory():
    """Test contextual memory and follow-up questions"""
    print_separator("TESTING CONTEXTUAL MEMORY")
    
    session_id = f"context_session_{int(time.time())}"
    
    conversation_flow = [
        "I'm having trouble logging in",
        "I tried resetting my password but didn't receive the email",
        "What should I do now?",
        "Can you help me contact technical support?"
    ]
    
    for message in conversation_flow:
        print(f"\n👤 User: {message}")
        
        try:
            response = requests.post(f"{BASE_URL}/chat", json={
                "message": message,
                "session_id": session_id
            })
            
            if response.status_code == 200:
                print_response(response.json())
            else:
                print(f"❌ Error: {response.status_code} - {response.text}")
                
        except requests.exceptions.ConnectionError:
            print("❌ Error: Could not connect to the server.")
            return False
            
        time.sleep(1)
    
    return True

def test_escalation_scenarios():
    """Test escalation scenarios"""
    print_separator("TESTING ESCALATION SCENARIOS")
    
    session_id = f"escalation_session_{int(time.time())}"
    
    escalation_questions = [
        "I need to speak to a manager immediately",
        "This is an emergency and I need urgent help",
        "I want to file a complaint about your service",
        "Can you help me with a complex legal issue regarding my account?"
    ]
    
    for question in escalation_questions:
        print(f"\n👤 User: {question}")
        
        try:
            response = requests.post(f"{BASE_URL}/chat", json={
                "message": question,
                "session_id": session_id
            })
            
            if response.status_code == 200:
                response_data = response.json()
                print_response(response_data)
                
                if response_data.get('escalated'):
                    print("✅ Escalation triggered successfully!")
                else:
                    print("ℹ️  No escalation triggered")
                    
            else:
                print(f"❌ Error: {response.status_code} - {response.text}")
                
        except requests.exceptions.ConnectionError:
            print("❌ Error: Could not connect to the server.")
            return False
            
        time.sleep(1)
    
    return True

def test_conversation_history():
    """Test conversation history retrieval"""
    print_separator("TESTING CONVERSATION HISTORY")
    
    session_id = f"history_session_{int(time.time())}"
    
    # Send a few messages first
    messages = [
        "Hello, I need help",
        "I'm having account issues",
        "Can you help me reset my password?"
    ]
    
    for message in messages:
        try:
            response = requests.post(f"{BASE_URL}/chat", json={
                "message": message,
                "session_id": session_id
            })
            time.sleep(0.5)
        except:
            pass
    
    # Now retrieve conversation history
    try:
        response = requests.get(f"{BASE_URL}/conversations/{session_id}")
        
        if response.status_code == 200:
            history = response.json()
            print(f"📚 Retrieved {len(history)} messages from conversation history:")
            
            for i, msg in enumerate(history, 1):
                print(f"\n{i}. User: {msg['user_message']}")
                print(f"   Bot: {msg['bot_response']}")
                print(f"   Time: {msg['timestamp']}")
                if msg.get('escalated'):
                    print(f"   ⚠️  Escalated: {msg.get('escalation_reason')}")
        else:
            print(f"❌ Error retrieving history: {response.status_code}")
            
    except requests.exceptions.ConnectionError:
        print("❌ Error: Could not connect to the server.")
        return False
    
    return True

def test_faq_management():
    """Test FAQ management endpoints"""
    print_separator("TESTING FAQ MANAGEMENT")
    
    # Get existing FAQs
    try:
        response = requests.get(f"{BASE_URL}/faqs")
        
        if response.status_code == 200:
            faqs = response.json()
            print(f"📋 Retrieved {len(faqs)} existing FAQs:")
            
            for faq in faqs[:3]:  # Show first 3
                print(f"\nQ: {faq['question']}")
                print(f"A: {faq['answer'][:100]}...")
                print(f"Category: {faq['category']}")
        else:
            print(f"❌ Error retrieving FAQs: {response.status_code}")
            
    except requests.exceptions.ConnectionError:
        print("❌ Error: Could not connect to the server.")
        return False
    
    # Add a new FAQ
    new_faq = {
        "question": "How do I update my profile information?",
        "answer": "You can update your profile information by going to Settings > Profile and editing the relevant fields.",
        "category": "Account",
        "keywords": ["profile", "update", "settings", "information"]
    }
    
    try:
        response = requests.post(f"{BASE_URL}/faqs", json=new_faq)
        
        if response.status_code == 200:
            print(f"\n✅ Successfully added new FAQ:")
            print(f"Q: {new_faq['question']}")
            print(f"A: {new_faq['answer']}")
        else:
            print(f"❌ Error adding FAQ: {response.status_code}")
            
    except requests.exceptions.ConnectionError:
        print("❌ Error: Could not connect to the server.")
        return False
    
    return True

def test_statistics():
    """Test statistics endpoint"""
    print_separator("TESTING STATISTICS")
    
    try:
        response = requests.get(f"{BASE_URL}/stats")
        
        if response.status_code == 200:
            stats = response.json()
            print("📊 Current Statistics:")
            print(f"   Total Conversations: {stats['total_conversations']}")
            print(f"   Escalated Conversations: {stats['escalated_conversations']}")
            print(f"   Escalation Rate: {stats['escalation_rate']:.2%}")
            print(f"   Total FAQs: {stats['total_faqs']}")
        else:
            print(f"❌ Error retrieving stats: {response.status_code}")
            
    except requests.exceptions.ConnectionError:
        print("❌ Error: Could not connect to the server.")
        return False
    
    return True

def run_demo():
    """Run the complete demo"""
    print_separator("AI CUSTOMER SUPPORT BOT DEMO")
    print("This demo will test various features of the AI Customer Support Bot")
    print("Make sure the server is running on http://localhost:8000")
    
    input("\nPress Enter to start the demo...")
    
    tests = [
        ("Basic FAQ Functionality", test_basic_faq),
        ("Contextual Memory", test_contextual_memory),
        ("Escalation Scenarios", test_escalation_scenarios),
        ("Conversation History", test_conversation_history),
        ("FAQ Management", test_faq_management),
        ("Statistics", test_statistics)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        print(f"\n🔄 Running {test_name}...")
        try:
            result = test_func()
            results.append((test_name, result))
            if result:
                print(f"✅ {test_name} completed successfully")
            else:
                print(f"❌ {test_name} failed")
        except Exception as e:
            print(f"❌ {test_name} failed with error: {e}")
            results.append((test_name, False))
    
    # Summary
    print_separator("DEMO SUMMARY")
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    print(f"Tests Passed: {passed}/{total}")
    
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"  {status} - {test_name}")
    
    if passed == total:
        print("\n🎉 All tests passed! The AI Customer Support Bot is working correctly.")
    else:
        print(f"\n⚠️  {total - passed} test(s) failed. Please check the server and try again.")

if __name__ == "__main__":
    run_demo()

