"""
Pydantic models for Finance Manager AI
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Literal, Dict, Any
from datetime import datetime
from enum import Enum


class TransactionType(str, Enum):
    EXPENSE = "expense"
    INCOME = "income"


class Category(str, Enum):
    # Expense categories
    FOOD = "Food"
    GROCERIES = "Groceries"
    TRANSPORT = "Transport"
    HEALTH = "Health"
    RENT = "Rent"
    UTILITIES = "Utilities"
    ENTERTAINMENT = "Entertainment"
    SHOPPING = "Shopping"
    EDUCATION = "Education"
    INSURANCE = "Insurance"
    EMI = "EMI"
    INVESTMENT = "Investment"
    OTHER_EXPENSE = "Other Expense"

    # Income categories
    SALARY = "Salary"
    FREELANCE = "Freelance"
    BUSINESS = "Business"
    INTEREST = "Interest"
    GIFT = "Gift"
    OTHER_INCOME = "Other Income"


class PaymentMethod(str, Enum):
    CASH = "Cash"
    UPI = "UPI"
    CREDIT_CARD = "Credit Card"
    DEBIT_CARD = "Debit Card"
    NET_BANKING = "Net Banking"
    WALLET = "Wallet"
    OTHER = "Other"


# Request/Response Models
class TransactionCreate(BaseModel):
    """Model for creating a transaction via natural language"""
    amount: float = Field(..., gt=0, description="Transaction amount")
    transaction_type: TransactionType
    category: Optional[str] = None
    subcategory: Optional[str] = None
    description: Optional[str] = None
    vendor: Optional[str] = None
    payment_method: Optional[PaymentMethod] = None
    tags: List[str] = Field(default_factory=list)
    date: Optional[str] = None  # ISO format or "today"
    time: Optional[str] = None


class GoalCreate(BaseModel):
    """Model for creating financial goals"""
    goal_name: str
    target_amount: float = Field(..., gt=0)
    target_date: str  # ISO format
    priority: Literal["low", "medium", "high"] = "medium"
    notes: Optional[str] = None


class BudgetCreate(BaseModel):
    """Model for creating/updating budgets"""
    month: str  # YYYY-MM format
    category: str
    budget_amount: float = Field(..., gt=0)
    notes: Optional[str] = None


class ChatMessage(BaseModel):
    """Chat message model"""
    role: Literal["user", "assistant", "system"]
    content: str
    tool_calls: Optional[List[Dict[str, Any]]] = None
    tool_results: Optional[List[Dict[str, Any]]] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class ChatRequest(BaseModel):
    """Request model for chat endpoint"""
    message: str
    session_id: Optional[str] = None


class ChatResponse(BaseModel):
    """Response model for chat endpoint"""
    session_id: str
    response: str
    tool_actions: Optional[List[Dict[str, Any]]] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)


# MongoDB Document Models
class SessionDocument(BaseModel):
    """MongoDB session document structure"""
    session_id: str
    user_id: str = "default_user"  # Expandable for multi-user
    started_at: datetime
    last_active_at: datetime
    active_goal_ids: List[str] = Field(default_factory=list)
    preferred_currency: str = "INR"
    llm_provider: str = "gemini"
    model: str = "gemini-pro"


class ConversationDocument(BaseModel):
    """MongoDB conversation document structure"""
    conversation_id: str
    session_id: str
    messages: List[ChatMessage]
    created_at: datetime
    updated_at: datetime
    summary: Optional[str] = None
    pinned_insights: List[str] = Field(default_factory=list)


# Google Sheets Row Models
class ExpenseRow(BaseModel):
    """Expense row structure for Google Sheets"""
    Date: str
    Time: str
    Amount: float
    Currency: str
    Category: str
    Subcategory: str = ""
    Description: str = ""
    Vendor: str = ""
    PaymentMethod: str = ""
    Tags: str = ""  # Comma-separated
    ReceiptURL: str = ""
    CreatedAt: str
    UpdatedAt: str
    Source: str = "chat"


class IncomeRow(BaseModel):
    """Income row structure for Google Sheets"""
    Date: str
    Time: str
    Amount: float
    Currency: str
    SourceName: str
    Notes: str = ""
    Tags: str = ""
    CreatedAt: str
    UpdatedAt: str
    Source: str = "chat"


class AnalyticsResponse(BaseModel):
    """Response model for analytics/insights"""
    month: str
    total_income: float
    total_expenses: float
    net_savings: float
    category_breakdown: Dict[str, float]
    top_vendors: List[Dict[str, Any]]
    budget_status: Dict[str, Dict[str, float]]
    goals_progress: List[Dict[str, Any]]
