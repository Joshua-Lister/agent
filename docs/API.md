# API Documentation

Complete API reference for the Adaptive Feedback Agent.

## Base URL

```
http://localhost:8000/api
```

## Authentication

Most endpoints require authentication via API key:

```
X-API-Key: your-business-api-key
```

---

## Feedback Endpoints

### Submit Feedback

Submit customer feedback (used by the widget).

**Endpoint:** `POST /feedback/submit`

**Headers:**
- `X-API-Key`: Business API key (required)
- `Content-Type`: application/json

**Request Body:**
```json
{
  "title": "string (5-200 chars)",
  "description": "string (min 10 chars)",
  "category": "suggestion|improvement|complaint|bug_report|feature_request|product_quality|service_quality|other",
  "customer_name": "string (optional)",
  "customer_email": "string (optional)",
  "page_url": "string (optional)",
  "metadata": {} (optional)
}
```

**Response:** `200 OK`
```json
{
  "id": "uuid",
  "title": "string",
  "description": "string",
  "category": "string",
  "priority_score": 85.5,
  "status": "prioritized",
  "created_at": "2024-01-15T10:30:00Z"
}
```

### Get Feedback by ID

**Endpoint:** `GET /feedback/{feedback_id}`

**Response:** Same as submit feedback response

### Get All Business Feedback

**Endpoint:** `GET /feedback/business/{business_id}/all`

**Query Parameters:**
- `skip`: int (default: 0)
- `limit`: int (default: 50, max: 100)
- `status`: string (optional filter)

**Response:** Array of feedback objects

### Update Feedback Status

**Endpoint:** `PUT /feedback/{feedback_id}/status`

**Request Body:**
```json
{
  "status": "new|analyzing|prioritized|in_progress|resolved",
  "resolution": "string (optional)"
}
```

---

## Business Endpoints

### Create Business

**Endpoint:** `POST /business/create`

**Request Body:**
```json
{
  "name": "string",
  "industry": "string (optional)",
  "description": "string (optional)",
  "email": "string",
  "website": "string (optional)",
  "config": {} (optional),
  "prioritization_weights": {
    "business_alignment": 0.4,
    "frequency": 0.3,
    "impact": 0.2,
    "urgency": 0.1
  } (optional)
}
```

**Response:**
```json
{
  "id": "uuid",
  "name": "string",
  "industry": "string",
  "email": "string",
  "api_key": "uuid",
  "is_active": true,
  "created_at": "2024-01-15T10:30:00Z"
}
```

**Important:** Save the `api_key`! You'll need it for widget integration.

### Get Business

**Endpoint:** `GET /business/{business_id}`

### Update Prioritization Weights

**Endpoint:** `PUT /business/{business_id}/weights`

**Request Body:**
```json
{
  "business_alignment": 0.5,
  "frequency": 0.25,
  "impact": 0.15,
  "urgency": 0.1
}
```

Note: Weights must sum to 1.0

### Create Business Rule

**Endpoint:** `POST /business/{business_id}/rules`

**Request Body:**
```json
{
  "name": "string",
  "description": "string",
  "category": "string",
  "rule_text": "string",
  "keywords": ["keyword1", "keyword2"],
  "priority_weight": 1.0,
  "is_critical": false
}
```

### Get Business Rules

**Endpoint:** `GET /business/{business_id}/rules`

**Query Parameters:**
- `active_only`: boolean (default: true)

### Update Business Rule

**Endpoint:** `PUT /business/rules/{rule_id}`

### Delete Business Rule

**Endpoint:** `DELETE /business/rules/{rule_id}`

(Soft delete - sets `is_active` to false)

---

## Automation Endpoints

### Get Feedback Tasks

Get all automation tasks for a specific feedback item.

**Endpoint:** `GET /automation/feedback/{feedback_id}/tasks`

### Get Pending Tasks

**Endpoint:** `GET /automation/tasks/pending`

**Query Parameters:**
- `task_type`: string (optional filter)
- `skip`: int (default: 0)
- `limit`: int (default: 50)

### Get Task by ID

**Endpoint:** `GET /automation/tasks/{task_id}`

**Response:**
```json
{
  "id": "uuid",
  "feedback_id": "uuid",
  "task_type": "code_generation|letter_draft|database_query|action_plan",
  "title": "string",
  "status": "pending|processing|completed|awaiting_review|approved|rejected|failed",
  "requires_approval": true,
  "code": "string (for code_generation)",
  "letter_content": "string (for letter_draft)",
  "action_steps": [] (for action_plan),
  "created_at": "2024-01-15T10:30:00Z"
}
```

### Approve Task

