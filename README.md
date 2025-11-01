# 💰 Finance Manager AI

An intelligent personal finance management system powered by AI (Gemini/Grok), with Google Sheets as your database and MongoDB for conversation history.

## 🌟 Features

### Core Capabilities
- **Natural Language Finance Management**: Just talk naturally - "I spent 500 on food today"
- **Dual AI Support**: Choose between Google Gemini or Grok
- **Google Sheets Integration**: All your financial data in a familiar spreadsheet
- **Persistent Chat History**: MongoDB stores all conversations with session management
- **Real-time Insights**: Live dashboard showing your financial health
- **Smart Categorization**: AI automatically categorizes your expenses
- **Goal Tracking**: Set and monitor financial goals
- **Budget Management**: Create budgets and track adherence

### What You Can Do
- 📤 **Log Expenses**: "Spent 200 on groceries at BigBazaar"
- 📥 **Log Income**: "Got salary of 50000"
- 💵 **Set Budgets**: "Set food budget to 10000 this month"
- 🎯 **Create Goals**: "Save 100000 for vacation by Dec 2025"
- 📊 **Get Insights**: "Show this month's summary"
- 💬 **Ask Questions**: "How much did I spend on food last month?"

## 🏗️ Architecture

```
┌─────────────────┐
│   Frontend      │  React-style vanilla JS
│   (HTML/CSS/JS) │  Modern, responsive UI
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   FastAPI       │  Python backend
│   Backend       │  Async operations
└────────┬────────┘
         │
    ┌────┴────┐
    │         │
    ▼         ▼
┌─────┐   ┌─────────┐   ┌──────────┐
│ AI  │   │ MongoDB │   │  Google  │
│     │   │         │   │  Sheets  │
├─────┤   ├─────────┤   ├──────────┤
│Gemini   │Sessions │   │Expenses  │
│  or │   │Convos   │   │Income    │
│Grok │   │         │   │Budgets   │
└─────┘   └─────────┘   │Goals     │
                        └──────────┘
```

## 📦 Installation

### Prerequisites
- Python 3.9+
- MongoDB Atlas account (free tier works)
- Google Cloud Project with Sheets API enabled
- Gemini API key OR Grok API key

### Step 1: Clone and Setup

```bash
# Clone the repository
git clone <your-repo-url>
cd finance-manager-ai

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Step 2: Google Sheets Setup

1. **Create Google Cloud Project**
   - Go to [Google Cloud Console](https://console.cloud.google.com)
   - Create a new project
   - Enable Google Sheets API

2. **Create Service Account**
   - Go to IAM & Admin > Service Accounts
   - Create a service account
   - Download JSON credentials
   - Save as `service-account.json` in project root

3. **Create Your Spreadsheet**
   - Create a new Google Sheet
   - Share it with your service account email (from the JSON file)
   - Copy the Spreadsheet ID from the URL

### Step 3: MongoDB Setup

1. **Create MongoDB Atlas Account**
   - Go to [MongoDB Atlas](https://www.mongodb.com/cloud/atlas)
   - Create a free cluster
   - Create a database user
   - Get your connection string

### Step 4: Get AI API Keys

**For Gemini:**
- Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
- Create an API key

**For Grok:**
- Go to [x.AI Console](https://console.x.ai)
- Create an API key

### Step 5: Configuration

```bash
# Copy example env file
cp .env.example .env

# Edit .env with your values
nano .env  # or use any text editor
```

**Required Environment Variables:**
```env
# Choose your AI provider
LLM_PROVIDER=gemini  # or grok

# AI Keys
GEMINI_API_KEY=your_gemini_key_here
GROK_API_KEY=your_grok_key_here

# Google Sheets
GOOGLE_SHEETS_SPREADSHEET_ID=your_spreadsheet_id
GOOGLE_APPLICATION_CREDENTIALS=./service-account.json

# MongoDB
MONGODB_URI=mongodb+srv://username:password@cluster.mongodb.net
MONGODB_DATABASE=finance_manager

# Security
SECRET_KEY=generate_a_random_secret_key_here
```

## 🚀 Running the Application

### Backend
```bash
# Make sure you're in virtual environment
python main.py

