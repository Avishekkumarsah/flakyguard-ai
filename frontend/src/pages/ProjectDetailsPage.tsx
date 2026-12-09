import React, { useEffect, useState } from 'react';
import { useParams, Link, useNavigate } from 'react-router-dom';
import {
  FolderCode,
  FileCode,
  Terminal,
  Play,
  ArrowLeft,
  CheckCircle2,
  AlertTriangle,
  RefreshCw,
  Box,
  Layers,
  History
} from 'lucide-react';
import { api } from '../services/api';
import { ProjectDetail, TestCase } from '../types';

export const ProjectDetailsPage: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();

  const [project, setProject] = useState<ProjectDetail | null>(null);
  const [testCases, setTestCases] = useState<TestCase[]>([]);
  const [discoveryMsg, setDiscoveryMsg] = useState<string>('');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const loadProject = async () => {
    if (!id) return;
    try {
      setLoading(true);
      setError(null);
      const proj = await api.getProject(id);
      setProject(proj);

      const testsRes = await api.getProjectTests(id);
      setTestCases(testsRes.test_cases || []);
      setDiscoveryMsg(testsRes.message || '');
    } catch (err: any) {
      setError(err.message || 'Failed to fetch project details.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadProject();
  }, [id]);

  if (loading) {
    return (
      <div className="flex flex-col items-center justify-center h-96 space-y-4">
        <RefreshCw className="w-8 h-8 text-blue-500 animate-spin" />
        <p className="text-slate-400 text-sm">Inspecting project structure & test suites...</p>
      </div>
    );
  }

  if (error || !project) {
    return (
      <div className="p-6 rounded-xl bg-red-500/10 border border-red-500/30 text-red-300">
        <div className="flex items-center space-x-3">
          <AlertTriangle className="w-6 h-6 text-red-400 shrink-0" />
          <span>{error || 'Project not found.'}</span>
        </div>
      </div>
    );
  }

  const { structure_summary } = project;

  return (
    <div className="max-w-6xl mx-auto space-y-8">
      {/* Top Breadcrumb & Action Header */}
      <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
        <div>
          <button
            onClick={() => navigate('/')}
            className="inline-flex items-center gap-1.5 text-xs text-slate-400 hover:text-slate-200 transition mb-2"
          >
            <ArrowLeft className="w-3.5 h-3.5" />
            <span>Back to Dashboard</span>
          </button>
          <div className="flex items-center space-x-3">
            <h2 className="text-2xl font-bold text-white tracking-tight">{project.project_name}</h2>
            <span className="text-xs px-2.5 py-0.5 rounded-full bg-blue-500/15 text-blue-400 border border-blue-500/30 font-mono uppercase">
              {project.detected_framework}
            </span>
          </div>
          <p className="text-xs text-slate-400 mt-1">
            Uploaded archive: <span className="font-mono text-slate-300">{project.original_filename}</span>
          </p>
        </div>

        <div className="flex items-center space-x-3">
          <Link
            to={`/projects/${project.id}/history`}
            className="flex items-center gap-2 px-3.5 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs font-semibold border border-slate-700 transition"
          >
            <History className="w-4 h-4 text-slate-400" />
            <span>Session History</span>
          </Link>

          {testCases.length > 0 && (
            <Link
              to={`/projects/${project.id}/run`}
              className="flex items-center gap-2 px-4 py-2 rounded-xl bg-blue-600 hover:bg-blue-500 text-white text-xs font-semibold shadow-lg shadow-blue-500/20 transition"
            >
              <Play className="w-4 h-4 fill-current" />
              <span>Start Repeated Testing</span>
            </Link>
          )}
        </div>
      </div>

      {/* Discovery / Framework Banner */}
      <div className="p-5 rounded-2xl bg-slate-900 border border-slate-800 flex items-start space-x-4">
        <div className="w-10 h-10 rounded-xl bg-blue-500/15 text-blue-400 flex items-center justify-center shrink-0">
          <FolderCode className="w-6 h-6" />
        </div>
        <div className="space-y-1">
          <h3 className="font-semibold text-white text-sm">Project Analysis & Static Discovery</h3>
          <p className="text-xs text-slate-300">{structure_summary.analysis_message}</p>
          <p className="text-xs text-slate-400 mt-1">{discoveryMsg}</p>
        </div>
      </div>

      {/* Structure Metadata Grid */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
        {/* Card 1: Dependency Files */}
        <div className="p-5 rounded-2xl bg-slate-900 border border-slate-800 space-y-3">
          <div className="flex items-center space-x-2 text-slate-300">
            <Box className="w-4 h-4 text-cyan-400" />
            <h4 className="text-xs font-bold uppercase tracking-wider">Dependency Files</h4>
          </div>
          {structure_summary.dependency_files && structure_summary.dependency_files.length > 0 ? (
            <ul className="space-y-1.5 font-mono text-xs text-slate-400">
              {structure_summary.dependency_files.map((df, i) => (
                <li key={i} className="flex items-center space-x-2">
                  <span className="w-1.5 h-1.5 rounded-full bg-cyan-400"></span>
                  <span className="text-slate-300">{df}</span>
                </li>
              ))}
            </ul>
          ) : (
            <p className="text-xs text-slate-400 italic">No package descriptor found at root.</p>
          )}
        </div>

        {/* Card 2: Test Directories */}
        <div className="p-5 rounded-2xl bg-slate-900 border border-slate-800 space-y-3">
          <div className="flex items-center space-x-2 text-slate-300">
            <Layers className="w-4 h-4 text-purple-400" />
            <h4 className="text-xs font-bold uppercase tracking-wider">Test Directories</h4>
          </div>
          {structure_summary.test_directories && structure_summary.test_directories.length > 0 ? (
            <ul className="space-y-1.5 font-mono text-xs text-slate-400">
              {structure_summary.test_directories.map((td, i) => (
                <li key={i} className="flex items-center space-x-2">
                  <span className="w-1.5 h-1.5 rounded-full bg-purple-400"></span>
                  <span className="text-slate-300">{td}/</span>
                </li>
              ))}
            </ul>
          ) : (
            <p className="text-xs text-slate-400 italic">Flat directory or convention-based.</p>
          )}
        </div>

        {/* Card 3: Execution Commands */}
        <div className="p-5 rounded-2xl bg-slate-900 border border-slate-800 space-y-3">
          <div className="flex items-center space-x-2 text-slate-300">
            <Terminal className="w-4 h-4 text-emerald-400" />
            <h4 className="text-xs font-bold uppercase tracking-wider">Test Command Strategy</h4>
          </div>
          {structure_summary.available_test_commands && structure_summary.available_test_commands.length > 0 ? (
            <ul className="space-y-1.5 font-mono text-xs text-slate-400">
              {structure_summary.available_test_commands.map((cmd, i) => (
                <li key={i} className="p-2 rounded bg-slate-950 border border-slate-800 text-emerald-400 text-[11px]">
                  $ {cmd}
                </li>
              ))}
            </ul>
          ) : (
            <p className="text-xs text-slate-400 italic">Standard framework default runner.</p>
          )}
        </div>
      </div>

      {/* Discovered Test Cases Table */}
      <div className="p-6 rounded-2xl bg-slate-900 border border-slate-800 space-y-4">
        <div className="flex items-center justify-between">
          <div>
            <h3 className="text-base font-semibold text-white">Discovered Test Cases</h3>
            <p className="text-xs text-slate-400">
              {testCases.length} individual test case{testCases.length !== 1 ? 's' : ''} parsed across {project.test_files?.length || 0} test files
            </p>
          </div>
          {testCases.length > 0 && (
            <span className="text-xs px-2.5 py-1 rounded bg-emerald-500/10 text-emerald-400 border border-emerald-500/30 font-medium">
              Ready for repeated execution
            </span>
          )}
        </div>

        {testCases.length > 0 ? (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs font-mono">
              <thead className="text-[11px] uppercase tracking-wider text-slate-400 bg-slate-800/60 border-y border-slate-800">
                <tr>
                  <th className="py-3 px-4 font-semibold">Test Name</th>
                  <th className="py-3 px-4 font-semibold">Source File</th>
                  <th className="py-3 px-4 font-semibold">Framework</th>
                  <th className="py-3 px-4 font-semibold text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/60 text-slate-300">
                {testCases.map((tc) => (
                  <tr key={tc.id} className="hover:bg-slate-850/50 transition">
                    <td className="py-3 px-4 font-semibold text-blue-400">
                      {tc.test_name}
                    </td>
                    <td className="py-3 px-4 text-slate-400">
                      {tc.test_file}
                    </td>
                    <td className="py-3 px-4 uppercase text-[10px] text-slate-400">
                      {tc.framework}
                    </td>
                    <td className="py-3 px-4 text-right">
                      <Link
                        to={`/tests/${tc.id}`}
                        className="px-2.5 py-1 rounded bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs font-sans transition"
                      >
                        Historical Telemetry
                      </Link>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <div className="py-12 text-center space-y-3">
            <div className="w-12 h-12 rounded-2xl bg-amber-500/15 text-amber-400 flex items-center justify-center mx-auto">
              <AlertTriangle className="w-6 h-6" />
            </div>
            <p className="text-sm font-semibold text-white">No test cases discovered</p>
            <p className="text-xs text-slate-400 max-w-md mx-auto">
              No existing test cases were found in this project. Please add test cases and upload the project again.
            </p>
            <Link
              to="/upload"
              className="inline-flex items-center gap-2 px-4 py-2 rounded-xl bg-blue-600 hover:bg-blue-500 text-white text-xs font-semibold transition"
            >
              Upload another project
            </Link>
          </div>
        )}
      </div>
    </div>
  );
};
