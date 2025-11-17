/**
 * API Service for Feedback Agent Dashboard
 */
import axios from 'axios';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

// Create axios instance
const api = axios.create({
  baseURL: `${API_URL}/api`,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Feedback API
export const feedbackAPI = {
  getAll: (businessId, params = {}) =>
    api.get(`/feedback/business/${businessId}/all`, { params }),

  getById: (feedbackId) =>
    api.get(`/feedback/${feedbackId}`),

  updateStatus: (feedbackId, status, resolution = null) =>
    api.put(`/feedback/${feedbackId}/status`, { status, resolution }),
};

// Business API
export const businessAPI = {
  get: (businessId) =>
    api.get(`/business/${businessId}`),

  create: (data) =>
    api.post('/business/create', data),

  updateWeights: (businessId, weights) =>
    api.put(`/business/${businessId}/weights`, weights),

  getRules: (businessId, activeOnly = true) =>
    api.get(`/business/${businessId}/rules`, { params: { active_only: activeOnly } }),

  createRule: (businessId, ruleData) =>
    api.post(`/business/${businessId}/rules`, ruleData),

  updateRule: (ruleId, ruleData) =>
    api.put(`/business/rules/${ruleId}`, ruleData),

  deleteRule: (ruleId) =>
    api.delete(`/business/rules/${ruleId}`),
};

// Automation API
export const automationAPI = {
  getFeedbackTasks: (feedbackId) =>
    api.get(`/automation/feedback/${feedbackId}/tasks`),

  getPendingTasks: (params = {}) =>
    api.get('/automation/tasks/pending', { params }),

  getTask: (taskId) =>
    api.get(`/automation/tasks/${taskId}`),

  approveTask: (taskId, approvedBy) =>
    api.post(`/automation/tasks/${taskId}/approve`, { approved_by: approvedBy }),

  rejectTask: (taskId, reason) =>
    api.post(`/automation/tasks/${taskId}/reject`, { reason }),

  executeTask: (taskId) =>
    api.post(`/automation/tasks/${taskId}/execute`),
};

// Dashboard API
export const dashboardAPI = {
  getStats: (businessId, days = 30) =>
    api.get(`/dashboard/${businessId}/stats`, { params: { days } }),

  getTopPriority: (businessId, limit = 10) =>
    api.get(`/dashboard/${businessId}/top-priority`, { params: { limit } }),

  getTrends: (businessId, days = 30) =>
    api.get(`/dashboard/${businessId}/trends`, { params: { days } }),
};

// Chat API
export const chatAPI = {
  sendMessage: (businessId, message, conversationHistory = []) =>
    api.post('/chat/message', {
      business_id: businessId,
      message,
      conversation_history: conversationHistory,
    }),

  getQuickInsight: (businessId) =>
    api.post('/chat/quick-insight', { business_id: businessId }),
};

export default api;
