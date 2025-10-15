from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from sqlalchemy import create_engine, Column, Integer, String, DateTime, Text, Boolean
from sqlalchemy.orm import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from pydantic import BaseModel
from datetime import datetime
from typing import List, Optional
import uuid
import random
import os
import json
from dotenv import load_dotenv
import google.generativeai as genai

# Load environment variables
load_dotenv()

# Read GEMINI API key (optional). If not provided, run in mock mode.
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
GEMINI_ENABLED = bool(GEMINI_API_KEY)

# Initialize FastAPI app
app = FastAPI(title="AI Customer Support Bot", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Database setup
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./customer_support.db")
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Google Gemini setup only if an API key is provided
if GEMINI_ENABLED:
    genai.configure(api_key=GEMINI_API_KEY)
else:
    print("No GEMINI_API_KEY found — running in mock mode.")


class Case(Base):
    __tablename__ = "cases"
    
    id = Column(Integer, primary_key=True, index=True)
    case_number = Column(String, unique=True, index=True)
    session_id = Column(String, index=True)
    issue_description = Column(Text)
    status = Column(String, default="open")  # open, resolved, closed
    created_at = Column(DateTime, default=datetime.utcnow)
    resolved_at = Column(DateTime, nullable=True)

class DiagnosticSession(Base):
    __tablename__ = "diagnostic_sessions"
    
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String, index=True)
    diagnostic_type = Column(String)  # billing, technical, account, etc.
    current_step = Column(Integer, default=0)
    responses = Column(Text)  # JSON string of user responses
    completed = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)

class Conversation(Base):
    __tablename__ = "conversations"
    
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String, index=True)
    user_message = Column(Text)
    bot_response = Column(Text)
    timestamp = Column(DateTime, default=datetime.utcnow)
    escalated = Column(Boolean, default=False)
    escalation_reason = Column(String, nullable=True)

class FAQ(Base):
    __tablename__ = "faqs"
    
    id = Column(Integer, primary_key=True, index=True)
    question = Column(String, index=True)
    answer = Column(Text)
    category = Column(String)
    keywords = Column(String)  # JSON string of keywords

# Create tables
Base.metadata.create_all(bind=engine)

# Pydantic models
class ChatMessage(BaseModel):
    message: str
    session_id: str

class ChatResponse(BaseModel):
    response: str
    escalated: bool
    escalation_reason: Optional[str] = None
    session_id: str
    case_number: Optional[str] = None
    quick_replies: Optional[List[dict]] = None

class FAQItem(BaseModel):
    question: str
    answer: str
    category: str
    keywords: List[str]

# Database dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Initialize FAQ data
def initialize_faqs():
    db = SessionLocal()
    try:
        # Check if FAQs already exist
        if db.query(FAQ).count() > 0:
            return
        
        sample_faqs = [
            {
                "question": "How do I reset my password?",
                "answer": "To reset your password, go to the login page and click 'Forgot Password'. Enter your email address and follow the instructions sent to your email.",
                "category": "Account",
                "keywords": ["password", "reset", "forgot", "login", "account"]
            },
            {
                "question": "What are your business hours?",
                "answer": "Our customer support is available Monday through Friday from 9 AM to 6 PM EST. For urgent issues outside these hours, please email us.",
                "category": "Support",
                "keywords": ["hours", "business", "support", "time", "schedule"]
            },
            {
                "question": "How do I cancel my subscription?",
                "answer": "You can cancel your subscription by going to your account settings, selecting 'Subscription', and clicking 'Cancel Subscription'. You'll continue to have access until the end of your billing period.",
                "category": "Billing",
                "keywords": ["cancel", "subscription", "billing", "account", "settings"]
            },
            {
                "question": "How do I contact technical support?",
                "answer": "For technical support, you can email us at tech@company.com or call our support line at 1-800-SUPPORT. Please include your account details and a description of the issue.",
                "category": "Support",
                "keywords": ["technical", "support", "contact", "help", "issue"]
            },
            {
                "question": "What payment methods do you accept?",
                "answer": "We accept all major credit cards (Visa, MasterCard, American Express), PayPal, and bank transfers. All payments are processed securely.",
                "category": "Billing",
                "keywords": ["payment", "credit", "card", "paypal", "billing"]
            }
        ]
        
        for faq_data in sample_faqs:
            faq = FAQ(
                question=faq_data["question"],
                answer=faq_data["answer"],
                category=faq_data["category"],
                keywords=json.dumps(faq_data["keywords"])
            )
            db.add(faq)
        
        db.commit()
    finally:
        db.close()

