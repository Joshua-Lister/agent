# Quick Start Guide

Get your Adaptive Feedback Agent up and running in minutes!

## Prerequisites

- Docker and Docker Compose installed
- (Optional) Anthropic API key for Claude
- (Optional) Ollama for local LLM

## 1. Clone and Setup

```bash
# Navigate to the project directory
cd adaptive-feedback-agent

# Copy environment file
cp .env.example .env

# Edit .env and add your API key (if using Claude)
nano .env  # or use your preferred editor
```

## 2. Start the Services

### Option A: Using Claude API (Recommended)

```bash
# Start all services
make up

# Or using docker-compose directly
docker-compose up -d
```

### Option B: Using Local LLM (Ollama)

```bash
# Start with Ollama
make up-local

# Or using docker-compose
docker-compose --profile local-llm up -d

# Pull a model in Ollama (first time only)
docker exec -it feedback_agent_ollama ollama pull llama2
```

## 3. Verify Services

Check that all services are running:

```bash
docker-compose ps
```

You should see:
- `feedback_agent_db` (PostgreSQL)
- `feedback_agent_redis` (Redis)
- `feedback_agent_backend` (FastAPI)
- `feedback_agent_ollama` (if using local LLM)

## 4. Access the Application

- **API Backend**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

## 5. Create Your First Business

Use the API documentation at http://localhost:8000/docs to create a business:

```bash
curl -X POST "http://localhost:8000/api/business/create" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "My Business",
    "email": "contact@mybusiness.com",
    "industry": "Technology",
    "description": "We build amazing products"
  }'
```

Save the `api_key` from the response - you'll need it for the widget!

## 6. Add Business Rules

Create rules that define your business priorities:

```bash
curl -X POST "http://localhost:8000/api/business/{business_id}/rules" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Performance Priority",
    "description": "Performance-related feedback is critical",
    "category": "performance",
    "rule_text": "Any feedback mentioning slow, lag, or performance issues",
    "keywords": ["slow", "lag", "performance", "loading"],
    "priority_weight": 2.0,
    "is_critical": true
  }'
```

## 7. Embed the Widget

Add this to your website:

```html
<!-- Load the Feedback Widget -->
<script src="http://localhost:8000/static/feedback-widget.js"></script>

<!-- Initialize with your API key -->
<script>
  FeedbackWidget.init({
    apiKey: 'your-api-key-here',
    apiUrl: 'http://localhost:8000',
    position: 'bottom-right',
    theme: 'light'
  });
</script>
```

Or test it using the example page:

```bash
# Serve the example widget page
cd frontend/widget
python -m http.server 3000

# Open http://localhost:3000/example.html
```

## 8. Submit Test Feedback

Either use the widget or submit via API:

```bash
curl -X POST "http://localhost:8000/api/feedback/submit" \
  -H "Content-Type: application/json" \
  -H "X-API-Key: your-api-key-here" \
  -d '{
    "title": "App is very slow",
    "description": "The application takes 10+ seconds to load the dashboard. This is affecting our daily work.",
    "category": "complaint",
    "customer_name": "John Doe",
    "customer_email": "john@example.com"
  }'
```

## 9. View Results

The feedback will be:
1. ✅ Analyzed by AI (sentiment, category, keywords)
2. ✅ Scored against your business rules
3. ✅ Prioritized automatically
4. ✅ Automation tasks created (code fixes, letters, etc.)

Check the dashboard or use the API:

```bash
# Get all feedback
curl "http://localhost:8000/api/feedback/business/{business_id}/all"

# Get dashboard stats
curl "http://localhost:8000/api/dashboard/{business_id}/stats"

# Get pending automation tasks
curl "http://localhost:8000/api/automation/tasks/pending"
```

## 10. Review Automation Tasks

View and approve AI-generated tasks:

```bash
# Get a specific task
curl "http://localhost:8000/api/automation/tasks/{task_id}"

# Approve a task
curl -X POST "http://localhost:8000/api/automation/tasks/{task_id}/approve" \
  -H "Content-Type: application/json" \
  -d '{"approved_by": "admin"}'

# Execute approved task
curl -X POST "http://localhost:8000/api/automation/tasks/{task_id}/execute"
```

## Common Commands

```bash
# View logs
make logs

# Restart services
make restart

# Stop services
make down

# Clean everything (removes data!)
make clean

# Access database
make db-shell

# Access backend container
make backend-shell
```

## Troubleshooting

### Services won't start

```bash
# Check logs
docker-compose logs backend

# Rebuild containers
make rebuild
```

### Database connection issues

```bash
# Wait for database to be ready
docker-compose logs db

# Restart backend
docker-compose restart backend
```

### API key not working

Make sure you:
1. Created a business via the API
2. Saved the `api_key` from the response
3. Used it in the `X-API-Key` header or widget config

## Next Steps

- 📊 Build the React dashboard (`frontend/dashboard`)
- 🔗 Set up database integrations
- ⚙️ Customize prioritization weights
- 🤖 Configure automation preferences
- 💬 Use the chat interface for insights

## Need Help?

- Check the full documentation in `/docs`
- View API docs at http://localhost:8000/docs
- Open an issue on GitHub
