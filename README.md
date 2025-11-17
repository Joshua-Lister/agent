# Adaptive Feedback Agent

A customizable AI-powered feedback management system that businesses can deploy to collect, prioritize, and automatically respond to customer feedback, suggestions, and complaints.

## Overview

This system allows businesses to:
- **Collect** customer feedback through an embeddable widget
- **Prioritize** feedback based on business rules, alignment, and frequency
- **Automate** responses with AI-powered code generation, letter drafting, and action plans
- **Customize** the agent to match their specific business requirements and standards

## Architecture

### Components

1. **Customer Feedback Widget** (Embeddable JavaScript)
   - Lightweight widget that businesses embed on their websites
   - Collects feedback, suggestions, and complaints from customers

2. **Backend API** (Python FastAPI)
   - RESTful API for feedback collection and management
   - Prioritization engine based on business rules
   - LLM integration (Claude API + local model support)
   - Automation engine for generating responses

3. **Business Dashboard** (React)
   - Configuration interface for business rules and priorities
   - Review queue for AI-generated responses
   - Analytics and insights
   - Conversational interface to interact with the agent

4. **Database** (PostgreSQL)
   - Feedback storage
   - Business rules and configuration
   - Automation queue and history
   - Integration metadata

## Key Features

### Intelligent Prioritization
- Analyzes feedback against business requirements and standards
- Considers frequency and impact
- Scores feedback based on value-add potential

### Context-Aware Automation
- **Software Issues**: Generates code fixes and improvement plans
- **Physical Products**: Drafts letters, queries supplier databases, creates action plans
- **General Feedback**: Categorizes and routes appropriately

### Customizable Business Rules
- Define your business standards and requirements
- Set prioritization weights
- Configure automation behaviors
- Link to internal databases and systems

## Tech Stack

- **Backend**: Python 3.11+, FastAPI, SQLAlchemy, Pydantic
- **Frontend**: React, TypeScript, Tailwind CSS
- **Database**: PostgreSQL
- **LLM**: Anthropic Claude API (with local model support)
- **Deployment**: Docker, Docker Compose

## Quick Start

### Prerequisites
- Docker and Docker Compose installed
- (Optional) Anthropic API key for Claude
- (Optional) Ollama for local LLM

### 5-Minute Setup

1. **Start the services:**
```bash
# Using Make (recommended)
make up

# Or using docker-compose
docker-compose up -d
```

2. **Create your business:**
```bash
curl -X POST "http://localhost:8000/api/business/create" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "My Business",
    "email": "contact@mybusiness.com"
  }'
```

Save the `api_key` from the response!

3. **Embed the widget on your website:**
```html
<script src="http://localhost:8000/static/feedback-widget.js"></script>
<script>
  FeedbackWidget.init({
    apiKey: 'your-api-key-here',
    apiUrl: 'http://localhost:8000'
  });
</script>
```

4. **Test it:**
Open `frontend/widget/example.html` in your browser to see the widget in action!

### Full Documentation