# Initialize FAQs on startup
initialize_faqs()

# AI Response Generation
class AISupportBot:
    def __init__(self, gemini_enabled: bool = True):
        # gemini_enabled is determined by presence of GEMINI_API_KEY in env
        if gemini_enabled:
            try:
                self.model = genai.GenerativeModel('gemini-2.5-flash')
                self.use_gemini = True
                print("Gemini API initialized successfully")
            except Exception as e:
                print(f"Gemini API failed to initialize: {e}")
                print("Using mock responses for demonstration")
                self.use_gemini = False
                self.mock_responses = {
                "password": "To reset your password, go to the login page and click 'Forgot Password'. Enter your email address and follow the instructions sent to your email.",
                "hours": "Our customer support is available Monday through Friday from 9 AM to 6 PM EST. For urgent issues outside these hours, please email us.",
                "cancel": "You can cancel your subscription by going to your account settings, selecting 'Subscription', and clicking 'Cancel Subscription'.",
                "payment": "We accept all major credit cards (Visa, MasterCard, American Express), PayPal, and bank transfers.",
                "support": "For technical support, you can email us at tech@company.com or call our support line at 1-800-SUPPORT.",
                "default": "I'm here to help! Please tell me more about your specific issue so I can provide the best assistance."
            }
        else:
            # Explicitly start in mock mode when no API key is provided
            self.use_gemini = False
            print("Starting AISupportBot in mock mode (no Gemini key provided)")
            self.mock_responses = {
                "password": "To reset your password, go to the login page and click 'Forgot Password'. Enter your email address and follow the instructions sent to your email.",
                "hours": "Our customer support is available Monday through Friday from 9 AM to 6 PM EST. For urgent issues outside these hours, please email us.",
                "cancel": "You can cancel your subscription by going to your account settings, selecting 'Subscription', and clicking 'Cancel Subscription'.",
                "payment": "We accept all major credit cards (Visa, MasterCard, American Express), PayPal, and bank transfers.",
                "support": "For technical support, you can email us at tech@company.com or call our support line at 1-800-SUPPORT.",
                "default": "I'm here to help! Please tell me more about your specific issue so I can provide the best assistance."
            }
        
        # Diagnostic flows for different issue types
        self.diagnostic_flows = {
            "billing": [
                {
                    "question": "I understand you're concerned about your recent bill. Let me help you look into this. First, let's check a couple of common things.",
                    "follow_up": "Have you recently made any international calls or used data roaming?",
                    "options": ["Yes", "No"]
                },
                {
                    "question": "Did you purchase any new devices or accessories on your account?",
                    "options": ["Yes", "No"]
                },
                {
                    "question": "Have you added any new services or changed your plan recently?",
                    "options": ["Yes", "No"]
                }
            ],
            "technical": [
                {
                    "question": "I can help troubleshoot this issue. Let's start with some basic checks.",
                    "follow_up": "When did you first notice this problem?",
                    "options": ["Today", "This week", "This month", "Longer ago"]
                },
                {
                    "question": "Have you tried restarting your device?",
                    "options": ["Yes", "No"]
                },
                {
                    "question": "Are you experiencing this issue on all devices or just one?",
                    "options": ["All devices", "Just one device", "Not sure"]
                }
            ]
        }
    
    def generate_case_number(self):
        """Generate a unique case number"""
        return f"CAS-{random.randint(10000, 99999)}"
    
    def detect_issue_type(self, message: str) -> str:
        """Detect the type of issue from user message"""
        message_lower = message.lower()
        
        billing_keywords = ["bill", "billing", "charge", "payment", "cost", "price", "expensive", "higher"]
        technical_keywords = ["not working", "broken", "error", "issue", "problem", "slow", "crash"]
        account_keywords = ["password", "login", "account", "profile", "settings"]
        
        if any(keyword in message_lower for keyword in billing_keywords):
            return "billing"
        elif any(keyword in message_lower for keyword in technical_keywords):
            return "technical"
        elif any(keyword in message_lower for keyword in account_keywords):
            return "account"
        else:
            return "general"
    
    def should_start_diagnostic(self, message: str, issue_type: str) -> bool:
        """Determine if we should start a diagnostic flow"""
        escalation_keywords = ["manager", "supervisor", "urgent", "emergency", "complaint", "legal"]
        
        # Don't start diagnostics for urgent/manager requests
        if any(keyword in message.lower() for keyword in escalation_keywords):
            return False
        
        # Start diagnostics for billing and technical issues
        return issue_type in ["billing", "technical"]
    
    def get_diagnostic_response(self, session_id: str, db: Session, issue_type: str, user_message: str = None) -> dict:
        """Get diagnostic response based on current step"""
        diagnostic = db.query(DiagnosticSession).filter(
            DiagnosticSession.session_id == session_id,
            DiagnosticSession.diagnostic_type == issue_type,
            DiagnosticSession.completed == False
        ).first()
        
        if not diagnostic:
            # Start new diagnostic
            diagnostic = DiagnosticSession(
                session_id=session_id,
                diagnostic_type=issue_type,
                current_step=0,
                responses="{}"
            )
            db.add(diagnostic)
            db.commit()
        
        flow = self.diagnostic_flows.get(issue_type, [])
        current_step = diagnostic.current_step
        
        if current_step >= len(flow):
            # Diagnostic complete, escalate
            case_number = self.generate_case_number()
            
            # Create case record
            case = Case(
                case_number=case_number,
                session_id=session_id,
                issue_description=f"{issue_type.title()} issue - diagnostic completed",
                status="open"
            )
            db.add(case)
            
            # Mark diagnostic as completed
            diagnostic.completed = True
            db.commit()
            
            return {
                "response": f"Thanks for answering those questions. Since the common causes don't apply, the best way to resolve this is to have our {issue_type} specialists take a look. I am escalating this to our human support team for you.\n\nI am creating a case for you now. **Your case number is {case_number}**. Please mention this number when you call **1-800-SUPPORT** to help them pull up your information quickly.",
                "escalated": True,
                "escalation_reason": "Diagnostic completed - requires human intervention",
                "case_number": case_number,
                "quick_replies": [
                    {"text": "Call 1-800-SUPPORT", "action": "call", "phone": "1-800-SUPPORT"},
                    {"text": "Email Support", "action": "email", "email": "support@company.com"}
                ]
            }
        
        step_data = flow[current_step]
        
        if user_message and current_step > 0:
            # Process user response
            responses = json.loads(diagnostic.responses) if diagnostic.responses else {}
            responses[f"step_{current_step - 1}"] = user_message
            diagnostic.responses = json.dumps(responses)
            diagnostic.current_step += 1
            db.commit()
            
            # Get next step
            if diagnostic.current_step < len(flow):
                next_step = flow[diagnostic.current_step]
                return {
                    "response": next_step["question"],
                    "escalated": False,
                    "escalation_reason": None,
                    "quick_replies": [{"text": option, "action": "diagnostic"} for option in next_step.get("options", [])]
                }
        
        # Return first step
        return {
            "response": step_data["question"],
            "escalated": False,
            "escalation_reason": None,
            "quick_replies": [{"text": option, "action": "diagnostic"} for option in step_data.get("options", [])]
        }
    
    def generate_response(self, user_message: str, conversation_history: List[dict], faqs: List[dict], session_id: str = None, db: Session = None) -> dict:
        """Generate AI response with enhanced diagnostic capabilities"""
        
        # Detect issue type
        issue_type = self.detect_issue_type(user_message)
        
        # Check if we should start or continue a diagnostic
        if session_id and db and self.should_start_diagnostic(user_message, issue_type):
            return self.get_diagnostic_response(session_id, db, issue_type, user_message)
        
        # Use Gemini or mock responses for regular FAQ questions
        if self.use_gemini:
            return self._generate_gemini_response(user_message, conversation_history, faqs)
        else:
            return self._generate_mock_response(user_message, conversation_history, faqs)
    
    def _generate_gemini_response(self, user_message: str, conversation_history: List[dict], faqs: List[dict]) -> dict:
        """Generate response using Gemini API"""
        # Build context from FAQs
        faq_context = "\n".join([f"Q: {faq['question']}\nA: {faq['answer']}" for faq in faqs])
        
        # Build conversation history context
        history_context = ""
        if conversation_history:
            history_context = "\n".join([
                f"User: {msg['user_message']}\nBot: {msg['bot_response']}" 
                for msg in conversation_history[-5:]  # Last 5 messages for context
            ])
        
        system_prompt = f"""You are a helpful customer support bot. Use the following FAQ information to answer customer questions accurately and professionally.

FAQ Database:
{faq_context}

Previous conversation context:
{history_context}

Instructions:
1. Answer the customer's question based on the FAQ information provided
2. If the question matches an FAQ, provide the answer in a conversational, helpful tone
3. If the question is not covered in the FAQs but you can provide a reasonable answer, do so
4. If you cannot answer the question adequately, escalate to human support
5. Always be polite, professional, and helpful
6. Keep responses concise but informative
7. IMPORTANT: Respond with ONLY a natural, conversational message. Do NOT include JSON formatting or technical details.

For escalation scenarios, provide a natural message like: "I understand this is important to you. Let me connect you with one of our human support agents who can provide specialized assistance. Please hold on for a moment while I transfer you."

Current user message: {user_message}

Provide your response as a natural, conversational message only:"""

        try:
            response = self.model.generate_content(system_prompt)
            response_text = response.text
            
            # Clean up the response text
            response_text = response_text.strip()
            
            # Detect escalation keywords in the response
            escalation_keywords = [
                "connect you with", "human support", "transfer you", "escalate", 
                "agent", "specialist", "manager", "supervisor"
            ]
            
            escalated = any(keyword in response_text.lower() for keyword in escalation_keywords)
            
            return {
                "response": response_text,
                "escalated": escalated,
                "escalation_reason": "Request requires human intervention" if escalated else None
            }
                
        except Exception as e:
            # If the error indicates an invalid API key, switch to mock mode to avoid
            # surfacing raw API errors to end users and provide a graceful fallback.
            err_str = str(e)
            if "API key not valid" in err_str or "API_KEY_INVALID" in err_str or "api key" in err_str.lower():
                self.use_gemini = False
                # Log the event server-side and return a friendly mock response
                print(f"Gemini API key invalid or rejected: {err_str}. Falling back to mock responses.")
                return self._generate_mock_response(user_message, conversation_history, faqs)

            return {
                "response": "I apologize, but I'm experiencing technical difficulties. Please try again or contact our support team.",
                "escalated": True,
                "escalation_reason": f"AI service error: {str(e)}"
            }
    
    def _generate_mock_response(self, user_message: str, conversation_history: List[dict], faqs: List[dict]) -> dict:
        """Generate mock response for demonstration"""
        message_lower = user_message.lower()
        
        # Check for escalation triggers
        escalation_triggers = ["manager", "supervisor", "urgent", "emergency", "complaint", "legal"]
        escalated = any(trigger in message_lower for trigger in escalation_triggers)
        
        if escalated:
            return {
                "response": "I understand this is an important matter. Let me connect you with our human support team who can provide specialized assistance.",
                "escalated": True,
                "escalation_reason": "Request requires human intervention"
            }
        
        # Match with FAQ content
        if any(word in message_lower for word in ["password", "reset", "forgot", "login"]):
            response_text = self.mock_responses["password"]
        elif any(word in message_lower for word in ["hours", "time", "open", "available"]):
            response_text = self.mock_responses["hours"]
        elif any(word in message_lower for word in ["cancel", "subscription", "billing"]):
            response_text = self.mock_responses["cancel"]
        elif any(word in message_lower for word in ["payment", "pay", "credit", "card"]):
            response_text = self.mock_responses["payment"]
        elif any(word in message_lower for word in ["support", "technical", "help", "issue"]):
            response_text = self.mock_responses["support"]
        else:
            response_text = self.mock_responses["default"]
        
        return {
            "response": response_text,
            "escalated": False,
            "escalation_reason": None
        }

