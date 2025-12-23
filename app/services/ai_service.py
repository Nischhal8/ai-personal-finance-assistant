from typing import List, Optional
import os

# Lazy import for LangChain - only load if API key is available
llm = None
AI_AVAILABLE = False

def _init_llm():
    """Initialize LLM if OpenAI API key is available"""
    global llm, AI_AVAILABLE
    if llm is not None:
        return
    
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        AI_AVAILABLE = False
        return
    
    try:
        from langchain_openai import ChatOpenAI
        from langchain_core.messages import HumanMessage, SystemMessage
        
        llm = ChatOpenAI(
            temperature=0.7,
            model=os.getenv("OPENAI_MODEL", "gpt-3.5-turbo"),
            api_key=api_key
        )
        AI_AVAILABLE = True
    except ImportError:
        # Fallback to older langchain version
        try:
            from langchain.chat_models import ChatOpenAI
            from langchain.schema import HumanMessage, SystemMessage
            
            llm = ChatOpenAI(
                temperature=0.7,
                model_name=os.getenv("OPENAI_MODEL", "gpt-3.5-turbo"),
                openai_api_key=api_key
            )
            AI_AVAILABLE = True
        except:
            AI_AVAILABLE = False
    except Exception:
        AI_AVAILABLE = False


def format_financial_context(expenses, budgets):
    """Format financial data for AI context"""
    context = "User's Financial Data:\n\n"
    
    if expenses:
        context += "Recent Expenses:\n"
        for exp in expenses[:5]:
            context += f"- {exp.category}: ${exp.amount:.2f}"
            if exp.description:
                context += f" ({exp.description})"
            context += "\n"
    
    if budgets:
        context += "\nBudgets:\n"
        for budget in budgets:
            context += f"- {budget.category}: ${budget.amount:.2f} per {budget.period}\n"
    
    return context


async def get_chat_response(
    user_message: str,
    expenses: Optional[List] = None,
    budgets: Optional[List] = None
) -> str:
    """Get AI response to user's financial query"""
    
    # Initialize LLM if needed
    _init_llm()
    
    if not AI_AVAILABLE or not llm:
        # Fallback response when AI is not available
        return get_fallback_response(user_message, expenses, budgets)
    
    # Format context
    financial_context = format_financial_context(expenses or [], budgets or [])
    
    system_prompt = """You are a helpful personal finance assistant. 
    You help users understand their spending, budgets, and savings.
    Provide clear, actionable advice based on their financial data.
    Be conversational and friendly."""
    
    try:
        # Try new API first
        try:
            from langchain_core.messages import HumanMessage, SystemMessage
        except ImportError:
            from langchain.schema import HumanMessage, SystemMessage
        
        messages = [
            SystemMessage(content=system_prompt),
            SystemMessage(content=financial_context),
            HumanMessage(content=user_message)
        ]
        
        # Try invoke (new API) or call (old API)
        try:
            response = llm.invoke(messages)
        except AttributeError:
            response = llm(messages)
        
        return response.content if hasattr(response, 'content') else str(response)
    except Exception as e:
        return f"I encountered an error: {str(e)}. Here's a basic response: {get_fallback_response(user_message, expenses, budgets)}"


def get_fallback_response(user_message: str, expenses, budgets) -> str:
    """Simple fallback response when AI is not available"""
    message_lower = user_message.lower()
    
    if "spending" in message_lower or "expense" in message_lower:
        if expenses:
            total = sum(exp.amount for exp in expenses)
            return f"Based on your recent expenses, you've spent ${total:.2f}. I can help you track and categorize your spending."
        return "I can help you track your expenses. Add expenses to see your spending patterns."
    
    elif "budget" in message_lower:
        if budgets:
            total = sum(budget.amount for budget in budgets)
            return f"You have budgets totaling ${total:.2f}. I can help you manage and adjust your budgets."
        return "I can help you set up budgets. Create budgets for different categories to track your spending limits."
    
    elif "savings" in message_lower or "save" in message_lower:
        return "I can help you forecast your savings based on your spending patterns and budgets. Check the forecast endpoint for predictions."
    
    else:
        return "I'm your personal finance assistant. I can help you with expenses, budgets, and savings forecasts. Ask me about your spending patterns or set up budgets!"

