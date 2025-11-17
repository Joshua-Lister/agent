# Testing Guide

## Quick Validation

```bash
# Validate structure
cd backend
python3 test_api_structure.py
```

## Manual API Testing

### 1. Start Services
```bash
docker compose up -d
# Wait 10 seconds for services to initialize
```

### 2. Health Check
```bash
curl http://localhost:8000/health
# Expected: {"status":"healthy"}
```

### 3. Create Business
```bash
curl -X POST http://localhost:8000/api/business/create \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Test Corp",
    "email": "test@testcorp.com"
  }'

# Save the api_key from response
export API_KEY="<api_key_from_response>"
export BUSINESS_ID="<id_from_response>"
```

### 4. Create Business Rule
```bash
curl -X POST "http://localhost:8000/api/business/$BUSINESS_ID/rules" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Critical Bugs",
    "description": "Security and critical bugs take priority",
    "category": "security",
    "rule_text": "Security vulnerabilities and critical bugs",
    "keywords": ["security", "critical", "vulnerability", "urgent"],
    "priority_weight": 2.0,
    "is_critical": true
  }'
```

### 5. Submit Feedback
```bash
curl -X POST http://localhost:8000/api/feedback/submit \
  -H "Content-Type: application/json" \
  -H "X-API-Key: $API_KEY" \
  -d '{
    "title": "Critical security vulnerability found",
    "description": "Found SQL injection in login form. This is urgent and needs immediate attention.",
    "category": "bug_report",
    "customer_name": "John Doe",
    "customer_email": "john@example.com"
  }'

# Save feedback_id from response
export FEEDBACK_ID="<id_from_response>"
```

### 6. Check Feedback
```bash
# Get specific feedback
curl http://localhost:8000/api/feedback/$FEEDBACK_ID

# Get all business feedback (sorted by priority)
curl "http://localhost:8000/api/feedback/business/$BUSINESS_ID/all"
```

### 7. View Automation Tasks
```bash
# Get tasks for specific feedback
curl http://localhost:8000/api/automation/feedback/$FEEDBACK_ID/tasks

# Get all pending tasks
curl http://localhost:8000/api/automation/tasks/pending
```

### 8. Approve & Execute Task
```bash
# Get task ID from previous step
export TASK_ID="<task_id>"

# Approve task
curl -X POST "http://localhost:8000/api/automation/tasks/$TASK_ID/approve" \
  -H "Content-Type: application/json" \
  -d '{"approved_by": "admin"}'

# Execute task
curl -X POST "http://localhost:8000/api/automation/tasks/$TASK_ID/execute"
```

### 9. Dashboard Stats
```bash
curl "http://localhost:8000/api/dashboard/$BUSINESS_ID/stats"
```

### 10. Chat with Agent
```bash
curl -X POST http://localhost:8000/api/chat/message \
  -H "Content-Type: application/json" \
  -d '{
    "business_id": "'$BUSINESS_ID'",
    "message": "What are the top issues I should focus on?"
  }'
```

## Expected Behavior

### Feedback Submission
- AI analyzes sentiment, category, keywords
- Priority score calculated (0-100)
- Automation tasks created automatically

### Priority Scoring
- High-priority feedback: 75-100
- Medium priority: 50-74
- Low priority: 0-49

### Automation Tasks
- **Code generation**: For bug_report/software issues
- **Letter drafts**: For complaints/product_quality
- **Action plans**: For all feedback
- **Database queries**: For product_quality (if integrations exist)

## Widget Testing

1. Open `frontend/widget/example.html` in browser
2. Click feedback button
3. Fill form and submit
4. Check API logs for submission

## Error Testing

### Invalid API Key
```bash
curl -X POST http://localhost:8000/api/feedback/submit \
  -H "Content-Type: application/json" \
  -H "X-API-Key: invalid-key" \
  -d '{"title":"Test","description":"Test","category":"suggestion"}'
# Expected: 401 Unauthorized
```

### Missing Fields
```bash
curl -X POST http://localhost:8000/api/feedback/submit \
  -H "X-API-Key: $API_KEY" \
  -d '{"title":"Test"}'
# Expected: 422 Validation Error
```

## Performance Testing

```bash
# Submit 100 feedback items
for i in {1..100}; do
  curl -X POST http://localhost:8000/api/feedback/submit \
    -H "Content-Type: application/json" \
    -H "X-API-Key: $API_KEY" \
    -d '{
      "title": "Test feedback '$i'",
      "description": "This is test feedback number '$i'",
      "category": "suggestion"
    }' &
done
wait

# Check all were processed
curl "http://localhost:8000/api/dashboard/$BUSINESS_ID/stats"
```

## Logs

```bash
# View backend logs
docker compose logs -f backend

# View database logs
docker compose logs -f db

# View all logs
docker compose logs -f
```

## Cleanup

```bash
# Stop services
docker compose down

# Remove data (fresh start)
docker compose down -v
```