# Or with uvicorn for hot reload
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend
```bash
# Serve the frontend (simple HTTP server)
# Python 3:
cd frontend
python -m http.server 3000

# Or use any static file server
# The frontend will connect to http://localhost:8000/api
```

### Access the App
- Frontend: http://localhost:3000
- API Docs: http://localhost:8000/docs
- Health Check: http://localhost:8000/health

## 📊 Google Sheets Structure

The app auto-creates these sheets:

### Expenses Sheet
| Date | Time | Amount | Currency | Category | Subcategory | Description | Vendor | PaymentMethod | Tags | ReceiptURL | CreatedAt | UpdatedAt | Source |

### Income Sheet
| Date | Time | Amount | Currency | SourceName | Notes | Tags | CreatedAt | UpdatedAt | Source |

### Budgets Sheet
| Month | Category | BudgetAmount | Notes | CreatedAt | UpdatedAt |

### Goals Sheet
| GoalName | TargetAmount | TargetDate | CurrentProgress | Priority | Notes | Status | CreatedAt | UpdatedAt |

## 🎯 Usage Examples

### Natural Language Commands

**Logging Expenses:**
- "I spent 500 on groceries today"
- "Paid 2000 for electricity bill"
- "200 rupees on coffee at Starbucks yesterday"

**Logging Income:**
- "I got my salary of 50000"
- "Received freelance payment of 15000"
- "Got 500 as a gift"

**Setting Budgets:**
- "Set food budget to 10000 this month"
- "My entertainment budget should be 3000"

**Creating Goals:**
- "I want to save 100000 for a laptop by December 2025"
- "Create a goal to save 50000 for vacation by June"

**Getting Insights:**
- "Show me this month's summary"
- "How much did I spend on food?"
- "What's my current savings rate?"

## 🛠️ API Endpoints

### Chat
```
POST /api/chat
{
  "message": "I spent 500 on food",
  "session_id": "optional-session-id"
}
```

### Sessions
```
GET /api/sessions                     # List all sessions
GET /api/sessions/{id}/history        # Get conversation history
DELETE /api/sessions/{id}             # Delete session
```

### Insights
```
GET /api/insights?month=2025-11       # Get monthly insights
```

## 🔧 Customization

### Adding New Categories
Edit `models.py` > `Category` enum:
```python
class Category(str, Enum):
    CUSTOM_CATEGORY = "Custom Category"
    # Add more...
```

### Changing AI Behavior
Edit the system prompt in `ai_service.py` > `get_system_prompt()`

### Adding New Tools
1. Create tool function in `main.py`
2. Register in `register_ai_tools()`
3. Define tool schema

## 🐛 Troubleshooting

### "Service account not authorized"
- Make sure you shared the Google Sheet with your service account email
- Check that Sheets API is enabled in Google Cloud Console

### "MongoDB connection failed"
- Verify your MongoDB URI is correct
- Check that your IP is whitelisted in MongoDB Atlas
- Ensure database user has read/write permissions

### "AI provider error"
- Verify your API key is correct
- Check your API quota/billing
- Try switching providers (gemini ↔ grok)

### Sheet structure not created
- Check service account permissions
- Manually create the sheets with exact names: Expenses, Income, Budgets, Goals, Meta

## 📈 Future Enhancements

- [ ] Receipt image upload and OCR
- [ ] Multi-user support with authentication
- [ ] Recurring transaction management
- [ ] Export to PDF reports
- [ ] Investment tracking
- [ ] Bill payment reminders
- [ ] Data visualization charts
- [ ] WhatsApp integration
- [ ] Voice input support
- [ ] Merchant categorization learning

## 🤝 Contributing

Contributions welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## 📝 License

MIT License - feel free to use for personal or commercial projects

## 🙏 Acknowledgments

- Built with FastAPI, MongoDB, Google Sheets API
- AI powered by Google Gemini / xAI Grok
- Inspired by modern personal finance tools

## 📧 Support

For issues and questions:
- Open an issue on GitHub
- Check existing issues for solutions
- Read the docs carefully

---

**Made with ❤️ for better financial management**
