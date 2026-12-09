import React, { useEffect, useState } from 'react';
import { useParams, useNavigate, Link } from 'react-router-dom';
import {
  Play,
  RotateCw,
  Sliders,
  ShieldCheck,
  AlertTriangle,
  ArrowLeft,
  Loader2,
  Check,
  Cpu,
  Layers
} from 'lucide-react';
import { api } from '../services/api';
import { ProjectDetail } from '../types';

export const RunTestingPage: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();

  const [project, setProject] = useState<ProjectDetail | null>(null);
  const [repetitions, setRepetitions] = useState<number>(10);
  const [loading, setLoading] = useState(true);
  const [starting, setStarting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!id) return;
    const fetchProj = async () => {
      try {
        setLoading(true);
        const res = await api.getProject(id);
        setProject(res);
      } catch (err: any) {
        setError(err.message || 'Failed to load project details.');
      } finally {
        setLoading(false);
      }
    };
    fetchProj();
  }, [id]);

  const handleStartTesting = async () => {
    if (!id) return;
    try {
      setStarting(true);
      setError(null);
      const session = await api.startTestRun(id, repetitions);
      navigate(`/sessions/${session.id}`);
    } catch (err: any) {
      setError(err.message || 'Failed to start testing session.');
      setStarting(false);
    }
  };

  if (loading) {
    return (
      <div className="flex flex-col items-center justify-center h-96 space-y-4">
        <Loader2 className="w-8 h-8 text-blue-500 animate-spin" />
        <p className="text-slate-400 text-sm">Preparing testing environment configuration...</p>
      </div>
    );
  }

  if (error && !project) {
    return (
      <div className="p-6 rounded-xl bg-red-500/10 border border-red-500/30 text-red-300">
        <div className="flex items-center space-x-3">
          <AlertTriangle className="w-6 h-6 text-red-400 shrink-0" />
          <span>{error}</span>
        </div>
      </div>
    );
  }

  return (
    <div className="max-w-3xl mx-auto space-y-8">
      {/* Back button */}
      <div>
        <Link
          to={`/projects/${id}`}
          className="inline-flex items-center gap-1.5 text-xs text-slate-400 hover:text-slate-200 transition mb-2"
        >
          <ArrowLeft className="w-3.5 h-3.5" />
          <span>Back to Project Overview</span>
        </Link>
        <h2 className="text-2xl font-bold text-white tracking-tight">Configure Automatic Repeated Testing</h2>
        <p className="text-sm text-slate-400 mt-1">
          Repeat test execution across multiple independent cycles to identify non-deterministic failures and timing anomalies.
        </p>
      </div>

      {/* Target Project Card */}
      {project && (
        <div className="p-5 rounded-2xl bg-slate-900 border border-slate-800 flex items-center justify-between">
          <div className="flex items-center space-x-3.5">
            <div className="w-10 h-10 rounded-xl bg-blue-500/15 text-blue-400 flex items-center justify-center">
              <Cpu className="w-5 h-5" />
            </div>
            <div>
              <p className="text-xs text-slate-400">Target Project</p>
              <h3 className="font-bold text-white text-base">{project.project_name}</h3>
            </div>
          </div>
          <div className="flex items-center space-x-3 font-mono text-xs">
            <span className="px-2.5 py-1 rounded bg-slate-800 text-slate-300 border border-slate-700">
              {project.detected_language}
            </span>
            <span className="px-2.5 py-1 rounded bg-blue-500/15 text-blue-400 border border-blue-500/30 uppercase">
              {project.detected_framework}
            </span>
          </div>
        </div>
      )}

      {/* Repetition Selection Card */}
      <div className="p-6 rounded-2xl bg-slate-900 border border-slate-800 space-y-6">
        <div>
          <h3 className="text-base font-semibold text-white flex items-center gap-2">
            <Sliders className="w-4 h-4 text-blue-400" />
            <span>Select Repetition Count</span>
          </h3>
          <p className="text-xs text-slate-400 mt-1">
            Tests are repeated in isolated backend execution containers. Higher repetition counts increase statistical confidence for transient race condition detection.
          </p>
        </div>

        <div className="grid grid-cols-3 gap-4">
          {[5, 10, 20].map((count) => {
            const isSelected = repetitions === count;
            return (
              <button
                key={count}
                type="button"
                onClick={() => setRepetitions(count)}
                className={`p-5 rounded-2xl border text-center transition-all flex flex-col items-center justify-between space-y-2 ${
                  isSelected
                    ? 'border-blue-500 bg-blue-600/15 text-white shadow-lg shadow-blue-500/10'
                    : 'border-slate-800 bg-slate-950/60 text-slate-400 hover:border-slate-700 hover:text-slate-200'
                }`}
              >
                <div className="flex items-center justify-between w-full">
                  <span className="text-xs font-semibold uppercase tracking-wider">
                    {count === 10 ? 'Recommended' : count === 5 ? 'Quick' : 'Deep Audit'}
                  </span>
                  {isSelected && <Check className="w-4 h-4 text-blue-400" />}
                </div>
                <div className="py-2">
                  <span className="text-3xl font-extrabold text-white tracking-tight">{count}</span>
                  <span className="text-xs text-slate-400 block mt-0.5">Executions</span>
                </div>
                <span className="text-[11px] text-slate-400">
                  {count === 5 ? '~15-30 seconds' : count === 10 ? '~30-60 seconds' : '~1-2 minutes'}
                </span>
              </button>
            );
          })}
        </div>

        {/* Execution Rules Banner */}
        <div className="p-4 rounded-xl bg-slate-950/80 border border-slate-800 text-xs text-slate-400 space-y-1.5">
          <p className="font-medium text-slate-300">Automatic Execution Guarantees:</p>
          <ul className="list-disc list-inside space-y-1 text-slate-400">
            <li>Executed entirely in backend daemon; browser can be refreshed or closed safely.</li>
            <li>Zero manual intervention required during execution cycles.</li>
            <li>Each test outcome is captured independently to prevent aggregate bias.</li>
            <li>Post-run AI analysis performs Isolation Forest anomaly scoring and root cause diagnosis.</li>
          </ul>
        </div>

        {error && (
          <div className="p-4 rounded-xl bg-red-500/10 border border-red-500/30 text-red-300 text-xs flex items-center space-x-2">
            <AlertTriangle className="w-4 h-4 text-red-400 shrink-0" />
            <span>{error}</span>
          </div>
        )}

        <div className="flex items-center justify-end space-x-3 pt-2">
          <button
            type="button"
            onClick={handleStartTesting}
            disabled={starting}
            className="flex items-center gap-2 px-6 py-3 rounded-xl bg-blue-600 hover:bg-blue-500 text-white text-sm font-semibold shadow-lg shadow-blue-500/25 transition disabled:opacity-50"
          >
            {starting ? (
              <>
                <Loader2 className="w-4 h-4 animate-spin" />
                <span>Initializing Test Session...</span>
              </>
            ) : (
              <>
                <Play className="w-4 h-4 fill-current" />
                <span>Start {repetitions} Automated Test Runs</span>
              </>
            )}
          </button>
        </div>
      </div>
    </div>
  );
};
