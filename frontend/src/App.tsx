import React, { Suspense, lazy } from 'react';
import { Routes, Route, Navigate } from 'react-router-dom';
import { CircularProgress, Box } from '@mui/material';
import { useSelector } from 'react-redux';
import { RootState } from '@/store';

// Layouts
import MainLayout from '@/layouts/MainLayout';
import AuthLayout from '@/layouts/AuthLayout';
import PublicLayout from '@/layouts/PublicLayout';

// Eager imports for critical paths
import LoginPage from '@/pages/auth/LoginPage';
import ForgotPasswordPage from '@/pages/auth/ForgotPasswordPage';

// Lazy imports for all other pages
const DashboardPage = lazy(() => import('@/pages/dashboard/DashboardPage'));
const CampaignListPage = lazy(() => import('@/pages/campaigns/CampaignListPage'));
const CampaignDetailPage = lazy(() => import('@/pages/campaigns/CampaignDetailPage'));
const CampaignCreatePage = lazy(() => import('@/pages/campaigns/CampaignCreatePage'));

// Feedback modules
const COFeedbackPage = lazy(() => import('@/pages/feedback/co/COFeedbackPage'));
const AlumniFeedbackPage = lazy(() => import('@/pages/feedback/alumni/AlumniFeedbackPage'));
const FeedbackModulePage = lazy(() => import('@/pages/feedback/FeedbackModulePage'));

// Analytics
const AnalyticsDashboard = lazy(() => import('@/pages/analytics/AnalyticsDashboard'));
const COAttainmentPage = lazy(() => import('@/pages/analytics/COAttainmentPage'));
const POAttainmentPage = lazy(() => import('@/pages/analytics/POAttainmentPage'));
const TrendAnalysisPage = lazy(() => import('@/pages/analytics/TrendAnalysisPage'));
const GapAnalysisPage = lazy(() => import('@/pages/analytics/GapAnalysisPage'));

// Reports
const ReportDashboard = lazy(() => import('@/pages/reports/ReportDashboard'));

// Custom Builder
const FormListPage = lazy(() => import('@/pages/feedback/custom/FormListPage'));
const FormBuilderPage = lazy(() => import('@/pages/feedback/custom/FormBuilderPage'));
const FormPreviewPage = lazy(() => import('@/pages/feedback/custom/FormPreviewPage'));

// Settings
const SystemSettingsPage = lazy(() => import('@/pages/settings/SystemSettingsPage'));

// Public
const FeedbackFormPage = lazy(() => import('@/pages/public/FeedbackFormPage'));
const ThankYouPage = lazy(() => import('@/pages/public/ThankYouPage'));

import { FeedbackType } from '@/types';

const LoadingFallback = () => (
  <Box sx={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: '50vh' }}>
    <CircularProgress />
  </Box>
);

const AuthGuard: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const isAuthenticated = useSelector((state: RootState) => state.auth.isAuthenticated);
  if (!isAuthenticated) {
    return <Navigate to="/login" replace />;
  }
  return <>{children}</>;
};

