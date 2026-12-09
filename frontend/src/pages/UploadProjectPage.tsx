import React, { useState, useRef } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  UploadCloud,
  FileArchive,
  CheckCircle2,
  AlertTriangle,
  ArrowRight,
  ShieldAlert,
  Loader2,
  Code2,
  Layers,
  Sparkles,
  Info
} from 'lucide-react';
import { api } from '../services/api';
import { Project } from '../types';

export const UploadProjectPage: React.FC = () => {
  const navigate = useNavigate();
  const fileInputRef = useRef<HTMLInputElement>(null);

  const [dragActive, setDragActive] = useState(false);
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [uploadedProject, setUploadedProject] = useState<Project | null>(null);

  const handleDrag = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === 'dragenter' || e.type === 'dragover') {
      setDragActive(true);
    } else if (e.type === 'dragleave') {
      setDragActive(false);
    }
  };

  const validateAndSelectFile = (file: File) => {
    setError(null);
    if (!file.name.toLowerCase().endsWith('.zip')) {
      setError('Invalid file format. Please upload a ZIP archive (.zip).');
      return;
    }
    const maxBytes = 100 * 1024 * 1024;
    if (file.size > maxBytes) {
      setError('File size exceeds the 100MB limit.');
      return;
    }
    if (file.size === 0) {
      setError('The selected file is empty.');
      return;
    }
    setSelectedFile(file);
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      validateAndSelectFile(e.dataTransfer.files[0]);
    }
  };

  const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    e.preventDefault();
    if (e.target.files && e.target.files[0]) {
      validateAndSelectFile(e.target.files[0]);
    }
  };

  const handleUpload = async () => {
    if (!selectedFile) return;

    try {
      setUploading(true);
      setError(null);
      const res = await api.uploadProject(selectedFile);
      setUploadedProject(res);
    } catch (err: any) {
      setError(err.message || 'Failed to upload and extract project.');
    } finally {
      setUploading(false);
    }
  };

  return (
    <div className="max-w-4xl mx-auto space-y-8">
      {/* Header */}
      <div>
        <h2 className="text-2xl font-bold text-white tracking-tight">Upload Software Project</h2>
        <p className="text-sm text-slate-400 mt-1">
          Upload your repository as a complete ZIP archive. Our platform extracts it safely, detects the language & testing framework, and prepares the testing environment.
        </p>
      </div>

      {/* Upload Box */}
      <div
        className={`relative border-2 border-dashed rounded-3xl p-10 text-center transition-all ${
          dragActive
            ? 'border-blue-500 bg-blue-500/10'
            : selectedFile
            ? 'border-emerald-500/50 bg-emerald-500/5'
            : 'border-slate-800 bg-slate-900/60 hover:border-slate-700'
        }`}
        onDragEnter={handleDrag}
        onDragLeave={handleDrag}
        onDragOver={handleDrag}
        onDrop={handleDrop}
      >
        <input
          ref={fileInputRef}
          type="file"
          accept=".zip,application/zip"
          onChange={handleChange}
          className="hidden"
        />

        <div className="flex flex-col items-center justify-center space-y-4">
          <div
            className={`w-16 h-16 rounded-2xl flex items-center justify-center transition-transform ${
              selectedFile
                ? 'bg-emerald-500/20 text-emerald-400 shadow-lg shadow-emerald-500/20'
                : 'bg-blue-600/15 text-blue-400 shadow-lg shadow-blue-500/10'
            }`}
          >
            {selectedFile ? <FileArchive className="w-8 h-8" /> : <UploadCloud className="w-8 h-8" />}
          </div>

          <div>
            {selectedFile ? (
              <div>
                <p className="font-semibold text-base text-white">{selectedFile.name}</p>
                <p className="text-xs text-slate-400 mt-1">
                  {(selectedFile.size / 1024 / 1024).toFixed(2)} MB • Ready for safe extraction
                </p>
              </div>
            ) : (
              <div>
                <p className="text-base font-semibold text-slate-200">
                  Drag & drop your project ZIP file here
                </p>
                <p className="text-xs text-slate-400 mt-1">
                  Supports Python (Pytest), JavaScript (Jest), and TypeScript (Vitest) archives up to 100MB
                </p>
              </div>
            )}
          </div>

          <div className="flex items-center gap-3">
            <button
              type="button"
              onClick={() => fileInputRef.current?.click()}
              className="px-4 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs font-semibold border border-slate-700 transition"
            >
              {selectedFile ? 'Change File' : 'Browse Files'}
            </button>

            {selectedFile && !uploadedProject && (
              <button
                type="button"
                onClick={handleUpload}
                disabled={uploading}
                className="flex items-center gap-2 px-5 py-2 rounded-xl bg-blue-600 hover:bg-blue-500 text-white text-xs font-semibold shadow-lg shadow-blue-500/20 transition disabled:opacity-50"
              >
                {uploading ? (
                  <>
                    <Loader2 className="w-4 h-4 animate-spin" />
                    <span>Extracting & Analyzing...</span>
                  </>
                ) : (
                  <>
                    <span>Upload & Analyze Project</span>
                    <ArrowRight className="w-4 h-4" />
                  </>
                )}
              </button>
            )}
          </div>
        </div>
      </div>

      {/* Error Message Alert */}
      {error && (
        <div className="p-4 rounded-xl bg-red-500/10 border border-red-500/30 text-red-300 text-sm flex items-start space-x-3">
          <AlertTriangle className="w-5 h-5 text-red-400 shrink-0 mt-0.5" />
          <div>
            <p className="font-semibold text-white">Extraction / Validation Alert</p>
            <p className="text-xs text-red-300 mt-0.5">{error}</p>
          </div>
        </div>
      )}

      {/* Successful Upload & Discovery Summary Card */}
      {uploadedProject && (
        <div className="p-6 rounded-2xl bg-gradient-to-br from-slate-900 to-slate-850 border border-emerald-500/40 shadow-xl space-y-6">
          <div className="flex items-center justify-between border-b border-slate-800 pb-4">
            <div className="flex items-center space-x-3">
              <div className="w-10 h-10 rounded-xl bg-emerald-500/20 text-emerald-400 flex items-center justify-center">
                <CheckCircle2 className="w-6 h-6" />
              </div>
              <div>
                <h3 className="font-bold text-white text-base">Project Uploaded & Analyzed Successfully</h3>
                <p className="text-xs text-slate-400">Safe sandbox extraction complete with zero path traversal risks.</p>
              </div>
            </div>
            <span className="text-xs px-2.5 py-1 rounded-full bg-emerald-500/15 text-emerald-400 border border-emerald-500/30 font-medium">
              Ready for Testing
            </span>
          </div>

          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            <div className="p-3.5 rounded-xl bg-slate-950/60 border border-slate-800">
              <span className="text-[11px] font-semibold text-slate-400 uppercase tracking-wider">Project Name</span>
              <p className="text-sm font-bold text-white mt-1 truncate">{uploadedProject.project_name}</p>
            </div>
            <div className="p-3.5 rounded-xl bg-slate-950/60 border border-slate-800">
              <span className="text-[11px] font-semibold text-slate-400 uppercase tracking-wider">Language</span>
              <p className="text-sm font-bold text-cyan-400 mt-1">{uploadedProject.detected_language}</p>
            </div>
            <div className="p-3.5 rounded-xl bg-slate-950/60 border border-slate-800">
              <span className="text-[11px] font-semibold text-slate-400 uppercase tracking-wider">Framework</span>
              <p className="text-sm font-bold text-blue-400 mt-1 uppercase">{uploadedProject.detected_framework}</p>
            </div>
            <div className="p-3.5 rounded-xl bg-slate-950/60 border border-slate-800">
              <span className="text-[11px] font-semibold text-slate-400 uppercase tracking-wider">Discovered Tests</span>
              <p className="text-sm font-bold text-emerald-400 mt-1">{uploadedProject.total_test_cases} Test Cases</p>
            </div>
          </div>

          <div className="flex items-center justify-end space-x-3 pt-2">
            <button
              onClick={() => navigate(`/projects/${uploadedProject.id}`)}
              className="px-4 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs font-semibold border border-slate-700 transition"
            >
              View Project Structure
            </button>
            <button
              onClick={() => navigate(`/projects/${uploadedProject.id}/run`)}
              className="flex items-center gap-2 px-5 py-2 rounded-xl bg-blue-600 hover:bg-blue-500 text-white text-xs font-semibold shadow-lg shadow-blue-500/20 transition"
            >
              <span>Configure & Run Repeated Testing</span>
              <ArrowRight className="w-4 h-4" />
            </button>
          </div>
        </div>
      )}

      {/* Security & Isolation Callout */}
      <div className="p-5 rounded-2xl bg-slate-900/40 border border-slate-800/80 flex items-start space-x-3 text-xs text-slate-400">
        <ShieldAlert className="w-5 h-5 text-blue-400 shrink-0 mt-0.5" />
        <div className="space-y-1">
          <p className="font-semibold text-slate-300">Isolated & Secure Sandboxing Architecture</p>
          <p>
            Uploaded test archives are inspected with Zip Slip guards and executed in unprivileged non-root runner environments with strict CPU, memory, and timeout bounds. Public network access is disabled during test execution.
          </p>
        </div>
      </div>
    </div>
  );
};
