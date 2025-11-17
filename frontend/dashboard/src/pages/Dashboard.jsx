/**
 * Dashboard Overview Page
 */
import React, { useEffect, useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { dashboardAPI, chatAPI } from '../services/api';

const BUSINESS_ID = import.meta.env.VITE_BUSINESS_ID || 'demo-business-id';

function StatCard({ title, value, subtitle, icon }) {
  return (
    <div className="bg-white rounded-lg shadow p-6">
      <div className="flex items-center justify-between mb-2">
        <h3 className="text-gray-600 text-sm font-medium">{title}</h3>
        <span className="text-2xl">{icon}</span>
      </div>
      <div className="text-3xl font-bold text-gray-900">{value}</div>
      {subtitle && <div className="text-sm text-gray-500 mt-1">{subtitle}</div>}
    </div>
  );
}

function FeedbackItem({ feedback }) {
  const priorityColor =
    feedback.priority_score >= 75 ? 'text-red-600' :
    feedback.priority_score >= 50 ? 'text-yellow-600' :
    'text-green-600';

  return (
    <div className="border-b border-gray-200 py-4 last:border-0">
      <div className="flex items-start justify-between">
        <div className="flex-1">
          <h4 className="font-medium text-gray-900">{feedback.title}</h4>
          <div className="flex items-center space-x-3 mt-1 text-sm text-gray-600">
            <span className="px-2 py-1 bg-gray-100 rounded text-xs">
              {feedback.category}
            </span>
            <span>{new Date(feedback.created_at).toLocaleDateString()}</span>
          </div>
        </div>
        <div className="text-right ml-4">
          <div className={`text-2xl font-bold ${priorityColor}`}>
            {feedback.priority_score.toFixed(0)}
          </div>
          <div className="text-xs text-gray-500">Priority</div>
        </div>
      </div>
    </div>
  );
}

function InsightPanel() {
  const { data: insight, isLoading } = useQuery({
    queryKey: ['quick-insight', BUSINESS_ID],
    queryFn: () => chatAPI.getQuickInsight(BUSINESS_ID),
  });

  if (isLoading) {
    return (
      <div className="bg-gradient-to-r from-indigo-50 to-purple-50 rounded-lg p-6 animate-pulse">
        <div className="h-4 bg-gray-200 rounded w-3/4 mb-4"></div>
        <div className="h-4 bg-gray-200 rounded w-1/2"></div>
      </div>
    );
  }

  if (!insight?.data) return null;

  return (
    <div className="bg-gradient-to-r from-indigo-50 to-purple-50 rounded-lg p-6 border border-indigo-100">
      <div className="flex items-start space-x-3">
        <span className="text-3xl">💡</span>
        <div className="flex-1">
          <h3 className="font-semibold text-indigo-900 mb-2">AI Insight</h3>
          <p className="text-gray-700 leading-relaxed mb-4">
            {insight.data.insight}
          </p>
          {insight.data.action_items && insight.data.action_items.length > 0 && (
            <div>
              <h4 className="font-medium text-gray-900 mb-2">Suggested Actions:</h4>
              <ul className="space-y-1">
                {insight.data.action_items.map((item, index) => (
                  <li key={index} className="text-sm text-gray-700 flex items-start">
                    <span className="text-indigo-600 mr-2">→</span>
                    {item}
                  </li>
                ))}
              </ul>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

export default function Dashboard() {
  const { data: stats, isLoading } = useQuery({
    queryKey: ['dashboard-stats', BUSINESS_ID],
    queryFn: () => dashboardAPI.getStats(BUSINESS_ID, 30),
  });

  const { data: topPriority } = useQuery({
    queryKey: ['top-priority', BUSINESS_ID],
    queryFn: () => dashboardAPI.getTopPriority(BUSINESS_ID, 5),
  });

  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-center">
          <div className="text-4xl mb-4">⏳</div>
          <div className="text-gray-600">Loading dashboard...</div>
        </div>
      </div>
    );
  }

  const statsData = stats?.data || {};
  const topItems = topPriority?.data?.items || [];

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-3xl font-bold text-gray-900">Dashboard</h1>
        <p className="text-gray-600 mt-1">
          Overview of your customer feedback and automation tasks
        </p>
      </div>

      {/* AI Insight */}
      <InsightPanel />

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <StatCard
          title="Total Feedback"
          value={statsData.total_feedback || 0}
          icon="📊"
        />
        <StatCard
          title="New Feedback"
          value={statsData.new_feedback || 0}
          subtitle="Awaiting review"
          icon="🆕"
        />
        <StatCard
          title="In Progress"
          value={statsData.in_progress || 0}
          subtitle="Being addressed"
          icon="⚙️"
        />
        <StatCard
          title="Pending Tasks"
          value={statsData.pending_tasks || 0}
          subtitle="Awaiting approval"
          icon="🤖"
        />
      </div>

      {/* Category Breakdown */}
      {statsData.feedback_by_category && Object.keys(statsData.feedback_by_category).length > 0 && (
        <div className="bg-white rounded-lg shadow p-6">
          <h2 className="text-xl font-semibold text-gray-900 mb-4">
            Feedback by Category
          </h2>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            {Object.entries(statsData.feedback_by_category).map(([category, count]) => (
              <div key={category} className="text-center p-4 bg-gray-50 rounded">
                <div className="text-2xl font-bold text-indigo-600">{count}</div>
                <div className="text-sm text-gray-600 mt-1 capitalize">
                  {category.replace('_', ' ')}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Top Priority Feedback */}
      <div className="bg-white rounded-lg shadow p-6">
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-xl font-semibold text-gray-900">
            Top Priority Feedback
          </h2>
          <a
            href="/feedback"
            className="text-indigo-600 hover:text-indigo-700 text-sm font-medium"
          >
            View All →
          </a>
        </div>
        {topItems.length > 0 ? (
          <div className="space-y-2">
            {topItems.map((item) => (
              <FeedbackItem key={item.id} feedback={item} />
            ))}
          </div>
        ) : (
          <div className="text-center py-8 text-gray-500">
            No pending feedback items
          </div>
        )}
      </div>

      {/* Recent Activity */}
      {statsData.recent_feedback && statsData.recent_feedback.length > 0 && (
        <div className="bg-white rounded-lg shadow p-6">
          <h2 className="text-xl font-semibold text-gray-900 mb-4">
            Recent Feedback
          </h2>
          <div className="space-y-3">
            {statsData.recent_feedback.slice(0, 5).map((item) => (
              <div key={item.id} className="flex items-center justify-between text-sm">
                <div className="flex items-center space-x-3">
                  <span className="px-2 py-1 bg-gray-100 rounded text-xs">
                    {item.category}
                  </span>
                  <span className="text-gray-900">{item.title}</span>
                </div>
                <span className="text-gray-500">
                  {new Date(item.created_at).toLocaleDateString()}
                </span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