# Initialize AI bot
ai_bot = AISupportBot(gemini_enabled=GEMINI_ENABLED)

# API Endpoints
@app.get("/")
async def root():
    """Serve the chat interface"""
    try:
        with open("static/index.html", "r", encoding="utf-8") as f:
            content = f.read()
        return HTMLResponse(content=content)
    except FileNotFoundError:
        return HTMLResponse(content="<h1>Chat interface not found. Please check static/index.html</h1>")

@app.post("/chat", response_model=ChatResponse)
async def chat(message: ChatMessage, db: Session = Depends(get_db)):
    """Handle chat messages"""
    
    # Get conversation history for context
    conversation_history = db.query(Conversation).filter(
        Conversation.session_id == message.session_id
    ).order_by(Conversation.timestamp.desc()).limit(10).all()
    
    # Convert to dict format for AI
    history_dicts = [
        {
            "user_message": conv.user_message,
            "bot_response": conv.bot_response
        }
        for conv in conversation_history
    ]
    
    # Get relevant FAQs
    faqs = db.query(FAQ).all()
    faq_dicts = [
        {
            "question": faq.question,
            "answer": faq.answer,
            "category": faq.category,
            "keywords": json.loads(faq.keywords) if faq.keywords else []
        }
        for faq in faqs
    ]
    
    # Generate AI response
    ai_response = ai_bot.generate_response(
        message.message, 
        history_dicts, 
        faq_dicts,
        session_id=message.session_id,
        db=db
    )
    
    # Save conversation to database
    conversation = Conversation(
        session_id=message.session_id,
        user_message=message.message,
        bot_response=ai_response["response"],
        escalated=ai_response["escalated"],
        escalation_reason=ai_response["escalation_reason"]
    )
    db.add(conversation)
    db.commit()
    
    return ChatResponse(
        response=ai_response["response"],
        escalated=ai_response["escalated"],
        escalation_reason=ai_response["escalation_reason"],
        session_id=message.session_id,
        case_number=ai_response.get("case_number"),
        quick_replies=ai_response.get("quick_replies")
    )

