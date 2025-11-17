/**
 * Main App Component
 */
import React from 'react';
import { BrowserRouter, Routes, Route, Link } from 'react-router-dom';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';

// Pages (simplified - would be separate files)
import Dashboard from './pages/Dashboard';
import FeedbackList from './pages/FeedbackList';
import AutomationQueue from './pages/AutomationQueue';
import BusinessRules from './pages/BusinessRules';
import ChatInterface from './pages/ChatInterface';
import Settings from './pages/Settings';

// Create a client
const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      refetchOnWindowFocus: false,
      retry: 1,
    },
  },
});

function Navigation() {
  const navItems = [
    { path: '/', label: '📊 Dashboard' },
    { path: '/feedback', label: '📝 Feedback' },
    { path: '/automation', label: '🤖 Automation' },
    { path: '/rules', label: '⚙️ Rules' },
    { path: '/chat', label: '💬 Chat' },
    { path: '/settings', label: '🔧 Settings' },
  ];

  return (
    <nav className="bg-indigo-600 text-white">
      <div className="container mx-auto px-4">
        <div className="flex items-center justify-between py-4">
          <div className="flex items-center space-x-2">
            <span className="text-2xl">🎯</span>
            <h1 className="text-xl font-bold">Feedback Agent</h1>
          </div>
          <div className="flex space-x-1">
            {navItems.map((item) => (
              <Link
                key={item.path}
                to={item.path}
                className="px-4 py-2 rounded hover:bg-indigo-700 transition"
              >
                {item.label}
              </Link>
            ))}
          </div>
        </div>
      </div>
    </nav>
  );
}

function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <BrowserRouter>
        <div className="min-h-screen bg-gray-50">
          <Navigation />
          <main className="container mx-auto px-4 py-8">
            <Routes>
              <Route path="/" element={<Dashboard />} />
              <Route path="/feedback" element={<FeedbackList />} />
              <Route path="/automation" element={<AutomationQueue />} />
              <Route path="/rules" element={<BusinessRules />} />
              <Route path="/chat" element={<ChatInterface />} />
              <Route path="/settings" element={<Settings />} />
            </Routes>
          </main>
        </div>
      </BrowserRouter>
    </QueryClientProvider>
  );
}

export default App;
