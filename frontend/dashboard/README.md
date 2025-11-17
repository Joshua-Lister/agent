# Business Dashboard

React-based dashboard for managing feedback, business rules, and automation tasks.

## Features

- 📊 **Analytics Dashboard**: View feedback statistics and trends
- 📝 **Feedback Management**: Review and prioritize customer feedback
- ⚙️ **Business Rules**: Configure rules for automatic prioritization
- 🤖 **Automation Queue**: Review and approve AI-generated tasks
- 💬 **Conversational Interface**: Chat with the AI agent
- 🔧 **Settings**: Configure prioritization weights and integrations

## Setup

1. Install dependencies:
```bash
npm install
```

2. Create `.env` file:
```
VITE_API_URL=http://localhost:8000
VITE_BUSINESS_ID=your-business-id
```

3. Run development server:
```bash
npm run dev
```

4. Build for production:
```bash
npm run build
```

## Project Structure

```
dashboard/
├── src/
│   ├── components/       # React components
│   ├── pages/           # Page components
│   ├── hooks/           # Custom hooks
│   ├── services/        # API services
│   ├── utils/           # Utilities
│   ├── App.jsx          # Main app component
│   └── main.jsx         # Entry point
├── public/              # Static assets
└── package.json
```

## Available Routes

- `/` - Dashboard overview
- `/feedback` - Feedback list
- `/feedback/:id` - Feedback details
- `/rules` - Business rules management
- `/automation` - Automation tasks queue
- `/chat` - Conversational interface
- `/settings` - Business settings
