export type Classification = 
  | 'Stable Passing Test'
  | 'Suspected Flaky Test'
  | 'Consistently Failing Test'
  | 'Insufficient Data'
  | 'Not Executed';

export type ExecutionStatus = 'passed' | 'failed' | 'interrupted' | 'error' | 'skipped';

export interface Project {
  id: string;
  project_name: string;
  original_filename: string;
  extracted_path: string;
  detected_language: string;
  detected_framework: string;
  upload_status: string;
  created_at: string;
  test_file_count: number;
  total_test_cases: number;
}

export interface ProjectDetail extends Project {
  test_files: string[];
  structure_summary: {
    dependency_files: string[];
    test_directories: string[];
    available_test_commands: string[];
    analysis_message: string;
    is_supported: boolean;
  };
}

export interface TestCase {
  id: string;
  project_id: string;
  test_name: string;
  test_file: string;
  framework: string;
  created_at: string;
}

export interface TestExecution {
  id: string;
  session_id: string;
  test_case_id: string;
  test_name?: string;
  test_file?: string;
  execution_number: number;
  status: ExecutionStatus;
  duration: number;
  error_message?: string;
  stdout?: string;
  stderr?: string;
  executed_at: string;
}

export interface TestRunHistoryItem {
  run_number: number;
  status: ExecutionStatus;
  duration: number;
  error_message?: string;
}

export interface TestAnalysis {
  id: string;
  session_id: string;
  test_case_id: string;
  test_name: string;
  test_file: string;
  classification: Classification;
  failure_rate: number;
  average_duration: number;
  duration_variation: number;
  possible_reason?: string;
  suggested_investigation?: string;
  anomaly_score: number;
  analyzed_at: string;
  total_runs: number;
  passed_runs: number;
  failed_runs: number;
  run_history: TestRunHistoryItem[];
}

export interface TestingSession {
  id: string;
  project_id: string;
  repetition_count: number;
  session_status: 'pending' | 'running' | 'completed' | 'failed' | 'cancelled';
  total_tests: number;
  completed_tests: number;
  started_at?: string;
  completed_at?: string;
  progress_percentage: number;
  passed_count: number;
  failed_count: number;
  flaky_count: number;
}

export interface SessionAnalysis {
  session_id: string;
  project_id: string;
  project_name: string;
  total_test_cases: number;
  total_executions: number;
  stable_count: number;
  flaky_count: number;
  consistently_failing_count: number;
  insufficient_data_count: number;
  not_executed_count: number;
  flaky_rate: number;
  analyses: TestAnalysis[];
}

export interface DashboardStats {
  total_projects: number;
  total_testing_sessions: number;
  total_test_cases: number;
  total_test_executions: number;
  stable_tests: number;
  suspected_flaky_tests: number;
  consistently_failed_tests: number;
  insufficient_data_tests: number;
}

export interface DashboardData {
  stats: DashboardStats;
  execution_distribution: {
    passed: number;
    failed: number;
    interrupted: number;
    other: number;
  };
  classification_distribution: {
    name: string;
    count: number;
    color: string;
  }[];
  duration_comparisons: {
    test_name: string;
    avg_duration: number;
    max_duration: number;
    min_duration: number;
  }[];
  history_trends: {
    session_id: string;
    session_date: string;
    passed: number;
    failed: number;
    flaky: number;
  }[];
  recent_sessions: {
    id: string;
    project_id: string;
    project_name: string;
    framework: string;
    repetition_count: number;
    status: string;
    total_tests: number;
    flaky_count: number;
    failed_count: number;
    started_at?: string;
    completed_at?: string;
  }[];
}
