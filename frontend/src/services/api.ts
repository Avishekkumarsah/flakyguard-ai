import {
  Project,
  ProjectDetail,
  TestingSession,
  SessionAnalysis,
  DashboardData,
  TestExecution,
  TestCase
} from '../types';

const API_BASE = '/api';

export class ApiError extends Error {
  status: number;
  constructor(message: string, status: number) {
    super(message);
    this.status = status;
  }
}

async function request<T>(endpoint: string, options: RequestInit = {}): Promise<T> {
  const url = `${API_BASE}${endpoint}`;
  const headers = new Headers(options.headers || {});
  
  if (!(options.body instanceof FormData) && !headers.has('Content-Type')) {
    headers.set('Content-Type', 'application/json');
  }

  let response: Response;
  try {
    response = await fetch(url, {
      ...options,
      headers,
    });
  } catch (err: any) {
    throw new ApiError(
      'Cannot connect to backend server. Please verify that the backend is running on port 8001 (run "python run.py").',
      0
    );
  }

  let text = '';
  try {
    text = await response.text();
  } catch {
    text = '';
  }

  let data: any = null;
  try {
    data = text ? JSON.parse(text) : null;
  } catch {
    data = null;
  }

  if (!response.ok) {
    let errorDetail = data?.detail || data?.message || (text && !text.includes('<!DOCTYPE') && !text.includes('<html') ? text : '') || response.statusText;
    if (!errorDetail || response.status === 500 || response.status === 502 || response.status === 504) {
      errorDetail = 'Backend server is unreachable or encountering errors. Please ensure PostgreSQL (port 5433) and the backend (port 8001) are running.';
    }
    throw new ApiError(errorDetail, response.status);
  }

  return data as T;
}

export const api = {
  // Dashboard
  getDashboardStats: () => request<DashboardData>('/dashboard/stats'),

  // Projects
  uploadProject: async (file: File): Promise<Project> => {
    const formData = new FormData();
    formData.append('file', file);
    return request<Project>('/projects/upload', {
      method: 'POST',
      body: formData,
    });
  },

  getProjects: () => request<Project[]>('/projects'),

  getProject: (projectId: string) => request<ProjectDetail>(`/projects/${projectId}`),

  getProjectTests: (projectId: string) => 
    request<{
      project_id: string;
      language: string;
      framework: string;
      total_test_files: number;
      total_test_cases: number;
      test_cases: TestCase[];
      message: string;
    }>(`/projects/${projectId}/tests`),

  // Test Runs
  startTestRun: (projectId: string, repetitionCount: number = 10) =>
    request<TestingSession>(`/projects/${projectId}/test-runs`, {
      method: 'POST',
      body: JSON.stringify({ repetition_count: repetitionCount }),
    }),

  getTestRun: (runId: string) => request<TestingSession>(`/test-runs/${runId}`),

  cancelTestRun: (runId: string) =>
    request<{ message: string; session_id: string }>(`/test-runs/${runId}/cancel`, {
      method: 'POST',
    }),

  getProjectHistory: (projectId: string) => request<any[]>(`/projects/${projectId}/history`),

  getTestRunResults: (runId: string) => request<TestExecution[]>(`/test-runs/${runId}/results`),

  // AI Analysis
  getSessionAnalysis: (runId: string) => request<SessionAnalysis>(`/test-runs/${runId}/analysis`),

  getTestHistory: (testId: string) => request<any>(`/tests/${testId}/history`),

  getTestAnalysis: (testId: string) => request<any>(`/tests/${testId}/analysis`),

  // Reports
  getReportUrl: (runId: string) => `${API_BASE}/test-runs/${runId}/report`,
};
