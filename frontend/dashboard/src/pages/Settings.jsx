/**
 * Settings Page - Business configuration and settings
 */
import React from 'react';

export default function Settings() {
  return (
    <div className="bg-white rounded-lg shadow p-6">
      <h1 className="text-2xl font-bold text-gray-900 mb-4">Settings</h1>
      <p className="text-gray-600">
        Configure your business profile, API keys, prioritization weights, and integrations.
      </p>
      <div className="mt-8 text-center text-gray-500">
        <p>Full implementation coming soon...</p>
        <p className="text-sm mt-2">Settings will include:</p>
        <ul className="text-sm mt-2 space-y-1">
          <li>• Business profile information</li>
          <li>• API key management</li>
          <li>• Prioritization weight configuration</li>
          <li>• Database integrations</li>
          <li>• LLM provider selection (Claude/Local)</li>
          <li>• Automation settings</li>
        </ul>
      </div>
    </div>
  );
}
