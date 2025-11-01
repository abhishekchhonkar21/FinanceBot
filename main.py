"""
Finance Manager AI - Main FastAPI Application
"""
from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
from typing import Optional, List, Dict, Any
import uuid
from datetime import datetime

from config import settings
from models import (
    ChatRequest, ChatResponse, TransactionCreate,
    GoalCreate, BudgetCreate, AnalyticsResponse
)
from mongodb_service import mongo_service
from sheets_service import sheets_service
from ai_service import ai_service


# Lifespan manager for startup/shutdown
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage application lifecycle"""
    # Startup
    await mongo_service.connect()

    # Register AI tools
    register_ai_tools()

    print(f"🚀 {settings.app_name} v{settings.app_version} started")
    print(f"📊 Provider: {settings.llm_provider.upper()}")
    print(f"💾 MongoDB: Connected")
    print(f"📄 Google Sheets: Ready")

    yield

    # Shutdown
    await mongo_service.close()
    print("👋 Application shutdown")


# Initialize FastAPI
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="AI-powered personal finance manager with Google Sheets integration",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins.split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Tool functions that AI can call
async def log_expense_tool(
    amount: float,
    category: str,
    description: str = "",
    date: Optional[str] = None,
    payment_method: str = "Cash",
    vendor: str = "",
    tags: List[str] = []
) -> Dict[str, Any]:
    """Tool: Log an expense transaction"""
    try:
        expense_data = {
            "amount": amount,
            "category": category,
            "description": description,
            "date": date or datetime.now().strftime("%Y-%m-%d"),
            "time": datetime.now().strftime("%H:%M:%S"),
            "payment_method": payment_method,
            "vendor": vendor,
            "tags": tags,
            "currency": settings.default_currency,
            "source": "chat"
        }

        result = sheets_service.append_expense(expense_data)
        return {
            "success": True,
            "message": f"Logged expense of ₹{amount} for {category}",
            "details": result
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


async def log_income_tool(
    amount: float,
    source_name: str,
    notes: str = "",
    date: Optional[str] = None,
    tags: List[str] = []
) -> Dict[str, Any]:
    """Tool: Log income"""
    try:
        income_data = {
            "amount": amount,
            "source_name": source_name,
            "notes": notes,
            "date": date or datetime.now().strftime("%Y-%m-%d"),
            "time": datetime.now().strftime("%H:%M:%S"),
            "tags": tags,
            "currency": settings.default_currency,
            "source": "chat"
        }

        result = sheets_service.append_income(income_data)
        return {
            "success": True,
            "message": f"Logged income of ₹{amount} from {source_name}",
            "details": result
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


async def set_budget_tool(
    category: str,
    amount: float,
    month: Optional[str] = None,
    notes: str = ""
) -> Dict[str, Any]:
    """Tool: Set or update budget"""
    try:
        budget_data = {
            "category": category,
            "budget_amount": amount,
            "month": month or datetime.now().strftime("%Y-%m"),
            "notes": notes
        }

        result = sheets_service.update_budget(budget_data)
        return {
            "success": True,
            "message": f"Budget set for {category}: ₹{amount}",
            "details": result
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


async def create_goal_tool(
    goal_name: str,
    target_amount: float,
    target_date: str,
    priority: str = "medium",
    notes: str = ""
) -> Dict[str, Any]:
    """Tool: Create financial goal"""
    try:
        goal_data = {
            "goal_name": goal_name,
            "target_amount": target_amount,
            "target_date": target_date,
            "priority": priority,
            "notes": notes,
            "current_progress": 0,
            "status": "active"
        }

        result = sheets_service.update_goal(goal_data)
        return {
            "success": True,
            "message": f"Goal created: {goal_name} - ₹{target_amount}",
            "details": result
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


async def get_insights_tool(month: Optional[str] = None) -> Dict[str, Any]:
    """Tool: Get financial insights for a month"""
    try:
        target_month = month or datetime.now().strftime("%Y-%m")
        data = sheets_service.get_monthly_data(target_month)

        # Calculate metrics
        total_expenses = sum(float(row[2]) for row in data["expenses"] if len(row) > 2)
        total_income = sum(float(row[2]) for row in data["income"] if len(row) > 2)
        net_savings = total_income - total_expenses

        # Category breakdown
        category_breakdown = {}
        for row in data["expenses"]:
            if len(row) > 4:
                category = row[4]
                amount = float(row[2])
                category_breakdown[category] = category_breakdown.get(category, 0) + amount

        return {
            "success": True,
            "month": target_month,
            "total_income": total_income,
            "total_expenses": total_expenses,
            "net_savings": net_savings,
            "category_breakdown": category_breakdown,
            "expenses_count": len(data["expenses"]),
            "income_count": len(data["income"])
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


def register_ai_tools():
    """Register all tools with AI service"""

    ai_service.register_tool(
        "log_expense",
        log_expense_tool,
        "Log an expense transaction to Google Sheets",
        {
            "type": "object",
            "properties": {
                "amount": {"type": "number", "description": "Expense amount"},
                "category": {"type": "string", "description": "Expense category"},
                "description": {"type": "string", "description": "What was purchased"},
                "date": {"type": "string", "description": "Date in YYYY-MM-DD format"},
                "payment_method": {"type": "string", "description": "Payment method used"},
                "vendor": {"type": "string", "description": "Vendor/shop name"},
                "tags": {"type": "array", "items": {"type": "string"}}
            },
            "required": ["amount", "category"]
        }
    )

    ai_service.register_tool(
        "log_income",
        log_income_tool,
        "Log income to Google Sheets",
        {
            "type": "object",
            "properties": {
                "amount": {"type": "number", "description": "Income amount"},
                "source_name": {"type": "string", "description": "Source of income"},
                "notes": {"type": "string", "description": "Additional notes"},
                "date": {"type": "string", "description": "Date in YYYY-MM-DD format"},
                "tags": {"type": "array", "items": {"type": "string"}}
            },
            "required": ["amount", "source_name"]
        }
    )

    ai_service.register_tool(
        "set_budget",
        set_budget_tool,
        "Set or update budget for a category",
        {
            "type": "object",
            "properties": {
                "category": {"type": "string", "description": "Budget category"},
                "amount": {"type": "number", "description": "Budget amount"},
                "month": {"type": "string", "description": "Month in YYYY-MM format"},
                "notes": {"type": "string", "description": "Additional notes"}
            },
            "required": ["category", "amount"]
        }
    )

    ai_service.register_tool(
        "create_goal",
        create_goal_tool,
        "Create a new financial goal",
        {
            "type": "object",
            "properties": {
                "goal_name": {"type": "string", "description": "Name of the goal"},
                "target_amount": {"type": "number", "description": "Target amount"},
                "target_date": {"type": "string", "description": "Target date YYYY-MM-DD"},
                "priority": {"type": "string", "enum": ["low", "medium", "high"]},
                "notes": {"type": "string", "description": "Additional notes"}
            },
            "required": ["goal_name", "target_amount", "target_date"]
        }
    )

    ai_service.register_tool(
        "get_insights",
        get_insights_tool,
        "Get financial insights and summary for a month",
        {
            "type": "object",
            "properties": {
                "month": {"type": "string", "description": "Month in YYYY-MM format"}
            }
        }
    )


# API Routes
@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "app": settings.app_name,
        "version": settings.app_version,
        "status": "running",
        "provider": settings.llm_provider
    }


@app.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Main chat endpoint"""
    try:
        # Get or create session
        if request.session_id:
            session = await mongo_service.get_session(request.session_id)
            if not session:
                raise HTTPException(status_code=404, detail="Session not found")
            session_id = request.session_id
        else:
            session_id = await mongo_service.create_session()

        # Get conversation history
        history = await mongo_service.get_formatted_history(session_id)

        # Get system prompt
        system_prompt = ai_service.get_system_prompt()

        # Process message with AI
        ai_response = await ai_service.chat(
            request.message,
            history,
            system_prompt
        )

        # Save user message
        await mongo_service.add_message(
            session_id,
            "user",
            request.message
        )

        # Save assistant response
        await mongo_service.add_message(
            session_id,
            "assistant",
            ai_response["response"],
            tool_calls=ai_response.get("tool_calls"),
            tool_results=ai_response.get("tool_results")
        )

        return ChatResponse(
            session_id=session_id,
            response=ai_response["response"],
            tool_actions=ai_response.get("tool_results"),
            timestamp=datetime.utcnow()
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/sessions")
async def get_sessions():
    """Get all user sessions"""
    try:
        sessions = await mongo_service.get_all_sessions()
        return {"sessions": sessions}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/sessions/{session_id}/history")
async def get_session_history(session_id: str, limit: int = 50):
    """Get conversation history for a session"""
    try:
        history = await mongo_service.get_conversation_history(session_id, limit)
        return {"session_id": session_id, "messages": history}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/api/sessions/{session_id}")
async def delete_session(session_id: str):
    """Delete a session"""
    try:
        await mongo_service.delete_session(session_id)
        return {"success": True, "message": "Session deleted"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/insights")
async def get_insights(month: Optional[str] = None):
    """Get financial insights"""
    try:
        result = await get_insights_tool(month)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "services": {
            "mongodb": "connected",
            "google_sheets": "connected",
            "ai_provider": settings.llm_provider
        }
    }


# Mount static files (frontend)
# app.mount("/", StaticFiles(directory="frontend", html=True), name="frontend")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.debug
    )
