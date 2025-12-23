from sqlalchemy.orm import Session
from sqlalchemy import func, extract
from typing import List, Optional
from datetime import datetime, timedelta
from app import models, schemas


def create_expense(db: Session, expense: schemas.ExpenseCreate):
    """Create a new expense"""
    db_expense = models.Expense(
        amount=expense.amount,
        category=expense.category,
        description=expense.description
    )
    db.add(db_expense)
    db.commit()
    db.refresh(db_expense)
    return db_expense


def get_expenses(db: Session, skip: int = 0, limit: int = 100):
    """Get all expenses"""
    return db.query(models.Expense).offset(skip).limit(limit).all()


def get_recent_expenses(db: Session, limit: int = 10):
    """Get recent expenses for AI context"""
    return db.query(models.Expense).order_by(models.Expense.date.desc()).limit(limit).all()


def get_categories(db: Session) -> List[str]:
    """Get all unique expense categories"""
    categories = db.query(models.Expense.category).distinct().all()
    return [cat[0] for cat in categories if cat[0]]


def create_budget(db: Session, budget: schemas.BudgetCreate):
    """Create or update a budget"""
    db_budget = db.query(models.Budget).filter(
        models.Budget.category == budget.category
    ).first()
    
    if db_budget:
        db_budget.amount = budget.amount
        db_budget.period = budget.period
    else:
        db_budget = models.Budget(
            category=budget.category,
            amount=budget.amount,
            period=budget.period
        )
        db.add(db_budget)
    
    db.commit()
    db.refresh(db_budget)
    return db_budget


def get_all_budgets(db: Session):
    """Get all budgets"""
    return db.query(models.Budget).all()


def get_budgets(db: Session):
    """Get all budgets"""
    return get_all_budgets(db)


def get_forecast(db: Session, months: int = 3):
    """Generate spending forecast based on historical data"""
    # Calculate average monthly spending
    end_date = datetime.now()
    start_date = end_date - timedelta(days=months * 30)
    
    expenses = db.query(models.Expense).filter(
        models.Expense.date >= start_date
    ).all()
    
    if not expenses:
        return {
            "months": months,
            "predicted_spending": 0.0,
            "current_spending": 0.0,
            "savings_forecast": 0.0
        }
    
    total_spending = sum(exp.amount for exp in expenses)
    avg_monthly = total_spending / months
    
    # Get total budget
    budgets = get_all_budgets(db)
    total_budget = sum(budget.amount for budget in budgets)
    
    predicted_spending = avg_monthly * months
    savings_forecast = (total_budget * months) - predicted_spending
    
    return {
        "months": months,
        "predicted_spending": round(predicted_spending, 2),
        "current_spending": round(total_spending, 2),
        "savings_forecast": round(savings_forecast, 2),
        "average_monthly": round(avg_monthly, 2)
    }

