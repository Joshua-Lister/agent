# API Routes

## Overview

All routes return JSON and follow REST conventions.

## Authentication

Widget endpoints require `X-API-Key` header with business API key.

## Routes

### feedback.py
Customer feedback submission and management.

### business.py
Business account and rules configuration.

### automation.py
AI-generated task review and execution.

### dashboard.py
Analytics, statistics, and insights.

### chat.py
Conversational interface with AI agent.

## Error Handling

All routes use FastAPI exception handling:
- 400: Validation error
- 401: Invalid API key
- 404: Resource not found
- 500: Server error
