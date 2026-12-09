import React, { useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import {
  History,
  FileText,
  AlertTriangle,
  XCircle,
  CheckCircle2,
  Calendar,
  Layers,
  ArrowRight,
  RefreshCw,
  Search
} from 'lucide-react';
import { api } from '../services/api';

export const TestingHistoryPage: React.FC = () => {
  const { id: projectId } = useParams<{ id: string }>();

  const [sessions, setSessions] = useState<any[]>([]);
  const [searchTerm, setSearchTerm] = useState('');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const loadSessions = async () => {
    try {
      setLoading(true);
      setError(null);
      if (projectId) {
        const res = await api.getProjectHistory(projectId);
        setSessions(res);
      } else {
        const stats = await api.getDashboardStats();
        setSessions(stats.recent_sessions || []);
      }
    } catch (err: any) {
      setError(err.message || 'Failed to load testing history.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadSessions();
  }, [projectId]);

  const filteredSessions = sessions.filter((s) => {
    const name = s.project_name || '';
    const id = s.session_id || s.id || '';
    const term = searchTerm.toLowerCase();
    return name.toLowerCase().includes(term) || id.toLowerCase().includes(term);
  });

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
        <div>
          <h2 className="text-2xl font-bold text-white tracking-tight">Testing Sessions History</h2>
          <p className="text-sm text-slate-400 mt-1">
            Complete historical audit trail of automated repeated test runs and diagnostic reports.
          </p>
        </div>

        <div className="flex items-center space-x-3">
          <button
            onClick={loadSessions}
            className="flex items-center gap-2 px-3.5 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs font-semibold border border-slate-700 transition"
          >
            <RefreshCw className="w-3.5 h-3.5" />
            <span>Refresh</span>
          </button>
        </div>
      </div>

      {/* Search Input Bar */}
      <div className="relative max-w-md">
        <Search className="w-4 h-4 text-slate-400 absolute left-3.5 top-3" />
        <input
          type="text"
          value={searchTerm}
          onChange={(e) => setSearchTerm(e.target.value)}
          placeholder="Filter by session ID or project name..."
          className="w-full pl-10 pr-4 py-2 rounded-xl bg-slate-900 border border-slate-800 text-xs text-white placeholder-slate-400 focus:outline-none focus:border-blue-500 transition"
        />
      </div>

      {/* Sessions Table */}
      <div className="p-6 rounded-2xl bg-slate-900 border border-slate-800">
        {loading ? (
          <div className="flex flex-col items-center justify-center py-16 space-y-3">
            <RefreshCw className="w-6 h-6 text-blue-500 animate-spin" />
            <p className="text-xs text-slate-400">Loading historical test telemetry from PostgreSQL...</p>
          </div>
        ) : error ? (
          <div className="p-4 rounded-xl bg-red-500/10 border border-red-500/30 text-red-300 text-xs">
            {error}
          </div>
        ) : filteredSessions.length > 0 ? (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead className="text-[11px] uppercase tracking-wider text-slate-400 bg-slate-800/60 border-y border-slate-800">
                <tr>
                  <th className="py-3 px-4 font-semibold">Session ID</th>
                  <th className="py-3 px-4 font-semibold">Project Name</th>
                  <th className="py-3 px-4 font-semibold">Repetitions</th>
                  <th className="py-3 px-4 font-semibold">Status</th>
                  <th className="py-3 px-4 font-semibold">Flaky Tests</th>
                  <th className="py-3 px-4 font-semibold">Failing Tests</th>
                  <th className="py-3 px-4 font-semibold">Executed At</th>
                  <th className="py-3 px-4 font-semibold text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/60 font-mono text-slate-300">
                {filteredSessions.map((session) => {
                  const sId = session.session_id || session.id;
                  const started = session.started_at ? new Date(session.started_at).toLocaleString() : 'N/A';
                  return (
                    <tr key={sId} className="hover:bg-slate-850/50 transition">
                      <td className="py-3.5 px-4 font-semibold text-blue-400">
                        {sId.slice(0, 8)}...
                      </td>
                      <td className="py-3.5 px-4 font-sans font-medium text-slate-200">
                        {session.project_name || 'Project Suite'}
                      </td>
                      <td className="py-3.5 px-4 font-sans text-slate-300">
                        {session.repetition_count} runs
                      </td>
                      <td className="py-3.5 px-4 font-sans">
                        <span
                          className={`inline-flex items-center px-2 py-0.5 rounded-full text-[11px] font-medium ${
                            session.status === 'completed' || session.session_status === 'completed'
                              ? 'bg-emerald-500/15 text-emerald-400 border border-emerald-500/30'
                              : session.status === 'running' || session.session_status === 'running'
                              ? 'bg-blue-500/15 text-blue-400 border border-blue-500/30 animate-pulse'
                              : 'bg-slate-500/15 text-slate-400 border border-slate-500/30'
                          }`}
                        >
                          {session.status || session.session_status}
                        </span>
                      </td>
                      <td className="py-3.5 px-4 font-sans">
                        {session.flaky_count > 0 ? (
                          <span className="inline-flex items-center gap-1 text-amber-400 font-semibold">
                            <AlertTriangle className="w-3.5 h-3.5" />
                            {session.flaky_count}
                          </span>
                        ) : (
                          <span className="text-slate-400">0</span>
                        )}
                      </td>
                      <td className="py-3.5 px-4 font-sans">
                        {session.failed_count > 0 || session.failing_count > 0 ? (
                          <span className="inline-flex items-center gap-1 text-red-400 font-semibold">
                            <XCircle className="w-3.5 h-3.5" />
                            {session.failed_count || session.failing_count}
                          </span>
                        ) : (
                          <span className="text-slate-400">0</span>
                        )}
                      </td>
                      <td className="py-3.5 px-4 font-sans text-slate-400 text-[11px]">
                        {started}
                      </td>
                      <td className="py-3.5 px-4 text-right font-sans space-x-2">
                        <Link
                          to={`/sessions/${sId}`}
                          className="inline-flex items-center gap-1 px-2.5 py-1 rounded bg-blue-600/20 hover:bg-blue-600/30 text-blue-400 text-xs font-medium border border-blue-500/30 transition"
                        >
                          View Results
                        </Link>
                        {(session.status === 'completed' || session.session_status === 'completed') && (
                          <a
                            href={api.getReportUrl(sId)}
                            target="_blank"
                            rel="noreferrer"
                            className="inline-flex items-center gap-1 px-2.5 py-1 rounded bg-slate-800 hover:bg-slate-700 text-slate-300 text-xs font-medium border border-slate-700 transition"
                          >
                            <FileText className="w-3 h-3" />
                            PDF
                          </a>
                        )}
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        ) : (
          <div className="text-center py-12 text-slate-400 text-xs">
            No testing sessions match your search query.
          </div>
        )}
      </div>
    </div>
  );
};
