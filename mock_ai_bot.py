#!/usr/bin/env python3
"""
Mock AI Support Bot for demonstration when Gemini API key is not available
"""

import json
import random
from typing import List, Dict

class MockAISupportBot:
    """Mock AI bot that simulates responses for demonstration purposes"""
    
    def __init__(self):
        self.mock_responses = {
            "password": [
                "To reset your password, go to the login page and click 'Forgot Password'. Enter your email address and follow the instructions sent to your email.",
                "You can reset your password by visiting our login page and selecting the 'Forgot Password' option. We'll send reset instructions to your registered email."
            ],
            "hours": [
                "Our customer support is available Monday through Friday from 9 AM to 6 PM EST. For urgent issues outside these hours, please email us.",
                "We're open Monday to Friday, 9 AM to 6 PM Eastern Time. Outside these hours, you can email us and we'll respond as soon as possible."
            ],
            "cancel": [
                "You can cancel your subscription by going to your account settings, selecting 'Subscription', and clicking 'Cancel Subscription'. You'll continue to have access until the end of your billing period.",
                "To cancel your subscription, navigate to Account Settings > Subscription and click 'Cancel Subscription'. Your access will continue until the current billing period ends."
            ],
            "payment": [
                "We accept all major credit cards (Visa, MasterCard, American Express), PayPal, and bank transfers. All payments are processed securely.",
                "You can pay with Visa, MasterCard, American Express, PayPal, or bank transfer. All transactions are secure and encrypted."
            ],
            "support": [
                "For technical support, you can email us at tech@company.com or call our support line at 1-800-SUPPORT. Please include your account details and a description of the issue.",
                "Contact our technical support team at tech@company.com or call 1-800-SUPPORT. Make sure to provide your account information and describe the issue clearly."
            ],
            "default": [
                "I understand you need help. Let me assist you with that. Could you provide more details about your specific issue?",
                "I'm here to help! Please tell me more about what you're experiencing so I can provide the best assistance.",
                "Thank you for reaching out. I'd be happy to help you resolve this issue. Can you give me more information?"
            ]
        }
        
        self.escalation_triggers = [
            "manager", "supervisor", "urgent", "emergency", "complaint", "legal", "lawsuit", "attorney"
        ]
    
    def generate_response(self, user_message: str, conversation_history: List[dict], faqs: List[dict]) -> dict:
        """Generate mock AI response"""
        
        message_lower = user_message.lower()
        
        # Check for escalation triggers
        escalated = any(trigger in message_lower for trigger in self.escalation_triggers)
        
        if escalated:
            return {
                "response": "I understand this is an important matter. Let me connect you with our human support team who can provide specialized assistance.",
                "escalated": True,
                "escalation_reason": "Request requires human intervention"
            }
        
        # Try to match with FAQ content
        response_text = self._get_mock_response(message_lower)
        
        return {
            "response": response_text,
            "escalated": False,
            "escalation_reason": None
        }
    
    def _get_mock_response(self, message: str) -> str:
        """Get appropriate mock response based on message content"""
        
        if any(word in message for word in ["password", "reset", "forgot", "login"]):
            return random.choice(self.mock_responses["password"])
        elif any(word in message for word in ["hours", "time", "open", "available"]):
            return random.choice(self.mock_responses["hours"])
        elif any(word in message for word in ["cancel", "subscription", "billing"]):
            return random.choice(self.mock_responses["cancel"])
        elif any(word in message for word in ["payment", "pay", "credit", "card"]):
            return random.choice(self.mock_responses["payment"])
        elif any(word in message for word in ["support", "technical", "help", "issue"]):
            return random.choice(self.mock_responses["support"])
        else:
            return random.choice(self.mock_responses["default"])

# Test the mock bot
if __name__ == "__main__":
    bot = MockAISupportBot()
    
    test_messages = [
        "How do I reset my password?",
        "What are your business hours?",
        "I need to speak to a manager",
        "How do I cancel my subscription?",
        "What payment methods do you accept?"
    ]
    
    print("Mock AI Support Bot Test")
    print("=" * 40)
    
    for message in test_messages:
        print(f"\nUser: {message}")
        response = bot.generate_response(message, [], [])
        print(f"Bot: {response['response']}")
        if response['escalated']:
            print(f"Escalated: {response['escalation_reason']}")

