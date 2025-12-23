from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List, Optional
import os
from dotenv import load_dotenv

from app.database import SessionLocal, engine, Base
from app import models, schemas
from app.services import finance_service, ai_service

load_dotenv()

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="AI Personal Finance Assistant", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Dependency to get DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.get("/")
async def root():
    return {"message": "AI Personal Finance Assistant API"}


@app.post("/api/chat", response_model=schemas.ChatResponse)
async def chat(query: schemas.ChatRequest, db: Session = Depends(get_db)):
    """Handle conversational queries about finances"""
    try:
        # Get user's financial data for context
        expenses = finance_service.get_recent_expenses(db, limit=10)
        budgets = finance_service.get_all_budgets(db)
        
        # Generate AI response
        response = await ai_service.get_chat_response(
            query.message, 
            expenses=expenses, 
            budgets=budgets
        )
        
        return schemas.ChatResponse(message=response)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/expenses", response_model=schemas.Expense)
async def create_expense(expense: schemas.ExpenseCreate, db: Session = Depends(get_db)):
    """Create a new expense"""
    return finance_service.create_expense(db, expense)


@app.get("/api/expenses", response_model=List[schemas.Expense])
async def get_expenses(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Get all expenses"""
    return finance_service.get_expenses(db, skip=skip, limit=limit)


@app.get("/api/expenses/categories", response_model=List[str])
async def get_categories(db: Session = Depends(get_db)):
    """Get all expense categories"""
    return finance_service.get_categories(db)


@app.post("/api/budgets", response_model=schemas.Budget)
async def create_budget(budget: schemas.BudgetCreate, db: Session = Depends(get_db)):
    """Create a new budget"""
    return finance_service.create_budget(db, budget)


@app.get("/api/budgets", response_model=List[schemas.Budget])
async def get_budgets(db: Session = Depends(get_db)):
    """Get all budgets"""
    return finance_service.get_budgets(db)


@app.get("/api/forecast")
async def get_forecast(months: int = 3, db: Session = Depends(get_db)):
    """Get spending forecast"""
    return finance_service.get_forecast(db, months=months)