**Endpoint:** `POST /automation/tasks/{task_id}/approve`

**Request Body:**
```json
{
  "approved_by": "string"
}
```

### Reject Task

**Endpoint:** `POST /automation/tasks/{task_id}/reject`

**Request Body:**
```json
{
  "reason": "string"
}
```

### Execute Task

**Endpoint:** `POST /automation/tasks/{task_id}/execute`

Note: Task must be approved first.

---

## Dashboard Endpoints

### Get Dashboard Stats

**Endpoint:** `GET /dashboard/{business_id}/stats`

**Query Parameters:**
- `days`: int (default: 30)

**Response:**
```json
{
  "total_feedback": 150,
  "new_feedback": 25,
  "in_progress": 40,
  "resolved": 85,
  "avg_priority_score": 65.5,
  "pending_tasks": 12,
  "feedback_by_category": {
    "suggestion": 30,
    "complaint": 45,
    "bug_report": 25
  },
  "recent_feedback": []
}
```

### Get Top Priority Feedback

**Endpoint:** `GET /dashboard/{business_id}/top-priority`

**Query Parameters:**
- `limit`: int (default: 10)

### Get Feedback Trends

**Endpoint:** `GET /dashboard/{business_id}/trends`

**Query Parameters:**
- `days`: int (default: 30)

---

## Chat Endpoints

### Send Message

Conversational interface with the AI agent.

**Endpoint:** `POST /chat/message`

**Request Body:**
```json
{
  "business_id": "uuid",
  "message": "string",
  "conversation_history": [
    {
      "role": "user|assistant",
      "content": "string",
      "timestamp": "2024-01-15T10:30:00Z"
    }
  ]
}
```

**Response:**
```json
{
  "response": "string",
  "actions_taken": [
    {
      "action": "recalculate_priorities",
      "status": "completed",
      "message": "Recalculated priorities for all feedback"
    }
  ],
  "suggestions": ["string"]
}
```

### Get Quick Insight

**Endpoint:** `POST /chat/quick-insight`

**Request Body:**
```json
{
  "business_id": "uuid"
}
```

**Response:**
```json
{
  "insight": "Your top feedback indicates performance issues...",
  "action_items": ["item1", "item2"],
  "feedback_analyzed": 10
}
```

---

## Error Responses

All endpoints may return these error codes:

### 400 Bad Request
```json
{
  "error": "Validation error",
  "detail": "Field 'title' is required"
}
```

### 401 Unauthorized
```json
{
  "detail": "Invalid API key"
}
```

### 404 Not Found
```json
{
  "detail": "Resource not found"
}
```

### 500 Internal Server Error
```json
{
  "error": "Internal server error",
  "detail": "An error occurred"
}
```

---

## Rate Limiting

Currently no rate limiting is enforced. In production, implement rate limiting based on your needs.

## Webhooks

Coming soon: Configure webhooks to receive real-time notifications when:
- New feedback is submitted
- High-priority feedback is detected
- Automation tasks need review

---

## Example Workflows

### 1. Complete Feedback Submission Flow

```bash
# 1. Create business
BUSINESS=$(curl -X POST http://localhost:8000/api/business/create \
  -H "Content-Type: application/json" \
  -d '{"name":"Test Business","email":"test@example.com"}')

API_KEY=$(echo $BUSINESS | jq -r '.api_key')

# 2. Create business rule
curl -X POST "http://localhost:8000/api/business/{business_id}/rules" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Security Priority",
    "description": "Security issues are critical",
    "category": "security",
    "rule_text": "Security vulnerabilities",
    "keywords": ["security", "vulnerability", "breach"],
    "is_critical": true
  }'

# 3. Submit feedback
FEEDBACK=$(curl -X POST http://localhost:8000/api/feedback/submit \
  -H "Content-Type: application/json" \
  -H "X-API-Key: $API_KEY" \
  -d '{
    "title": "Security vulnerability found",
    "description": "SQL injection possible in login form",
    "category": "bug_report"
  }')

FEEDBACK_ID=$(echo $FEEDBACK | jq -r '.id')

# 4. Get automation tasks
curl "http://localhost:8000/api/automation/feedback/$FEEDBACK_ID/tasks"

# 5. Approve and execute
TASK_ID="..."
curl -X POST "http://localhost:8000/api/automation/tasks/$TASK_ID/approve" \
  -H "Content-Type: application/json" \
  -d '{"approved_by":"admin"}'

curl -X POST "http://localhost:8000/api/automation/tasks/$TASK_ID/execute"
```

---

## Interactive Documentation

For interactive API testing, visit:
**http://localhost:8000/docs**

This provides a Swagger UI where you can try all endpoints directly.