@app.get("/conversations/{session_id}")
async def get_conversation_history(session_id: str, db: Session = Depends(get_db)):
    """Get conversation history for a session"""
    conversations = db.query(Conversation).filter(
        Conversation.session_id == session_id
    ).order_by(Conversation.timestamp.asc()).all()
    
    return [
        {
            "id": conv.id,
            "user_message": conv.user_message,
            "bot_response": conv.bot_response,
            "timestamp": conv.timestamp,
            "escalated": conv.escalated,
            "escalation_reason": conv.escalation_reason
        }
        for conv in conversations
    ]

@app.get("/faqs")
async def get_faqs(db: Session = Depends(get_db)):
    """Get all FAQs"""
    faqs = db.query(FAQ).all()
    return [
        {
            "id": faq.id,
            "question": faq.question,
            "answer": faq.answer,
            "category": faq.category,
            "keywords": json.loads(faq.keywords) if faq.keywords else []
        }
        for faq in faqs
    ]

@app.post("/faqs")
async def add_faq(faq: FAQItem, db: Session = Depends(get_db)):
    """Add a new FAQ"""
    new_faq = FAQ(
        question=faq.question,
        answer=faq.answer,
        category=faq.category,
        keywords=json.dumps(faq.keywords)
    )
    db.add(new_faq)
    db.commit()
    db.refresh(new_faq)
    
    return {
        "id": new_faq.id,
        "question": new_faq.question,
        "answer": new_faq.answer,
        "category": new_faq.category,
        "keywords": faq.keywords
    }

@app.get("/stats")
async def get_stats(db: Session = Depends(get_db)):
    """Get support bot statistics"""
    total_conversations = db.query(Conversation).count()
    escalated_conversations = db.query(Conversation).filter(Conversation.escalated == True).count()
    total_faqs = db.query(FAQ).count()
    
    return {
        "total_conversations": total_conversations,
        "escalated_conversations": escalated_conversations,
        "escalation_rate": escalated_conversations / total_conversations if total_conversations > 0 else 0,
        "total_faqs": total_faqs
    }

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
