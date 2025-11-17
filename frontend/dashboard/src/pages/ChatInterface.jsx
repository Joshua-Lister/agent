/**
 * Chat Interface Page - Conversational interface with the AI agent
 */
import React from 'react';

export default function ChatInterface() {
  return (
    <div className="bg-white rounded-lg shadow p-6">
      <h1 className="text-2xl font-bold text-gray-900 mb-4">Chat with AI Agent</h1>
      <p className="text-gray-600">
        Have a conversation with the AI agent to manage feedback, configure rules, and get insights.
      </p>
      <div className="mt-8 text-center text-gray-500">
        <p>Full implementation coming soon...</p>
        <p className="text-sm mt-2">You will be able to:</p>
        <ul className="text-sm mt-2 space-y-1">
          <li>• Ask questions about your feedback</li>
          <li>• Request priority recalculations</li>
          <li>• Get AI insights and recommendations</li>
          <li>• Configure business rules conversationally</li>
          <li>• View analytics and trends</li>
        </ul>
      </div>
    </div>
  );
}
