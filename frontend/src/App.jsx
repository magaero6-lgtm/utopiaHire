import { Routes, Route } from 'react-router-dom';
import AppLayout from './layouts/AppLayout';
import OnboardingLayout from './layouts/OnboardingLayout';
import LandingPage from './pages/LandingPage';
import LoginPage from './pages/LoginPage';
import RegisterPage from './pages/RegisterPage';
import DashboardPage from './pages/DashboardPage';
import ResumePage from './pages/ResumePage';
import InterviewChatPage from './pages/InterviewChatPage';
import InterviewResultsPage from './pages/InterviewResultsPage';
import JobsPage from './pages/JobsPage';
import FootprintPage from './pages/FootprintPage';
import InsightsPage from './pages/InsightsPage';
import ProfilePage from './pages/ProfilePage';
import SavedJobsPage from './pages/SavedJobsPage';
import ProjectsPage from './pages/ProjectsPage';
import SettingsPage from './pages/SettingsPage';
import PrivacyPage from './pages/PrivacyPage';
import TermsPage from './pages/TermsPage';
import SupportPage from './pages/SupportPage';
import HelpPage from './pages/HelpPage';
import AccountDataPage from './pages/AccountDataPage';
import FoundationsStage from './pages/fairlaunch/FoundationsStage';
import StoryStrengthsStage from './pages/fairlaunch/StoryStrengthsStage';
import ExperienceBuilderStage from './pages/fairlaunch/ExperienceBuilderStage';
import MarketTargetingStage from './pages/fairlaunch/MarketTargetingStage';
import ReadinessSnapshotStage from './pages/fairlaunch/ReadinessSnapshotStage';
import ConsentLaunchStage from './pages/fairlaunch/ConsentLaunchStage';
import ProtectedRoute from './routes/ProtectedRoute';
import { FairLaunchProvider } from './context/FairLaunchContext';
import { ThemeProvider } from './context/ThemeContext';

function App() {
  return (
    <ThemeProvider>
      <Routes>
        <Route path="/" element={<LandingPage />} />
        <Route path="/login" element={<LoginPage />} />
        <Route path="/register" element={<RegisterPage />} />
        <Route element={<ProtectedRoute />}>
          <Route
            path="/launch"
            element={
              <FairLaunchProvider>
                <OnboardingLayout />
              </FairLaunchProvider>
            }
          >
            <Route path="foundations" element={<FoundationsStage />} />
            <Route path="story_strengths" element={<StoryStrengthsStage />} />
            <Route
              path="experience_builder"
              element={<ExperienceBuilderStage />}
            />
            <Route path="market_targeting" element={<MarketTargetingStage />} />
            <Route
              path="readiness_snapshot"
              element={<ReadinessSnapshotStage />}
            />
            <Route path="consent_launch" element={<ConsentLaunchStage />} />
          </Route>
          <Route element={<AppLayout />}>
            <Route path="/dashboard" element={<DashboardPage />} />
            <Route path="/resume" element={<ResumePage />} />
            <Route path="/interview" element={<InterviewChatPage />} />
            <Route
              path="/interview/results"
              element={<InterviewResultsPage />}
            />
            <Route path="/jobs" element={<JobsPage />} />
            <Route path="/projects" element={<ProjectsPage />} />
            <Route path="/footprint" element={<FootprintPage />} />
            <Route path="/insights" element={<InsightsPage />} />
            <Route path="/profile" element={<ProfilePage />} />
            <Route path="/settings" element={<SettingsPage />} />
            <Route path="/saved-jobs" element={<SavedJobsPage />} />
            <Route path="/privacy" element={<PrivacyPage />} />
            <Route path="/terms" element={<TermsPage />} />
            <Route path="/support" element={<SupportPage />} />
            <Route path="/help" element={<HelpPage />} />
            <Route path="/account-data" element={<AccountDataPage />} />
          </Route>
        </Route>
      </Routes>
    </ThemeProvider>
  );
}

export default App;
