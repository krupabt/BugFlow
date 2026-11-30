import React, { Suspense, lazy } from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider, useAuth, getRoleDashboardPath } from './context/AuthContext';
import Sidebar from './components/Sidebar';

// Lazy loaded page components for optimal bundle splitting and fast initial paint
const Dashboard = lazy(() => import('./pages/Dashboard'));
const Issues = lazy(() => import('./pages/Issues'));
const IssueDetail = lazy(() => import('./pages/IssueDetail'));
const Projects = lazy(() => import('./pages/Projects'));
const Sprints = lazy(() => import('./pages/Sprints'));
const SprintDetail = lazy(() => import('./pages/SprintDetail'));
const Backlog = lazy(() => import('./pages/Backlog'));
const Reports = lazy(() => import('./pages/Reports'));
const Analytics = lazy(() => import('./pages/Analytics'));
const Users = lazy(() => import('./pages/Users'));
const Settings = lazy(() => import('./pages/Settings'));
const Login = lazy(() => import('./pages/Login'));
const Register = lazy(() => import('./pages/Register'));
const AuthenticationSuccess = lazy(() => import('./pages/AuthenticationSuccess'));
const CreateIssue = lazy(() => import('./pages/CreateIssue'));
const EditIssue = lazy(() => import('./pages/EditIssue'));
const CiCd = lazy(() => import('./pages/CiCd'));
const GitHubPage = lazy(() => import('./pages/GitHubPage'));

function PageSkeleton() {
  return (
    <div style={{ padding: '28px', display: 'flex', flexDirection: 'column', gap: '20px', width: '100%' }}>
      <div style={{ height: '36px', width: '240px', borderRadius: '8px', background: 'rgba(255, 255, 255, 0.06)' }} />
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: '16px' }}>
        <div style={{ height: '100px', borderRadius: '12px', background: 'rgba(255, 255, 255, 0.04)' }} />
        <div style={{ height: '100px', borderRadius: '12px', background: 'rgba(255, 255, 255, 0.04)' }} />
        <div style={{ height: '100px', borderRadius: '12px', background: 'rgba(255, 255, 255, 0.04)' }} />
        <div style={{ height: '100px', borderRadius: '12px', background: 'rgba(255, 255, 255, 0.04)' }} />
      </div>
      <div style={{ height: '360px', borderRadius: '14px', background: 'rgba(255, 255, 255, 0.03)' }} />
    </div>
  );
}

function RoleRoute({ allowedRoles, children }) {
  const { user } = useAuth();
  const userRole = (user?.role || '').toUpperCase().replace(/ /g, '_');
  
  if (!allowedRoles.includes(userRole)) {
    const fallbackPath = getRoleDashboardPath(userRole);
    return <Navigate to={fallbackPath} replace />;
  }
  return children;
}

function RoleRootRedirect() {
  const { user } = useAuth();
  const target = getRoleDashboardPath(user?.role);
  return <Navigate to={target} replace />;
}

function ProtectedLayout() {
  const { user, token, loading } = useAuth();

  if (loading) {
    return (
      <div className="loading-container" style={{ height: '100vh' }}>
        <div className="spinner"></div>
        <p>Loading BugFlow workspace...</p>
      </div>
    );
  }

  if (!token && !user) {
    return <Navigate to="/login" replace />;
  }

  return (
    <div className="app-container">
      <Sidebar />
      <main className="main-content">
        <Suspense fallback={<PageSkeleton />}>
          <Routes>
            {/* Role Dashboard Routes */}
            <Route
              path="/admin/dashboard"
              element={
                <RoleRoute allowedRoles={['ADMIN']}>
                  <Dashboard />
                </RoleRoute>
              }
            />
            <Route
              path="/manager/dashboard"
              element={
                <RoleRoute allowedRoles={['PROJECT_MANAGER']}>
                  <Dashboard />
                </RoleRoute>
              }
            />
            <Route
              path="/developer/dashboard"
              element={
                <RoleRoute allowedRoles={['DEVELOPER']}>
                  <Dashboard />
                </RoleRoute>
              }
            />
            <Route
              path="/tester/dashboard"
              element={
                <RoleRoute allowedRoles={['TESTER']}>
                  <Dashboard />
                </RoleRoute>
              }
            />

            {/* Root redirect to appropriate role dashboard */}
            <Route path="/" element={<RoleRootRedirect />} />

            {/* Feature Routes */}
            <Route path="/issues" element={<Issues />} />
            <Route path="/issues/create" element={<CreateIssue />} />
            <Route path="/issues/new" element={<CreateIssue />} />
            <Route path="/issues/:id/edit" element={<EditIssue />} />
            <Route path="/issues/:id" element={<Issues />} />
            <Route path="/my-issues" element={<Issues />} />
            <Route path="/reported-issues" element={<Issues />} />
            <Route path="/my-tests" element={<Issues />} />
            <Route path="/dashboard" element={<Dashboard />} />
            <Route path="/projects" element={<Projects />} />
            <Route path="/sprints" element={<Sprints />} />
            <Route path="/sprints/:id" element={<SprintDetail />} />
            <Route path="/backlog" element={<Backlog />} />
            <Route path="/reports" element={<Reports />} />
            <Route path="/analytics" element={<Analytics />} />
            <Route path="/github" element={<GitHubPage />} />
            <Route path="/cicd" element={<CiCd />} />
            <Route path="/users" element={<Users />} />
            <Route path="/team" element={<Users />} />
            <Route path="/settings" element={<Settings />} />
            <Route path="/comments" element={<Issues />} />
            <Route path="*" element={<RoleRootRedirect />} />
          </Routes>
        </Suspense>
      </main>
    </div>
  );
}

export default function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Suspense fallback={<div className="loading-container" style={{ height: '100vh' }}><div className="spinner"></div></div>}>
          <Routes>
            <Route path="/login" element={<Login />} />
            <Route path="/register" element={<Register />} />
            <Route path="/auth/success" element={<AuthenticationSuccess />} />
            <Route path="/login-success" element={<AuthenticationSuccess />} />
            <Route path="/*" element={<ProtectedLayout />} />
          </Routes>
        </Suspense>
      </BrowserRouter>
    </AuthProvider>
  );
}
