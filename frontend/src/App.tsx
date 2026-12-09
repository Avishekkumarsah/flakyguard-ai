import React from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { MainLayout } from './layouts/MainLayout';
import { DashboardPage } from './pages/DashboardPage';
import { UploadProjectPage } from './pages/UploadProjectPage';
import { ProjectDetailsPage } from './pages/ProjectDetailsPage';
import { RunTestingPage } from './pages/RunTestingPage';
import { TestingResultsPage } from './pages/TestingResultsPage';
import { TestDetailsPage } from './pages/TestDetailsPage';
import { TestingHistoryPage } from './pages/TestingHistoryPage';

export const App: React.FC = () => {
  return (
    <Router future={{ v7_startTransition: true, v7_relativeSplatPath: true }}>
      <Routes>
        <Route path="/" element={<MainLayout />}>
          <Route index element={<DashboardPage />} />
          <Route path="upload" element={<UploadProjectPage />} />
          <Route path="projects/:id" element={<ProjectDetailsPage />} />
          <Route path="projects/:id/run" element={<RunTestingPage />} />
          <Route path="projects/:id/history" element={<TestingHistoryPage />} />
          <Route path="sessions/:sessionId" element={<TestingResultsPage />} />
          <Route path="tests/:testId" element={<TestDetailsPage />} />
          <Route path="history" element={<TestingHistoryPage />} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Route>
      </Routes>
    </Router>
  );
};

export default App;
