import React, { useEffect, useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import {
  ArrowLeft,
  CheckCircle2,
  AlertTriangle,
  XCircle,
  Clock,
  Terminal,
  Activity,
  Lightbulb,
  FileCode,
  Loader2,
  HelpCircle,
  TrendingDown,
  Layers
} from 'lucide-react';
import { api } from '../services/api';

export const TestDetailsPage: React.FC = () => {
  const { testId } = useParams<{ testId: string }>();
  const navigate = useNavigate();

  const [historyData, setHistoryData] = useState<any | null>(null);
  const [selectedExecution, setSelectedExecution] = useState<any | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!testId) return;
    const fetchHistory = async () => {
      try {
        setLoading(true);
        setError(null);
        const res = await api.getTestHistory(testId);
        setHistoryData(res);
        if (res.executions && res.executions.length > 0) {
          // Select first failing execution if available, otherwise latest execution
          const failExec = res.executions.find((e: any) => e.status === 'failed' || e.status === 'error');
          setSelectedExecution(failExec || res.executions[0]);
        }
      } catch (err: any) {
        setError(err.message || 'Failed to fetch test telemetry.');
      } finally {
        setLoading(false);
      }
    };
    fetchHistory();
  }, [testId]);

  if (loading) {
    return (
      <div className="flex flex-col items-center justify-center h-96 space-y-4">
        <Loader2 className="w-8 h-8 text-blue-500 animate-spin" />
        <p className="text-slate-400 text-sm">Aggregating historical executions and AI anomaly telemetry...</p>
      </div>
    );
  }

  if (error || !historyData) {
    return (
      <div className="p-6 rounded-xl bg-red-500/10 border border-red-500/30 text-red-300">
        <div className="flex items-center space-x-3">
          <AlertTriangle className="w-6 h-6 text-red-400 shrink-0" />
          <span>{error || 'Test case history not found.'}</span>
        </div>
      </div>
    );
  }

  const isFlaky = historyData.latest_classification === 'Suspected Flaky Test';
  const isFailing = historyData.latest_classification === 'Consistently Failing Test';
  const isStable = historyData.latest_classification === 'Stable Passing Test';

  return (
    <div className="max-w-6xl mx-auto space-y-8">
      {/* Top Header */}
      <div>
        <button
          onClick={() => navigate(-1)}
          className="inline-flex items-center gap-1.5 text-xs text-slate-400 hover:text-slate-200 transition mb-2"
        >
          <ArrowLeft className="w-3.5 h-3.5" />
          <span>Back</span>
        </button>
        <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
          <div>
            <div className="flex items-center space-x-3">
              <span
                className={`text-xs px-3 py-1 rounded-full font-bold uppercase tracking-wider ${
                  isFlaky
                    ? 'bg-amber-500/20 text-amber-400 border border-amber-500/30'
                    : isFailing
                    ? 'bg-red-500/20 text-red-400 border border-red-500/30'
                    : isStable
                    ? 'bg-emerald-500/20 text-emerald-400 border border-emerald-500/30'
                    : 'bg-slate-700 text-slate-300'
                }`}
              >
                {historyData.latest_classification}
              </span>
              <h2 className="text-xl font-bold font-mono text-white break-all">
                {historyData.test_name}
              </h2>
            </div>
            <p className="text-xs text-slate-400 font-mono mt-1 flex items-center gap-1.5">
              <FileCode className="w-3.5 h-3.5 text-blue-400" />
              <span>{historyData.test_file}</span>
            </p>
          </div>
        </div>
      </div>

      {/* Metrics Cards Grid */}
      <div className="grid grid-cols-2 md:grid-cols-6 gap-3">
        <div className="p-4 rounded-xl bg-slate-900 border border-slate-800">
          <span className="text-[11px] font-semibold text-slate-400 uppercase tracking-wider">Total Runs</span>
          <p className="text-2xl font-bold text-white mt-1">{historyData.total_runs}</p>
        </div>
        <div className="p-4 rounded-xl bg-emerald-500/10 border border-emerald-500/30">
          <span className="text-[11px] font-semibold text-emerald-400 uppercase tracking-wider">Passed</span>
          <p className="text-2xl font-bold text-emerald-400 mt-1">{historyData.passed_runs}</p>
        </div>
        <div className="p-4 rounded-xl bg-red-500/10 border border-red-500/30">
          <span className="text-[11px] font-semibold text-red-400 uppercase tracking-wider">Failed</span>
          <p className="text-2xl font-bold text-red-400 mt-1">{historyData.failed_runs}</p>
        </div>
        <div className="p-4 rounded-xl bg-slate-900 border border-slate-800">
          <span className="text-[11px] font-semibold text-slate-400 uppercase tracking-wider">Failure Rate</span>
          <p className={`text-2xl font-bold mt-1 ${isFlaky || isFailing ? 'text-amber-400' : 'text-slate-200'}`}>
            {(historyData.failure_rate * 100).toFixed(1)}%
          </p>
        </div>
        <div className="p-4 rounded-xl bg-slate-900 border border-slate-800">
          <span className="text-[11px] font-semibold text-slate-400 uppercase tracking-wider">Avg Duration</span>
          <p className="text-2xl font-bold text-cyan-400 mt-1">{historyData.average_duration.toFixed(3)}s</p>
        </div>
        <div className="p-4 rounded-xl bg-slate-900 border border-slate-800">
          <span className="text-[11px] font-semibold text-slate-400 uppercase tracking-wider">Duration Std Dev</span>
          <p className="text-2xl font-bold text-purple-400 mt-1">±{historyData.duration_variation.toFixed(3)}s</p>
        </div>
      </div>

      {/* Visual Execution History Timeline / Matrix */}
      <div className="p-6 rounded-2xl bg-slate-900 border border-slate-800 space-y-4">
        <div className="flex items-center justify-between">
          <div>
            <h3 className="text-base font-semibold text-white">Execution Sequence History</h3>
            <p className="text-xs text-slate-400">Click any run below to inspect its stdout, stderr, and failure trace</p>
          </div>
          <div className="flex items-center gap-3 text-xs text-slate-400">
            <span className="flex items-center gap-1.5"><span className="w-2.5 h-2.5 rounded bg-emerald-500"></span> PASS</span>
            <span className="flex items-center gap-1.5"><span className="w-2.5 h-2.5 rounded bg-red-500"></span> FAIL</span>
            <span className="flex items-center gap-1.5"><span className="w-2.5 h-2.5 rounded bg-amber-500"></span> TIMEOUT / INTERRUPTED</span>
          </div>
        </div>

        <div className="flex flex-wrap gap-2 pt-2">
          {historyData.executions?.map((exec: any) => {
            const isSelected = selectedExecution?.id === exec.id;
            return (
              <button
                key={exec.id}
                type="button"
                onClick={() => setSelectedExecution(exec)}
                className={`px-3 py-2 rounded-xl text-xs font-mono font-bold flex flex-col items-center gap-1 transition-all ${
                  isSelected ? 'ring-2 ring-white scale-105' : 'hover:scale-102'
                } ${
                  exec.status === 'passed'
                    ? 'bg-emerald-500/20 text-emerald-300 border border-emerald-500/40'
                    : exec.status === 'interrupted'
                    ? 'bg-amber-500/20 text-amber-300 border border-amber-500/40'
                    : 'bg-red-500/20 text-red-300 border border-red-500/40'
                }`}
              >
                <span>Run {exec.execution_number}</span>
                <span className="text-[10px] uppercase font-semibold">
                  {exec.status === 'passed' ? 'PASS' : 'FAIL'}
                </span>
                <span className="text-[9px] text-slate-400 font-sans">
                  {exec.duration ? `${exec.duration.toFixed(2)}s` : '0s'}
                </span>
              </button>
            );
          })}
        </div>
      </div>

      {/* AI Diagnostic Explanation Card */}
      {(historyData.possible_reason || historyData.suggested_investigation) && (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
          <div className="p-6 rounded-2xl bg-slate-900 border border-amber-500/30 space-y-3">
            <div className="flex items-center space-x-2 text-amber-400">
              <AlertTriangle className="w-5 h-5 shrink-0" />
              <h4 className="font-bold text-sm">Possible Failure Reason</h4>
            </div>
            <p className="text-xs text-slate-300 leading-relaxed">
              {historyData.possible_reason || 'Unable to identify the exact reason. Please inspect the execution logs.'}
            </p>
          </div>

          <div className="p-6 rounded-2xl bg-slate-900 border border-blue-500/30 space-y-3">
            <div className="flex items-center space-x-2 text-blue-400">
              <Lightbulb className="w-5 h-5 shrink-0" />
              <h4 className="font-bold text-sm">Suggested Investigation</h4>
            </div>
            <p className="text-xs text-slate-300 leading-relaxed">
              {historyData.suggested_investigation || 'Inspect the execution logs and tracebacks below.'}
            </p>
          </div>
        </div>
      )}

      {/* Execution Inspection Panel */}
      {selectedExecution && (
        <div className="p-6 rounded-2xl bg-slate-900 border border-slate-800 space-y-4">
          <div className="flex items-center justify-between border-b border-slate-800 pb-3">
            <div>
              <h3 className="font-semibold text-white text-sm">
                Execution Run #{selectedExecution.execution_number} Details
              </h3>
              <p className="text-xs text-slate-400">
                Executed: {new Date(selectedExecution.executed_at).toLocaleString()} • Duration: {selectedExecution.duration?.toFixed(3)}s
              </p>
            </div>
            <span
              className={`text-xs px-2.5 py-1 rounded-full font-bold uppercase ${
                selectedExecution.status === 'passed'
                  ? 'bg-emerald-500/20 text-emerald-400 border border-emerald-500/30'
                  : 'bg-red-500/20 text-red-400 border border-red-500/30'
              }`}
            >
              {selectedExecution.status}
            </span>
          </div>

          {selectedExecution.error_message && (
            <div className="space-y-1.5">
              <span className="text-xs font-semibold text-red-400 uppercase tracking-wider">Error Traceback</span>
              <pre className="p-4 rounded-xl bg-slate-950 border border-red-500/20 font-mono text-xs text-red-300 whitespace-pre-wrap overflow-x-auto leading-relaxed">
                {selectedExecution.error_message}
              </pre>
            </div>
          )}

          {selectedExecution.stdout && (
            <div className="space-y-1.5">
              <span className="text-xs font-semibold text-slate-400 uppercase tracking-wider">Standard Output</span>
              <pre className="p-4 rounded-xl bg-slate-950 border border-slate-800 font-mono text-xs text-slate-300 whitespace-pre-wrap max-h-60 overflow-y-auto leading-relaxed">
                {selectedExecution.stdout}
              </pre>
            </div>
          )}

          {selectedExecution.stderr && (
            <div className="space-y-1.5">
              <span className="text-xs font-semibold text-slate-400 uppercase tracking-wider">Standard Error</span>
              <pre className="p-4 rounded-xl bg-slate-950 border border-slate-800 font-mono text-xs text-slate-300 whitespace-pre-wrap max-h-60 overflow-y-auto leading-relaxed">
                {selectedExecution.stderr}
              </pre>
            </div>
          )}
        </div>
      )}
    </div>
  );
};