- 📚 **[Quick Start Guide](docs/QUICKSTART.md)** - Detailed setup instructions
- 📖 **[API Documentation](docs/API.md)** - Complete API reference
- 🎯 **[Interactive API Docs](http://localhost:8000/docs)** - Swagger UI

### Configuration

The `.env` file is already configured for local development. To use Claude API:

1. Get your API key from https://console.anthropic.com/
2. Edit `.env` and set `ANTHROPIC_API_KEY=your-key-here`
3. Restart: `make restart`

For local LLM with Ollama:

```bash
# Start with Ollama included
make up-local

# Pull a model
docker exec -it feedback_agent_ollama ollama pull llama2

# Update .env
LLM_PROVIDER=local
```

## Usage

### For Businesses

1. **Deploy the Agent**
   - Configure business rules and priorities in the dashboard
   - Embed the feedback widget on your website
   - Link internal databases (optional)

2. **Manage Feedback**
   - View prioritized feedback in the dashboard
   - Review AI-generated responses before sending
   - Chat with the agent to refine rules

3. **Customize Automation**
   - Define when to generate code vs. draft letters
   - Set approval workflows
   - Configure database queries and integrations

### For Customers

Simply click the feedback widget on the business's website and share:
- Suggestions for improvements
- Bug reports
- Product quality issues
- General feedback

## Project Structure

```
adaptive-feedback-agent/
├── backend/
│   ├── app/
│   │   ├── core/           # Core business logic
│   │   ├── models/         # Database models
│   │   ├── routes/         # API endpoints
│   │   ├── services/       # Business services
│   │   ├── database.py     # Database connection
│   │   ├── config.py       # Configuration
│   │   └── main.py         # FastAPI application
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── widget/             # Embeddable feedback widget
│   └── dashboard/          # Business dashboard
├── docs/                   # Documentation
├── docker-compose.yml
└── README.md
```

## How It Works

### 1. Customer Submits Feedback

Customers use the embedded widget to submit feedback directly from your website.

### 2. AI Analysis

The system automatically:
- Extracts sentiment (positive/negative/neutral)
- Categorizes feedback type
- Identifies key themes and keywords
- Determines if it's software-related or product-related

### 3. Intelligent Prioritization

Feedback is scored based on:
- **Business Alignment** (40%): How well it matches your business rules
- **Frequency** (30%): How often similar feedback appears
- **Impact** (20%): Estimated business impact
- **Urgency** (10%): How quickly it needs attention

### 4. Automated Response Generation

Based on the feedback type, the AI automatically:

**For Software Issues:**
- Generates code fixes
- Creates technical improvement plans
- Suggests architecture changes

**For Product Issues:**
- Drafts customer response letters
- Queries supplier databases for context
- Creates investigation action plans

**For All Feedback:**
- Generates comprehensive action plans
- Identifies responsible teams
- Estimates timelines

### 5. Human Review & Approval

All automation tasks are queued for review:
- View AI-generated code with explanations
- Edit letter drafts before sending
- Approve/reject/modify suggestions
- Execute approved tasks

### 6. Continuous Learning

The system learns from:
- Your approval/rejection patterns
- Feedback frequency trends
- Business rule effectiveness
- Resolution success rates

## Use Cases

### Software Companies
- Automatically generate bug fixes
- Prioritize feature requests
- Track technical debt
- Improve product roadmap

### E-commerce
- Handle product quality complaints
- Identify supplier issues
- Draft customer responses
- Track improvement opportunities

### Service Businesses
- Categorize service feedback
- Prioritize operational improvements
- Generate response templates
- Monitor satisfaction trends

### SaaS Products
- Collect user suggestions
- Prioritize development work
- Generate code improvements
- Track feature requests

## Advanced Features

### Conversational Interface

Chat with the AI agent to:
```bash
curl -X POST "http://localhost:8000/api/chat/message" \
  -H "Content-Type: application/json" \
  -d '{
    "business_id": "your-business-id",
    "message": "What are the top 3 issues this week?"
  }'
```

### Database Integrations

Connect to internal databases to:
- Query supplier information
- Fetch customer history
- Access inventory data
- Pull analytics

### Custom Prioritization

Configure weights to match your priorities:
```bash
# Prioritize business alignment heavily
{
  "business_alignment": 0.6,
  "frequency": 0.2,
  "impact": 0.15,
  "urgency": 0.05
}
```

### Multiple LLM Support

Switch between:
- **Claude API**: Best quality, requires API key
- **Local Models**: Private, free, runs on your hardware
- **Mix**: Use different models for different tasks

## Development

### Project Structure

```
├── backend/               # FastAPI application
│   ├── app/
│   │   ├── core/         # Business logic
│   │   │   ├── llm_service.py          # LLM integration
│   │   │   ├── prioritization_service.py # Scoring engine
│   │   │   └── automation_service.py   # Task generation
│   │   ├── models/       # SQLAlchemy models
│   │   ├── routes/       # API endpoints
│   │   └── main.py       # App entry point
│   └── requirements.txt
├── frontend/
│   ├── widget/           # Embeddable JavaScript widget
│   └── dashboard/        # React dashboard
├── docs/                 # Documentation
└── docker-compose.yml    # Docker orchestration
```

### Running Tests

```bash
# Run backend tests
docker-compose exec backend pytest

# Run with coverage
docker-compose exec backend pytest --cov=app
```

### Development Workflow

```bash
# Start in development mode (auto-reload)
make up

# View logs
make logs

# Access database
make db-shell

# Access backend shell
make backend-shell

# Restart services
make restart
```

## Deployment

### Production Deployment

1. **Update environment variables:**
   - Set `ENVIRONMENT=production`
   - Set `DEBUG=False`
   - Use strong `SECRET_KEY`
   - Configure production database

2. **Deploy with Docker:**
```bash
docker-compose -f docker-compose.prod.yml up -d
```

3. **Set up reverse proxy (nginx):**
```nginx
server {
    listen 80;
    server_name feedback.yourdomain.com;

    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

4. **Enable HTTPS:**
```bash
certbot --nginx -d feedback.yourdomain.com
```

### Scaling

- **Horizontal scaling**: Deploy multiple backend containers
- **Database**: Use managed PostgreSQL (AWS RDS, GCP Cloud SQL)
- **Caching**: Add Redis for session management
- **CDN**: Serve widget through CDN
- **Load balancer**: Use nginx or AWS ALB

## Roadmap

- [ ] Email notifications for high-priority feedback
- [ ] Slack/Teams integration
- [ ] Custom webhook support
- [ ] Advanced analytics dashboard
- [ ] Multi-language support
- [ ] Mobile app for business owners
- [ ] Bulk import historical feedback
- [ ] A/B testing for automation effectiveness

## Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## License

MIT License - see LICENSE file for details

## Support

- 📖 **Documentation**: Check the `/docs` folder
- 🐛 **Bug Reports**: Open an issue on GitHub
- 💡 **Feature Requests**: Open an issue with the "enhancement" label
- 💬 **Questions**: Start a discussion on GitHub

## Acknowledgments

Built with:
- [FastAPI](https://fastapi.tiangolo.com/) - Modern Python web framework
- [Anthropic Claude](https://www.anthropic.com/) - AI model
- [React](https://react.dev/) - UI framework
- [PostgreSQL](https://www.postgresql.org/) - Database
- [Docker](https://www.docker.com/) - Containerization
