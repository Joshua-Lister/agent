/**
 * Business Rules Page - Manage business rules for prioritization
 */
import React from 'react';

export default function BusinessRules() {
  return (
    <div className="bg-white rounded-lg shadow p-6">
      <h1 className="text-2xl font-bold text-gray-900 mb-4">Business Rules</h1>
      <p className="text-gray-600">
        Configure business requirements and standards that guide feedback prioritization.
      </p>
      <div className="mt-8 text-center text-gray-500">
        <p>Full implementation coming soon...</p>
        <p className="text-sm mt-2">This page will include:</p>
        <ul className="text-sm mt-2 space-y-1">
          <li>• Create and edit business rules</li>
          <li>• Set priority weights</li>
          <li>• Mark critical rules</li>
          <li>• Define keywords for matching</li>
          <li>• Activate/deactivate rules</li>
        </ul>
      </div>
    </div>
  );
}
