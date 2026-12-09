import React, { useEffect, useState } from 'react';
import { useParams, Link, useNavigate } from 'react-router-dom';
import {
  Repeat,
  CheckCircle2,
  AlertTriangle,
  XCircle,
  Clock,
  Download,
  Ban,
  ArrowLeft,
  ChevronRight,
  RefreshCw,
  Loader2,
  FileText,
  Activity,
  Layers,
  Sparkles
} from 'lucide-react';
import { api } from '../services/api';
import { TestingSession, SessionAnalysis, TestAnalysis } from '../types';

export const TestingResultsPage: React.FC = () => {
  const { sessionId } = useParams<{ sessionId: string }>();
  const navigate = useNavigate();

  const [session, setSession] = useState<TestingSession | null>(null);
  const [analysis, setAnalysis] = useState<SessionAnalysis | null>(null);
  const [loading, setLoading] = useState(true);
  const [cancelling, setCancelling] = useState(false);
  const [activeTab, setActiveTab] = useState<'all' | 'flaky' | 'failing' | 'stable'>('all');
  const [error, setError] = useState<string | null>(null);

  const fetchStatus = async () => {
    if (!sessionId) return;
    try {
      const s = await api.getTestRun(sessionId);
      setSession(s);

      if (s.session_status === 'completed') {
        const a = await api.getSessionAnalysis(sessionId);
        setAnalysis(a);
      }
    } catch (err: any) {
      setError(err.message || 'Error tracking test execution.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchStatus();
    // Poll every 1.5 seconds if session is running or pending
    const interval = setInterval(() => {
      if (session?.session_status === 'running' || session?.session_status === 'pending' || !session) {
        fetchStatus();
      }
    }, 1500);

    return () => clearInterval(interval);
  }, [sessionId, session?.session_status]);

  const handleCancel = async () => {
    if (!sessionId) return;
    try {
      setCancelling(true);
      await api.cancelTestRun(sessionId);
      await fetchStatus();
    } catch (err: any) {
      setError(err.message || 'Failed to cancel session.');
    } finally {
      setCancelling(false);
    }
  };

  if (loading && !session) {
    return (
      <div className="flex flex-col items-center justify-center h-96 space-y-4">
        <Loader2 className="w-8 h-8 text-blue-500 animate-spin" />
        <p className="text-slate-400 text-sm">Connecting to session execution pipeline...</p>
      </div>
    );
  }

  if (error && !session) {
    return (
      <div className="p-6 rounded-xl bg-red-500/10 border border-red-500/30 text-red-300">
        <div className="flex items-center space-x-3">
          <AlertTriangle className="w-6 h-6 text-red-400 shrink-0" />
          <span>{error}</span>
        </div>
      </div>
    );
  }

  const isRunning = session?.session_status === 'running' || session?.session_status === 'pending';
  const isCompleted = session?.session_status === 'completed';

  const analysesList = analysis?.analyses || [];
  const flakyList = analysesList.filter(a => a.classification === 'Suspected Flaky Test');
  const failingList = analysesList.filter(a => a.classification === 'Consistently Failing Test');
  const stableList = analysesList.filter(a => a.classification === 'Stable Passing Test');

  const filteredTests = activeTab === 'flaky'
    ? flakyList
    : activeTab === 'failing'
    ? failingList
    : activeTab === 'stable'
    ? stableList
    : analysesList;

  return (
    <div className="space-y-8">
      {/* Top Breadcrumb & Control Bar */}
      <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
        <div>
          <button
            onClick={() => navigate('/')}
            className="inline-flex items-center gap-1.5 text-xs text-slate-400 hover:text-slate-200 transition mb-2"
          >
            <ArrowLeft className="w-3.5 h-3.5" />
            <span>Dashboard</span>
          </button>
          <div className="flex items-center space-x-3">
            <h2 className="text-2xl font-bold text-white tracking-tight">Testing Session Results</h2>
            <span
              className={`text-xs px-2.5 py-0.5 rounded-full font-medium ${
                isRunning
                  ? 'bg-blue-500/20 text-blue-400 border border-blue-500/30 animate-pulse'
                  : isCompleted
                  ? 'bg-emerald-500/20 text-emerald-400 border border-emerald-500/30'
                  : session?.session_status === 'cancelled'
                  ? 'bg-slate-500/20 text-slate-400 border border-slate-500/30'
                  : 'bg-red-500/20 text-red-400 border border-red-500/30'
              }`}
            >
              {session?.session_status.toUpperCase()}
            </span>
          </div>
          <p className="text-xs font-mono text-slate-400 mt-1">
            Session ID: {session?.id} • {session?.repetition_count} Repetitions
          </p>
        </div>

        <div className="flex items-center space-x-3">
          {isRunning && (
            <button
              onClick={handleCancel}
              disabled={cancelling}
              className="flex items-center gap-2 px-3.5 py-2 rounded-xl bg-red-600/20 hover:bg-red-600/30 text-red-400 text-xs font-semibold border border-red-500/30 transition disabled:opacity-50"
            >
              <Ban className="w-4 h-4" />
              <span>{cancelling ? 'Cancelling...' : 'Cancel Test Run'}</span>
            </button>
          )}

          {isCompleted && (
            <a
              href={api.getReportUrl(sessionId!)}
              target="_blank"
              rel="noreferrer"
              className="flex items-center gap-2 px-4 py-2 rounded-xl bg-blue-600 hover:bg-blue-500 text-white text-xs font-semibold shadow-lg shadow-blue-500/20 transition"
            >
              <Download className="w-4 h-4" />
              <span>Download PDF Report</span>
            </a>
          )}
        </div>
      </div>

      {/* Progress / Status Header Card */}
      <div className="p-6 rounded-2xl bg-slate-900 border border-slate-800 space-y-4">
        <div className="flex items-center justify-between text-xs">
          <div className="flex items-center space-x-2">
            <Repeat className={`w-4 h-4 ${isRunning ? 'text-blue-400 animate-spin' : 'text-slate-400'}`} />
            <span className="font-semibold text-slate-200">
              {isRunning
                ? `Executing cycle: ${session?.completed_tests || 0} of ${session?.total_tests || 0} test cases completed`
                : isCompleted
                ? `Session completed successfully (${session?.repetition_count} repetitions executed)`
                : `Session ${session?.session_status}`}
            </span>
          </div>
          <span className="font-mono text-blue-400 font-bold">{session?.progress_percentage || 0}%</span>
        </div>

        {/* Progress Bar */}
        <div className="w-full h-3 rounded-full bg-slate-950 overflow-hidden border border-slate-800">
          <div
            className={`h-full transition-all duration-500 ${
              isCompleted
                ? 'bg-emerald-500'
                : session?.session_status === 'cancelled'
                ? 'bg-slate-600'
                : 'bg-blue-500'
            }`}
            style={{ width: `${Math.min(100, session?.progress_percentage || 0)}%` }}
          />
        </div>

        {isRunning && (
          <p className="text-xs text-slate-400 flex items-center gap-1.5 animate-pulse">
            <Sparkles className="w-3.5 h-3.5 text-blue-400" />
            Automatic repetitions in progress in backend container. Outcomes and execution durations are being collected...
          </p>
        )}

        {session?.session_status === 'failed' && (
          <div className="p-4 rounded-xl bg-red-500/10 border border-red-500/30 text-red-300 text-xs flex items-start space-x-3">
            <XCircle className="w-5 h-5 text-red-400 shrink-0 mt-0.5" />
            <div className="space-y-1">
              <p className="font-semibold text-white">Execution Session Could Not Complete</p>
              <p>
                The test runner could not start or complete tests for this session. This happens if the project framework was not recognized, if test dependencies could not be resolved, or if the project has no discovered test cases.
              </p>
              <div className="pt-2">
                <button
                  onClick={() => navigate(`/projects/${session.project_id}`)}
                  className="px-3 py-1.5 rounded-lg bg-red-500/20 hover:bg-red-500/30 text-white font-medium transition"
                >
                  View Project Details & Discovered Tests
                </button>
              </div>
            </div>
          </div>
        )}
      </div>

      {/* Summary KPI Cards */}
      {isCompleted && analysis && (
        <div className="grid grid-cols-2 md:grid-cols-5 gap-4">
          <div className="p-4 rounded-xl bg-slate-900 border border-slate-800">
            <span className="text-[11px] font-semibold text-slate-400 uppercase tracking-wider">Total Tests</span>
            <p className="text-2xl font-bold text-white mt-1">{analysis.total_test_cases}</p>
          </div>
          <div className="p-4 rounded-xl bg-emerald-500/10 border border-emerald-500/30">
            <span className="text-[11px] font-semibold text-emerald-400 uppercase tracking-wider">Stable Passing</span>
            <p className="text-2xl font-bold text-emerald-400 mt-1">{analysis.stable_count}</p>
          </div>
          <div className="p-4 rounded-xl bg-amber-500/10 border border-amber-500/30">
            <span className="text-[11px] font-semibold text-amber-400 uppercase tracking-wider">Suspected Flaky</span>
            <p className="text-2xl font-bold text-amber-400 mt-1">{analysis.flaky_count}</p>
          </div>
          <div className="p-4 rounded-xl bg-red-500/10 border border-red-500/30">
            <span className="text-[11px] font-semibold text-red-400 uppercase tracking-wider">Consistently Failing</span>
            <p className="text-2xl font-bold text-red-400 mt-1">{analysis.consistently_failing_count}</p>
          </div>
          <div className="p-4 rounded-xl bg-slate-900 border border-slate-800">
            <span className="text-[11px] font-semibold text-slate-400 uppercase tracking-wider">Total Executions</span>
            <p className="text-2xl font-bold text-slate-200 mt-1">{analysis.total_executions}</p>
          </div>
        </div>
      )}

      {/* Test Results Filter Tabs */}
      {isCompleted && (
        <div className="space-y-4">
          <div className="flex items-center space-x-2 border-b border-slate-800 pb-3">
            <button
              onClick={() => setActiveTab('all')}
              className={`px-3 py-1.5 rounded-lg text-xs font-semibold transition ${
                activeTab === 'all'
                  ? 'bg-blue-600/20 text-blue-400 border border-blue-500/30'
                  : 'text-slate-400 hover:text-slate-200'
              }`}
            >
              All Tests ({analysesList.length})
            </button>
            <button
              onClick={() => setActiveTab('flaky')}
              className={`px-3 py-1.5 rounded-lg text-xs font-semibold transition ${
                activeTab === 'flaky'
                  ? 'bg-amber-500/20 text-amber-400 border border-amber-500/30'
                  : 'text-slate-400 hover:text-slate-200'
              }`}
            >
              Suspected Flaky ({flakyList.length})
            </button>
            <button
              onClick={() => setActiveTab('failing')}
              className={`px-3 py-1.5 rounded-lg text-xs font-semibold transition ${
                activeTab === 'failing'
                  ? 'bg-red-500/20 text-red-400 border border-red-500/30'
                  : 'text-slate-400 hover:text-slate-200'
              }`}
            >
              Consistently Failing ({failingList.length})
            </button>
            <button
              onClick={() => setActiveTab('stable')}
              className={`px-3 py-1.5 rounded-lg text-xs font-semibold transition ${
                activeTab === 'stable'
                  ? 'bg-emerald-500/20 text-emerald-400 border border-emerald-500/30'
                  : 'text-slate-400 hover:text-slate-200'
              }`}
            >
              Stable ({stableList.length})
            </button>
          </div>

          {/* List of Test Cards */}
          <div className="space-y-3">
            {filteredTests.map((test) => {
              const isFlaky = test.classification === 'Suspected Flaky Test';
              const isFailing = test.classification === 'Consistently Failing Test';
              const isStable = test.classification === 'Stable Passing Test';

              return (
                <div
                  key={test.id}
                  className={`p-5 rounded-2xl bg-slate-900 border transition-all ${
                    isFlaky
                      ? 'border-amber-500/40 hover:border-amber-500'
                      : isFailing
                      ? 'border-red-500/40 hover:border-red-500'
                      : 'border-slate-800 hover:border-slate-700'
                  }`}
                >
                  <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-3">
                    <div className="space-y-1">
                      <div className="flex items-center space-x-2.5">
                        <span
                          className={`text-xs px-2.5 py-0.5 rounded-full font-semibold ${
                            isFlaky
                              ? 'bg-amber-500/20 text-amber-400 border border-amber-500/30'
                              : isFailing
                              ? 'bg-red-500/20 text-red-400 border border-red-500/30'
                              : isStable
                              ? 'bg-emerald-500/20 text-emerald-400 border border-emerald-500/30'
                              : 'bg-slate-700 text-slate-300'
                          }`}
                        >
                          {test.classification}
                        </span>
                        <h4 className="font-mono text-sm font-bold text-white break-all">{test.test_name}</h4>
                      </div>
                      <p className="text-xs text-slate-400 font-mono">{test.test_file}</p>
                    </div>

                    <div className="flex items-center space-x-4">
                      <div className="text-right">
                        <span className="text-xs text-slate-400">Pass / Fail Ratio</span>
                        <p className="text-xs font-mono font-semibold text-slate-200">
                          <span className="text-emerald-400">{test.passed_runs} Pass</span> •{' '}
                          <span className="text-red-400">{test.failed_runs} Fail</span> ({test.total_runs} runs)
                        </p>
                      </div>

                      <Link
                        to={`/tests/${test.test_case_id}`}
                        className="inline-flex items-center gap-1 px-3 py-1.5 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs font-medium border border-slate-700 transition"
                      >
                        <span>Telemetry & Diagnosis</span>
                        <ChevronRight className="w-3.5 h-3.5" />
                      </Link>
                    </div>
                  </div>

                  {/* Visual Run Pills: Run 1, Run 2... */}
                  <div className="mt-4 pt-3 border-t border-slate-800/80 flex items-center justify-between">
                    <div className="flex items-center gap-1.5 overflow-x-auto py-1">
                      {test.run_history?.map((r) => (
                        <div
                          key={r.run_number}
                          className={`px-2 py-0.5 rounded text-[10px] font-mono font-bold flex items-center gap-1 ${
                            r.status === 'passed'
                              ? 'bg-emerald-500/20 text-emerald-400 border border-emerald-500/30'
                              : r.status === 'interrupted'
                              ? 'bg-amber-500/20 text-amber-400 border border-amber-500/30'
                              : 'bg-red-500/20 text-red-400 border border-red-500/30'
                          }`}
                        >
                          <span>R{r.run_number}:</span>
                          <span>{r.status === 'passed' ? 'PASS' : 'FAIL'}</span>
                        </div>
                      ))}
                    </div>

                    <div className="text-xs text-slate-400 shrink-0 ml-4 font-mono">
                      Avg: {test.average_duration.toFixed(3)}s (±{test.duration_variation.toFixed(2)}s)
                    </div>
                  </div>

                  {/* Possible Reason Callout if Flaky or Failing */}
                  {test.possible_reason && (
                    <div className="mt-3 p-3 rounded-xl bg-slate-950 border border-slate-800 text-xs space-y-1">
                      <p className="font-semibold text-slate-300">Diagnostic Root-Cause Analysis:</p>
                      <p className="text-slate-400">{test.possible_reason}</p>
                    </div>
                  )}
                </div>
              );
            })}

            {filteredTests.length === 0 && (
              <div className="py-12 text-center text-slate-400 text-sm">
                No tests match the selected filter category.
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
};