const App: React.FC = () => {
  return (
    <Suspense fallback={<LoadingFallback />}>
      <Routes>
        {/* Auth Routes */}
        <Route element={<AuthLayout />}>
          <Route path="/login" element={<LoginPage />} />
          <Route path="/forgot-password" element={<ForgotPasswordPage />} />
        </Route>

        {/* Public Feedback Routes */}
        <Route element={<PublicLayout />}>
          <Route path="/feedback/:token" element={<FeedbackFormPage />} />
          <Route path="/event/:campaignId" element={
            <Suspense fallback={<LoadingFallback />}>
              <FeedbackFormPage />
            </Suspense>
          } />
          <Route path="/thank-you" element={<ThankYouPage />} />
        </Route>

        {/* Protected Routes */}
        <Route
          element={
            <AuthGuard>
              <MainLayout />
            </AuthGuard>
          }
        >
          <Route path="/" element={<DashboardPage />} />

          {/* Campaigns */}
          <Route path="/campaigns" element={<CampaignListPage />} />
          <Route path="/campaigns/new" element={<CampaignCreatePage />} />
          <Route path="/campaigns/:id" element={<CampaignDetailPage />} />
          <Route path="/campaigns/:id/edit" element={<CampaignCreatePage />} />

          {/* CO Feedback */}
          <Route path="/co-feedback" element={<COFeedbackPage />} />

          {/* PO Feedback */}
          <Route path="/po-feedback" element={
            <FeedbackModulePage feedbackType={FeedbackType.PROGRAM_EXIT} />
          } />

          {/* Alumni */}
          <Route path="/alumni-feedback" element={<AlumniFeedbackPage />} />

          {/* Employer */}
          <Route path="/employer-feedback" element={
            <FeedbackModulePage feedbackType={FeedbackType.EMPLOYER} />
          } />

          {/* Parent */}
          <Route path="/parent-feedback" element={
            <FeedbackModulePage feedbackType={FeedbackType.PARENT} />
          } />

          {/* Faculty Self */}
          <Route path="/faculty-self-feedback" element={
            <FeedbackModulePage feedbackType={FeedbackType.FACULTY_SELF} />
          } />

          {/* Peer Review */}
          <Route path="/peer-review" element={
            <FeedbackModulePage feedbackType={FeedbackType.PEER_REVIEW} />
          } />

          {/* Curriculum */}
          <Route path="/curriculum-feedback" element={
            <FeedbackModulePage feedbackType={FeedbackType.CURRICULUM_REVIEW} />
          } />

          {/* Exit Survey */}
          <Route path="/exit-survey" element={
            <FeedbackModulePage feedbackType={FeedbackType.PROGRAM_EXIT} />
          } />

          {/* Event */}
          <Route path="/event-feedback" element={
            <FeedbackModulePage feedbackType={FeedbackType.EVENT} />
          } />

          {/* Infrastructure */}
          <Route path="/infrastructure-feedback" element={
            <FeedbackModulePage feedbackType={FeedbackType.INFRASTRUCTURE} />
          } />

          {/* Library */}
          <Route path="/library-feedback" element={
            <FeedbackModulePage feedbackType={FeedbackType.LIBRARY} />
          } />

          {/* ICT */}
          <Route path="/ict-feedback" element={
            <FeedbackModulePage feedbackType={FeedbackType.ICT} />
          } />

          {/* Placement */}
          <Route path="/placement-feedback" element={
            <FeedbackModulePage feedbackType={FeedbackType.PLACEMENT} />
          } />

          {/* Mentoring */}
          <Route path="/mentoring-feedback" element={
            <FeedbackModulePage feedbackType={FeedbackType.MENTORING} />
          } />

          {/* Internship */}
          <Route path="/internship-feedback" element={
            <FeedbackModulePage feedbackType={FeedbackType.INTERNSHIP} />
          } />

          {/* Analytics */}
          <Route path="/analytics" element={<AnalyticsDashboard />} />
          <Route path="/analytics/co-attainment" element={<COAttainmentPage />} />
          <Route path="/analytics/po-attainment" element={<POAttainmentPage />} />
          <Route path="/analytics/trends" element={<TrendAnalysisPage />} />
          <Route path="/analytics/gap-analysis" element={<GapAnalysisPage />} />

          {/* Reports */}
          <Route path="/reports" element={<ReportDashboard />} />
          <Route path="/reports/naac" element={<ReportDashboard />} />
          <Route path="/reports/history" element={<ReportDashboard />} />

          {/* Custom Builder */}
          <Route path="/custom-builder" element={<FormListPage />} />
          <Route path="/custom-builder/:id" element={<FormBuilderPage />} />
          <Route path="/custom-builder/:id/preview" element={<FormPreviewPage />} />

          {/* Settings */}
          <Route path="/settings" element={<SystemSettingsPage />} />
          <Route path="/settings/*" element={<SystemSettingsPage />} />
        </Route>

        {/* Fallback */}
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </Suspense>
  );
};

export default App;
