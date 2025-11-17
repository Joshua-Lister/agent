/**
 * Feedback List Page - Shows all feedback with filtering and sorting
 */
import React from 'react';

export default function FeedbackList() {
  return (
    <div className="bg-white rounded-lg shadow p-6">
      <h1 className="text-2xl font-bold text-gray-900 mb-4">Feedback Management</h1>
      <p className="text-gray-600">
        View and manage all customer feedback. Filter by category, status, and priority.
      </p>
      <div className="mt-8 text-center text-gray-500">
        <p>Full implementation coming soon...</p>
        <p className="text-sm mt-2">This page will include:</p>
        <ul className="text-sm mt-2 space-y-1">
          <li>• Filterable feedback list</li>
          <li>• Sortable columns</li>
          <li>• Status updates</li>
          <li>• Detailed feedback view</li>
        </ul>
      </div>
    </div>
  );
}
