-- Database initialization script for AI-Based Flaky Test Detection System
-- PostgreSQL 16+

CREATE TABLE IF NOT EXISTS projects (
    id VARCHAR(36) PRIMARY KEY,
    project_name VARCHAR(255) NOT NULL,
    original_filename VARCHAR(255) NOT NULL,
    extracted_path VARCHAR(512) NOT NULL,
    detected_language VARCHAR(50) DEFAULT 'unknown',
    detected_framework VARCHAR(50) DEFAULT 'unknown',
    upload_status VARCHAR(50) DEFAULT 'uploaded',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_projects_created_at ON projects(created_at DESC);

CREATE TABLE IF NOT EXISTS testing_sessions (
    id VARCHAR(36) PRIMARY KEY,
    project_id VARCHAR(36) NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    repetition_count INTEGER NOT NULL DEFAULT 10,
    session_status VARCHAR(50) NOT NULL DEFAULT 'pending',
    total_tests INTEGER NOT NULL DEFAULT 0,
    completed_tests INTEGER NOT NULL DEFAULT 0,
    started_at TIMESTAMP WITH TIME ZONE,
    completed_at TIMESTAMP WITH TIME ZONE
);

CREATE INDEX IF NOT EXISTS idx_sessions_project_id ON testing_sessions(project_id);
CREATE INDEX IF NOT EXISTS idx_sessions_started_at ON testing_sessions(started_at DESC);

CREATE TABLE IF NOT EXISTS test_cases (
    id VARCHAR(36) PRIMARY KEY,
    project_id VARCHAR(36) NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    test_name VARCHAR(512) NOT NULL,
    test_file VARCHAR(512) NOT NULL,
    framework VARCHAR(50) NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT uq_project_test UNIQUE(project_id, test_name, test_file)
);

CREATE INDEX IF NOT EXISTS idx_test_cases_project_id ON test_cases(project_id);

CREATE TABLE IF NOT EXISTS test_executions (
    id VARCHAR(36) PRIMARY KEY,
    session_id VARCHAR(36) NOT NULL REFERENCES testing_sessions(id) ON DELETE CASCADE,
    test_case_id VARCHAR(36) NOT NULL REFERENCES test_cases(id) ON DELETE CASCADE,
    execution_number INTEGER NOT NULL,
    status VARCHAR(50) NOT NULL,
    duration DOUBLE PRECISION DEFAULT 0.0,
    error_message TEXT,
    stdout TEXT,
    stderr TEXT,
    executed_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_executions_session_id ON test_executions(session_id);
CREATE INDEX IF NOT EXISTS idx_executions_test_case_id ON test_executions(test_case_id);
CREATE INDEX IF NOT EXISTS idx_executions_session_test ON test_executions(session_id, test_case_id);

CREATE TABLE IF NOT EXISTS test_analyses (
    id VARCHAR(36) PRIMARY KEY,
    session_id VARCHAR(36) NOT NULL REFERENCES testing_sessions(id) ON DELETE CASCADE,
    test_case_id VARCHAR(36) NOT NULL REFERENCES test_cases(id) ON DELETE CASCADE,
    classification VARCHAR(50) NOT NULL,
    failure_rate DOUBLE PRECISION DEFAULT 0.0,
    average_duration DOUBLE PRECISION DEFAULT 0.0,
    duration_variation DOUBLE PRECISION DEFAULT 0.0,
    possible_reason TEXT,
    suggested_investigation TEXT,
    anomaly_score DOUBLE PRECISION DEFAULT 0.0,
    analyzed_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT uq_session_test_analysis UNIQUE(session_id, test_case_id)
);

CREATE INDEX IF NOT EXISTS idx_analyses_session_id ON test_analyses(session_id);
CREATE INDEX IF NOT EXISTS idx_analyses_test_case_id ON test_analyses(test_case_id);
