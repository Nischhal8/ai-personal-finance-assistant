# AI Personal Finance Assistant

A conversational personal finance assistant that helps you track expenses, manage budgets, and get spending forecasts using natural language queries.

## Features

- 💬 **Conversational Q&A**: Ask questions about your finances in natural language
- 📊 **Expense Tracking**: Categorize and track your expenses
- 💰 **Budget Management**: Set and monitor budgets by category
- 🔮 **Forecasting**: Get spending predictions based on your history

## Tech Stack

- **Backend**: FastAPI (Python)
- **AI**: LangChain + OpenAI (optional, works without API key)
- **Database**: PostgreSQL
- **Deployment**: Docker & Docker Compose

## Quick Start

### Prerequisites

- Docker and Docker Compose installed
- (Optional) OpenAI API key for AI features

### Setup

1. **Clone the repository** (if applicable) or navigate to the project directory

2. **Create environment file** (optional, for AI features):
   ```bash
   cp .env.example .env
   ```
   Then edit `.env` and add your OpenAI API key if you have one.

3. **Start the services**:
   ```bash
   docker-compose up -d
   ```

4. **Access the API**:
   - API: http://localhost:8000
   - API Docs: http://localhost:8000/docs
   - Health Check: http://localhost:8000

### Usage Examples

#### Chat with the AI Assistant
```bash
curl -X POST "http://localhost:8000/api/chat" \
  -H "Content-Type: application/json" \
  -d '{"message": "How much have I spent this month?"}'
```

#### Add an Expense
```bash
curl -X POST "http://localhost:8000/api/expenses" \
  -H "Content-Type: application/json" \
  -d '{
    "amount": 50.00,
    "category": "Groceries",
    "description": "Weekly grocery shopping"
  }'
```

#### Create a Budget
```bash
curl -X POST "http://localhost:8000/api/budgets" \
  -H "Content-Type: application/json" \
  -d '{
    "category": "Groceries",
    "amount": 500.00,
    "period": "monthly"
  }'
```

#### Get Forecast
```bash
curl "http://localhost:8000/api/forecast?months=3"
```

## API Endpoints

- `POST /api/chat` - Chat with the AI assistant
- `POST /api/expenses` - Create a new expense
- `GET /api/expenses` - Get all expenses
- `GET /api/expenses/categories` - Get all categories
- `POST /api/budgets` - Create/update a budget
- `GET /api/budgets` - Get all budgets
- `GET /api/forecast` - Get spending forecast

## Project Structure

```
.
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI application
│   ├── database.py          # Database configuration
│   ├── models.py            # SQLAlchemy models
│   ├── schemas.py           # Pydantic schemas
│   └── services/
│       ├── __init__.py
│       ├── finance_service.py  # Business logic
│       └── ai_service.py       # AI integration
├── docker-compose.yml       # Docker services
├── Dockerfile              # App container
├── requirements.txt        # Python dependencies
└── README.md
```

## Development

### Running without Docker

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Set up PostgreSQL database

3. Set environment variables:
   ```bash
   export DATABASE_URL=postgresql://user:pass@localhost:5432/finance_db
   export OPENAI_API_KEY=your_key_here
   ```

4. Run the application:
   ```bash
   uvicorn app.main:app --reload
   ```

### Stopping the Services

```bash
docker-compose down
```

To remove volumes (deletes database data):
```bash
docker-compose down -v
```

## Notes

- The app works without an OpenAI API key, but will use simplified responses
- Database data persists in a Docker volume
- The API includes automatic CORS support
- All endpoints are documented at `/docs`

## License

Personal/Prototype project

