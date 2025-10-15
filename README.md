# AI Customer Support Bot

A sophisticated AI-powered customer support system that simulates customer support interactions using Large Language Models (LLMs) for FAQ responses and escalation scenarios.

## 🚀 Features

- **AI-Powered Responses**: Uses Google Gemini Pro for intelligent customer support
- **Contextual Memory**: Retains conversation history for better context understanding
- **FAQ Integration**: Built-in FAQ database with intelligent matching
- **Escalation System**: Automatically escalates complex queries to human support
- **Session Management**: Tracks conversations and maintains session state
- **Modern UI**: Beautiful, responsive chat interface
- **REST API**: Complete backend API for integration
- **Real-time Chat**: Interactive chat experience with typing indicators

## 🏗️ Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Frontend      │    │   Backend API   │    │   Database      │
│   (HTML/CSS/JS) │◄──►│   (FastAPI)     │◄──►│   (SQLite)      │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                              │
                              ▼
                       ┌─────────────────┐
                       │   Google Gemini │
                       │   (Gemini Pro)  │
                       └─────────────────┘
```

## 📋 Prerequisites

- Python 3.8+
- Google Gemini API Key
- pip (Python package manager)

## 🛠️ Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd ai-customer-support-bot
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables**
   ```bash
   cp env_example.txt .env
   ```
   
   Edit `.env` and add your Gemini API key:
   ```
   GEMINI_API_KEY=your_gemini_api_key_here
   DATABASE_URL=sqlite:///./customer_support.db
   DEBUG=True
   ```

4. **Run the application**
   ```bash
   python main.py
   ```

5. **Access the application**
   Open your browser and go to `http://localhost:8000`

## 🔧 API Endpoints

### Chat Endpoints

- **POST `/chat`** - Send a message to the AI bot
  ```json
  {
    "message": "How do I reset my password?",
    "session_id": "session_123"
  }
  ```

- **GET `/conversations/{session_id}`** - Get conversation history

### FAQ Management

- **GET `/faqs`** - Get all FAQs
- **POST `/faqs`** - Add a new FAQ
  ```json
  {
    "question": "What are your business hours?",
    "answer": "We're open 9 AM to 6 PM EST, Monday through Friday.",
    "category": "Support",
    "keywords": ["hours", "business", "time"]
  }
  ```

### Statistics

- **GET `/stats`** - Get support bot statistics

## 🤖 AI Prompts and Configuration

### System Prompt Structure

The AI bot uses a sophisticated prompt system that includes:

1. **FAQ Context**: Pre-loaded FAQ database for accurate responses
2. **Conversation History**: Last 5 messages for context
3. **Escalation Logic**: Intelligent decision-making for when to escalate

### Core Prompt Template

```
You are a helpful customer support bot. Use the following FAQ information to answer customer questions accurately and professionally.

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

Respond with a JSON object containing:
- "response": Your answer to the customer
- "escalated": true/false - whether this should be escalated to human support
- "escalation_reason": reason for escalation (if escalated)
```

### Escalation Triggers

The system escalates conversations when:
- The AI cannot provide a satisfactory answer
- Technical issues are encountered
- Complex billing or account issues arise
- The user explicitly requests human support

## 📊 Database Schema

### Conversations Table
```sql
CREATE TABLE conversations (
    id INTEGER PRIMARY KEY,
    session_id VARCHAR,
    user_message TEXT,
    bot_response TEXT,
    timestamp DATETIME,
    escalated BOOLEAN,
    escalation_reason VARCHAR
);
```

### FAQs Table
```sql
CREATE TABLE faqs (
    id INTEGER PRIMARY KEY,
    question VARCHAR,
    answer TEXT,
    category VARCHAR,
    keywords VARCHAR  -- JSON string
);
```

## 🎯 Usage Examples

### Basic Chat Interaction
```python
import requests

# Send a message
response = requests.post('http://localhost:8000/chat', json={
    'message': 'How do I reset my password?',
    'session_id': 'session_123'
})

print(response.json())
# Output: {
#   "response": "To reset your password, go to the login page...",
#   "escalated": false,
#   "escalation_reason": null,
#   "session_id": "session_123"
# }
```

### Adding Custom FAQs
```python
# Add a new FAQ
faq_data = {
    'question': 'How do I update my billing information?',
    'answer': 'You can update your billing information in your account settings under the Billing section.',
    'category': 'Billing',
    'keywords': ['billing', 'payment', 'update', 'account']
}

response = requests.post('http://localhost:8000/faqs', json=faq_data)
```

## 🔍 Testing Scenarios

### Test Cases for Demo

1. **FAQ Matching**
   - "How do I reset my password?"
   - "What are your business hours?"
   - "How do I cancel my subscription?"

2. **Context Retention**
   - Ask about password reset
   - Follow up with "What if I don't receive the email?"

3. **Escalation Scenarios**
   - "I need to speak to a manager"
   - "This is urgent and I need immediate help"
   - Complex technical issues not in FAQ

4. **Edge Cases**
   - Empty messages
   - Very long messages
   - Non-English queries

## 📈 Performance Metrics

The system tracks:
- Total conversations
- Escalation rate
- Response accuracy
- Session duration
- FAQ coverage

## 🚀 Deployment

### Local Development
```bash
python main.py
```

### Production Deployment
```bash
# Using Gunicorn
gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker

# Using Docker (create Dockerfile)
docker build -t ai-support-bot .
docker run -p 8000:8000 ai-support-bot
```

## 🔒 Security Considerations

- API keys are stored in environment variables
- Input validation on all endpoints
- SQL injection protection via SQLAlchemy ORM
- CORS configuration for frontend access
- Rate limiting (recommended for production)

## 🛠️ Customization

### Adding New FAQ Categories
1. Update the FAQ initialization in `main.py`
2. Add category-specific keywords
3. Test with category-specific queries

### Modifying AI Behavior
1. Update the system prompt in `AISupportBot.generate_response()`
2. Adjust escalation logic
3. Modify conversation history length

### UI Customization
1. Edit `static/index.html` for layout changes
2. Modify CSS for styling
3. Add new quick actions or features

## 📝 Demo Script

### Demo Flow
1. **Introduction** (30 seconds)
   - Show the modern chat interface
   - Explain the AI-powered support system

2. **FAQ Testing** (2 minutes)
   - Test password reset question
   - Show contextual follow-up
   - Demonstrate business hours query

3. **Escalation Demo** (1 minute)
   - Show escalation scenario
   - Explain escalation reasons
   - Display escalation notice

4. **Session Management** (1 minute)
   - Show conversation history
   - Demonstrate session persistence
   - Display statistics

5. **Technical Overview** (1 minute)
   - Show API endpoints
   - Explain database structure
   - Highlight AI integration

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For issues and questions:
- Create an issue in the repository
- Check the FAQ section
- Review the API documentation

## 🔮 Future Enhancements

- [ ] Multi-language support
- [ ] Voice chat integration
- [ ] Advanced analytics dashboard
- [ ] Integration with external CRM systems
- [ ] Machine learning for FAQ optimization
- [ ] Real-time collaboration features
- [ ] Mobile app development

---

**Built with ❤️ using FastAPI, OpenAI GPT-3.5, and modern web technologies**
