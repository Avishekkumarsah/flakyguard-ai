import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  FolderKanban,
  Repeat,
  CheckCircle2,
  AlertTriangle,
  XCircle,
  Clock,
  Play,
  ArrowRight,
  TrendingUp,
  FileText,
  HelpCircle,
  RefreshCw,
  Cpu
} from 'lucide-react';
import {
  ResponsiveContainer,
  PieChart,
  Pie,
  Cell,
  Tooltip,
  Legend,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  LineChart,
  Line,
  AreaChart,
  Area
} from 'recharts';
import { api } from '../services/api';
import { DashboardData } from '../types';

export const DashboardPage: React.FC = () => {
  const [data, setData] = useState<DashboardData | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const loadData = async () => {
    try {
      setLoading(true);
      setError(null);
      const res = await api.getDashboardStats();
      setData(res);
    } catch (err: any) {
      setError(err.message || 'Failed to load dashboard data.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  if (loading && !data) {
    return (
      <div className="flex flex-col items-center justify-center h-96 space-y-4">
        <RefreshCw className="w-8 h-8 text-blue-500 animate-spin" />
        <p className="text-slate-400 text-sm">Aggregating telemetry from PostgreSQL...</p>
      </div>
    );
  }

  if (error || !data) {
    return (
      <div className="p-6 rounded-xl bg-red-500/10 border border-red-500/30 text-red-300 flex items-center justify-between">
        <div className="flex items-center space-x-3">
          <AlertTriangle className="w-6 h-6 text-red-400 shrink-0" />
          <span>{error || 'Unable to load dashboard.'}</span>
        </div>
        <button
          onClick={loadData}
          className="px-3 py-1.5 rounded-lg bg-red-500/20 hover:bg-red-500/30 text-xs font-semibold text-white transition"
        >
          Retry
        </button>
      </div>
    );
  }

  const { stats, execution_distribution, classification_distribution, duration_comparisons, history_trends, recent_sessions } = data;

  const statCards = [
    { label: 'Total Projects', value: stats.total_projects, icon: FolderKanban, color: 'from-blue-500/20 to-indigo-500/10', border: 'border-blue-500/30', text: 'text-blue-400' },
    { label: 'Testing Sessions', value: stats.total_testing_sessions, icon: Repeat, color: 'from-purple-500/20 to-pink-500/10', border: 'border-purple-500/30', text: 'text-purple-400' },
    { label: 'Total Test Cases', value: stats.total_test_cases, icon: Cpu, color: 'from-cyan-500/20 to-blue-500/10', border: 'border-cyan-500/30', text: 'text-cyan-400' },
    { label: 'Total Executions', value: stats.total_test_executions, icon: TrendingUp, color: 'from-slate-800 to-slate-900', border: 'border-slate-700', text: 'text-slate-300' },
    { label: 'Stable Passing Tests', value: stats.stable_tests, icon: CheckCircle2, color: 'from-emerald-500/20 to-green-500/10', border: 'border-emerald-500/30', text: 'text-emerald-400' },
    { label: 'Suspected Flaky Tests', value: stats.suspected_flaky_tests, icon: AlertTriangle, color: 'from-amber-500/20 to-yellow-500/10', border: 'border-amber-500/30', text: 'text-amber-400' },
    { label: 'Consistently Failing', value: stats.consistently_failed_tests, icon: XCircle, color: 'from-red-500/20 to-rose-500/10', border: 'border-red-500/30', text: 'text-red-400' },
  ];

  const execPieData = [
    { name: 'Passed', value: execution_distribution.passed, color: '#10b981' },
    { name: 'Failed', value: execution_distribution.failed, color: '#ef4444' },
    { name: 'Interrupted', value: execution_distribution.interrupted, color: '#f59e0b' },
  ].filter(d => d.value > 0);

  return (
    <div className="space-y-8">
      {/* Top Banner */}
      <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-4 bg-gradient-to-r from-slate-900 via-slate-900 to-slate-850 p-6 rounded-2xl border border-slate-800">
        <div>
          <h2 className="text-xl font-bold text-white tracking-tight">Test Suite Reliability Dashboard</h2>
          <p className="text-sm text-slate-400 mt-1">
            Real-time execution telemetry, AI anomaly detection, and flakiness diagnostics across uploaded projects.
          </p>
        </div>
        <div className="flex items-center gap-3">
          <button
            onClick={loadData}
            className="flex items-center gap-2 px-3.5 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs font-medium transition border border-slate-700"
          >
            <RefreshCw className="w-3.5 h-3.5" />
            <span>Refresh</span>
          </button>
          <Link
            to="/upload"
            className="flex items-center gap-2 px-4 py-2 rounded-xl bg-blue-600 hover:bg-blue-500 text-white text-xs font-semibold shadow-lg shadow-blue-500/20 transition"
          >
            <Play className="w-3.5 h-3.5 fill-current" />
            <span>Upload & Run Tests</span>
          </Link>
        </div>
      </div>

      {/* 7 Key Stats Cards */}
      <div className="grid grid-cols-2 md:grid-cols-4 lg:grid-cols-7 gap-3">
        {statCards.map((card, idx) => {
          const Icon = card.icon;
          return (
            <div
              key={idx}
              className={`p-4 rounded-xl bg-gradient-to-br ${card.color} border ${card.border} backdrop-blur flex flex-col justify-between`}
            >
              <div className="flex items-center justify-between">
                <span className="text-[11px] font-semibold text-slate-400 uppercase tracking-wider">{card.label}</span>
                <Icon className={`w-4 h-4 ${card.text}`} />
              </div>
              <div className="mt-3">
                <span className={`text-2xl font-bold tracking-tight ${card.text}`}>{card.value}</span>
              </div>
            </div>
          );
        })}
      </div>

      {/* Charts Section */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Chart 1: Passed vs Failed Executions */}
        <div className="p-5 rounded-2xl bg-slate-900 border border-slate-800 flex flex-col">
          <div className="flex items-center justify-between mb-4">
            <div>
              <h3 className="text-sm font-semibold text-white">Execution Outcomes Distribution</h3>
              <p className="text-xs text-slate-400">Total individual test executions across all sessions</p>
            </div>
          </div>
          <div className="h-64 w-full">
            {execPieData.length > 0 ? (
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie
                    data={execPieData}
                    dataKey="value"
                    nameKey="name"
                    cx="50%"
                    cy="50%"
                    innerRadius={55}
                    outerRadius={85}
                    paddingAngle={4}
                  >
                    {execPieData.map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={entry.color} />
                    ))}
                  </Pie>
                  <Tooltip
                    contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', borderRadius: '8px', fontSize: '12px' }}
                    itemStyle={{ color: '#f8fafc' }}
                  />
                  <Legend verticalAlign="bottom" height={36} iconType="circle" />
                </PieChart>
              </ResponsiveContainer>
            ) : (
              <div className="flex items-center justify-center h-full text-xs text-slate-400">No test executions recorded yet.</div>
            )}
          </div>
        </div>

        {/* Chart 2: Classification Breakdown */}
        <div className="p-5 rounded-2xl bg-slate-900 border border-slate-800 flex flex-col">
          <div className="flex items-center justify-between mb-4">
            <div>
              <h3 className="text-sm font-semibold text-white">Test Reliability Classification</h3>
              <p className="text-xs text-slate-400">AI categorization of tests based on repeated outcome stability</p>
            </div>
          </div>
          <div className="h-64 w-full">
            {classification_distribution.some(c => c.count > 0) ? (
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={classification_distribution} margin={{ top: 10, right: 10, left: -20, bottom: 25 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                  <XAxis dataKey="name" stroke="#94a3b8" fontSize={11} angle={-15} textAnchor="end" />
                  <YAxis stroke="#94a3b8" fontSize={11} allowDecimals={false} />
                  <Tooltip
                    contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', borderRadius: '8px', fontSize: '12px' }}
                    itemStyle={{ color: '#f8fafc' }}
                  />
                  <Bar dataKey="count" radius={[4, 4, 0, 0]}>
                    {classification_distribution.map((entry, index) => (
                      <Cell key={`bar-${index}`} fill={entry.color} />
                    ))}
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
            ) : (
              <div className="flex items-center justify-center h-full text-xs text-slate-400">No tests classified yet.</div>
            )}
          </div>
        </div>

        {/* Chart 3: Execution Duration Comparison */}
        <div className="p-5 rounded-2xl bg-slate-900 border border-slate-800 flex flex-col">
          <div className="flex items-center justify-between mb-4">
            <div>
              <h3 className="text-sm font-semibold text-white">Execution Duration & Variance</h3>
              <p className="text-xs text-slate-400">Average vs Max execution time in seconds (identifies timing instability)</p>
            </div>
          </div>
          <div className="h-64 w-full">
            {duration_comparisons.length > 0 ? (
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={duration_comparisons} margin={{ top: 10, right: 10, left: -10, bottom: 25 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                  <XAxis dataKey="test_name" stroke="#94a3b8" fontSize={10} angle={-20} textAnchor="end" />
                  <YAxis stroke="#94a3b8" fontSize={11} />
                  <Tooltip
                    contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', borderRadius: '8px', fontSize: '12px' }}
                    itemStyle={{ color: '#f8fafc' }}
                  />
                  <Legend verticalAlign="top" height={30} />
                  <Bar dataKey="avg_duration" name="Avg Duration (s)" fill="#3b82f6" radius={[4, 4, 0, 0]} />
                  <Bar dataKey="max_duration" name="Max Duration (s)" fill="#f59e0b" radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            ) : (
              <div className="flex items-center justify-center h-full text-xs text-slate-400">No duration metrics recorded yet.</div>
            )}
          </div>
        </div>

        {/* Chart 4: Test History Across Runs */}
        <div className="p-5 rounded-2xl bg-slate-900 border border-slate-800 flex flex-col">
          <div className="flex items-center justify-between mb-4">
            <div>
              <h3 className="text-sm font-semibold text-white">Pass / Fail / Flaky Trend Across Sessions</h3>
              <p className="text-xs text-slate-400">Historical outcome progression over completed testing sessions</p>
            </div>
          </div>
          <div className="h-64 w-full">
            {history_trends.length > 0 ? (
              <ResponsiveContainer width="100%" height="100%">
                <AreaChart data={history_trends} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
                  <defs>
                    <linearGradient id="colorPassed" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="5%" stopColor="#10b981" stopOpacity={0.4}/>
                      <stop offset="95%" stopColor="#10b981" stopOpacity={0}/>
                    </linearGradient>
                    <linearGradient id="colorFailed" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="5%" stopColor="#ef4444" stopOpacity={0.4}/>
                      <stop offset="95%" stopColor="#ef4444" stopOpacity={0}/>
                    </linearGradient>
                  </defs>
                  <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                  <XAxis dataKey="session_date" stroke="#94a3b8" fontSize={11} />
                  <YAxis stroke="#94a3b8" fontSize={11} allowDecimals={false} />
                  <Tooltip
                    contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', borderRadius: '8px', fontSize: '12px' }}
                    itemStyle={{ color: '#f8fafc' }}
                  />
                  <Legend verticalAlign="top" height={30} />
                  <Area type="monotone" dataKey="passed" name="Passed" stroke="#10b981" fillOpacity={1} fill="url(#colorPassed)" />
                  <Area type="monotone" dataKey="failed" name="Failed" stroke="#ef4444" fillOpacity={1} fill="url(#colorFailed)" />
                  <Line type="monotone" dataKey="flaky" name="Suspected Flaky" stroke="#f59e0b" strokeWidth={2} dot={{ r: 4 }} />
                </AreaChart>
              </ResponsiveContainer>
            ) : (
              <div className="flex items-center justify-center h-full text-xs text-slate-400">Complete more sessions to populate trend charts.</div>
            )}
          </div>
        </div>
      </div>

      {/* Recent Testing Sessions Table */}
      <div className="p-6 rounded-2xl bg-slate-900 border border-slate-800">
        <div className="flex items-center justify-between mb-5">
          <div>
            <h3 className="text-base font-semibold text-white">Recent Testing Sessions</h3>
            <p className="text-xs text-slate-400">Latest automated testing executions and diagnostic reports</p>
          </div>
          <Link
            to="/history"
            className="text-xs text-blue-400 hover:text-blue-300 font-medium flex items-center gap-1 transition"
          >
            <span>View All Sessions</span>
            <ArrowRight className="w-3.5 h-3.5" />
          </Link>
        </div>

        {recent_sessions.length > 0 ? (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm text-slate-300">
              <thead className="text-[11px] uppercase tracking-wider text-slate-400 bg-slate-800/60 border-y border-slate-800">
                <tr>
                  <th className="py-3 px-4 font-semibold">Session ID</th>
                  <th className="py-3 px-4 font-semibold">Project</th>
                  <th className="py-3 px-4 font-semibold">Framework</th>
                  <th className="py-3 px-4 font-semibold">Repetitions</th>
                  <th className="py-3 px-4 font-semibold">Status</th>
                  <th className="py-3 px-4 font-semibold">Flaky Tests</th>
                  <th className="py-3 px-4 font-semibold">Failing Tests</th>
                  <th className="py-3 px-4 font-semibold text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/60 font-mono text-xs">
                {recent_sessions.map((session) => (
                  <tr key={session.id} className="hover:bg-slate-850/50 transition">
                    <td className="py-3.5 px-4 font-semibold text-blue-400">
                      {session.id.slice(0, 8)}...
                    </td>
                    <td className="py-3.5 px-4 font-sans font-medium text-slate-200">
                      {session.project_name}
                    </td>
                    <td className="py-3.5 px-4 font-sans uppercase text-[11px] text-slate-400">
                      {session.framework}
                    </td>
                    <td className="py-3.5 px-4 font-sans text-slate-300">
                      {session.repetition_count} runs
                    </td>
                    <td className="py-3.5 px-4 font-sans">
                      <span
                        className={`inline-flex items-center px-2 py-0.5 rounded-full text-[11px] font-medium ${
                          session.status === 'completed'
                            ? 'bg-emerald-500/15 text-emerald-400 border border-emerald-500/30'
                            : session.status === 'running'
                            ? 'bg-blue-500/15 text-blue-400 border border-blue-500/30 animate-pulse'
                            : session.status === 'cancelled'
                            ? 'bg-slate-500/15 text-slate-400 border border-slate-500/30'
                            : 'bg-red-500/15 text-red-400 border border-red-500/30'
                        }`}
                      >
                        {session.status}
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
                      {session.failed_count > 0 ? (
                        <span className="inline-flex items-center gap-1 text-red-400 font-semibold">
                          <XCircle className="w-3.5 h-3.5" />
                          {session.failed_count}
                        </span>
                      ) : (
                        <span className="text-slate-400">0</span>
                      )}
                    </td>
                    <td className="py-3.5 px-4 text-right font-sans space-x-2">
                      <Link
                        to={`/sessions/${session.id}`}
                        className="inline-flex items-center gap-1 px-2.5 py-1 rounded bg-blue-600/20 hover:bg-blue-600/30 text-blue-400 text-xs font-medium border border-blue-500/30 transition"
                      >
                        View Results
                      </Link>
                      {session.status === 'completed' && (
                        <a
                          href={api.getReportUrl(session.id)}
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
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <div className="text-center py-12 text-slate-400">
            <p className="text-sm">No testing sessions executed yet.</p>
            <Link
              to="/upload"
              className="mt-3 inline-flex items-center gap-2 px-4 py-2 rounded-xl bg-blue-600 hover:bg-blue-500 text-white text-xs font-semibold shadow-sm transition"
            >
              Upload your first project
            </Link>
          </div>
        )}
      </div>
    </div>
  );
};
