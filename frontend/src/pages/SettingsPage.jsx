import { useEffect, useState } from 'react';
import LoadingSpinner from '../components/LoadingSpinner';
import Notification from '../components/Notification';
import apiClient from '../utils/apiClient';
import { useTheme } from '../context/ThemeContext';

const DEFAULT_SETTINGS = {
  email_notifications: true,
  interview_reminders: true,
  job_recommendations: true,
  daily_digest: false,
  theme: 'auto',
  store_resume_history: false,
  store_interview_history: false,
  store_job_matches: false,
  store_portfolio_projects: false,
  store_footprint_scans: false,
};

const PREFERENCE_FIELDS = [
  {
    key: 'email_notifications',
    title: 'Email notifications',
    description: 'Receive status updates about resume reviews and saved roles.',
  },
  {
    key: 'interview_reminders',
    title: 'Interview reminders',
    description:
      'Get nudges to finish practice sessions and review feedback in your inbox.',
  },
  {
    key: 'job_recommendations',
    title: 'Job recommendations',
    description:
      'Surface weekly opportunities aligned with your saved preferences.',
  },
  {
    key: 'daily_digest',
    title: 'Daily digest',
    description:
      'Opt into a short daily email summarising trends and new matches.',
  },
];

const THEME_OPTIONS = [
  { value: 'auto', label: 'Match system' },
  { value: 'light', label: 'Light' },
  { value: 'dark', label: 'Dark' },
];

const DATA_FIELDS = [
  {
    key: 'store_resume_history',
    title: 'Store resume analyses',
    description:
      'Keep previous resume scores, tips, and summaries so you can review progress over time.',
  },
  {
    key: 'store_job_matches',
    title: 'Store job match history',
    description:
      'Save recent job match runs to refine insights and highlight trends on your dashboard.',
  },
  {
    key: 'store_portfolio_projects',
    title: 'Store portfolio project plans',
    description:
      'Archive generated project roadmaps and guidance for later editing or sharing.',
  },
  {
    key: 'store_footprint_scans',
    title: 'Store footprint scan results',
    description:
      'Keep a history of digital footprint scans so you can track outstanding actions.',
  },
  {
    key: 'store_interview_history',
    title: 'Store interview practice sessions',
    description:
      'Retain mock interview scores and feedback for longitudinal performance tracking.',
  },
];

function SettingsPage() {
  const [settings, setSettings] = useState(DEFAULT_SETTINGS);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [feedback, setFeedback] = useState(null);
  const { setThemeMode } = useTheme();

  useEffect(() => {
    let active = true;
    const loadSettings = async () => {
      try {
        const response = await apiClient.get('/settings');
        if (!active) return;
        const payload = response?.data ?? DEFAULT_SETTINGS;
        const merged = { ...DEFAULT_SETTINGS, ...payload };
        setSettings(merged);
      } catch (error) {
        if (active) {
          setFeedback({
            type: 'error',
            message:
              'Unable to load preferences. Default values showing instead.',
          });
          setSettings(DEFAULT_SETTINGS);
        }
      } finally {
        if (active) setLoading(false);
      }
    };

    loadSettings();
    return () => {
      active = false;
    };
  }, []);

  const toggleSetting = (key) => {
    setSettings((prev) => ({ ...prev, [key]: !prev[key] }));
  };

  const handleThemeChange = (event) => {
    const { value } = event.target;
    setSettings((prev) => ({ ...prev, theme: value }));
    setThemeMode(value);
  };

  const handleSubmit = async (event) => {
    event.preventDefault();
    setSaving(true);
    try {
      const response = await apiClient.put('/settings', settings);
      setSettings({ ...settings, ...(response?.data ?? {}) });
      setFeedback({
        type: 'success',
        message: 'Preferences updated successfully.',
      });
    } catch (error) {
      setFeedback({
        type: 'error',
        message: 'Unable to update preferences. Try again later.',
      });
    } finally {
      setSaving(false);
    }
  };

  if (loading) {
    return (
      <div className="rounded-2xl border border-slate-200/60 bg-white p-8 shadow-lg dark:border-slate-700/50 dark:bg-slate-800">
        <LoadingSpinner message="Loading settings" />
      </div>
    );
  }

  return (
    <div className="page-shell">
      <section className="page-header">
        <div className="max-w-3xl space-y-4">
          <span className="chip bg-indigo-500/15 text-indigo-600 dark:bg-indigo-500/25 dark:text-indigo-200">
            Personalised controls
          </span>
          <h1 className="text-4xl font-black text-slate-900 dark:text-white">
            Settings
          </h1>
          <p className="text-base leading-relaxed text-slate-600 dark:text-slate-300">
            Manage notifications, reminders, and display preferences for your
            UtopiaHire workspace.
          </p>
        </div>
      </section>

      <form onSubmit={handleSubmit} className="glass-card space-y-10 p-10">
        <section className="space-y-6">
          <h2 className="text-lg font-semibold text-slate-900 dark:text-white">
            Notifications
          </h2>
          <div className="space-y-4">
            {PREFERENCE_FIELDS.map((field) => {
              const enabled = Boolean(settings[field.key]);
              return (
                <div
                  key={field.key}
                  className="flex items-start justify-between rounded-2xl border border-slate-200/60 bg-white/70 p-5 transition hover:border-indigo-300/60 dark:border-slate-700/40 dark:bg-slate-900/60"
                >
                  <div>
                    <p className="text-sm font-semibold text-slate-800 dark:text-slate-100">
                      {field.title}
                    </p>
                    <p className="mt-1 text-xs text-slate-500 dark:text-slate-400">
                      {field.description}
                    </p>
                  </div>
                  <button
                    type="button"
                    onClick={() => toggleSetting(field.key)}
                    className={`relative inline-flex h-6 w-12 items-center rounded-full transition focus:outline-none focus-visible:ring-2 focus-visible:ring-offset-2 focus-visible:ring-indigo-400 ${
                      enabled
                        ? 'bg-indigo-500/90 shadow-inner'
                        : 'bg-slate-300/80 dark:bg-slate-700'
                    }`}
                    aria-pressed={enabled}
                    aria-label={`Toggle ${field.title}`}
                  >
                    <span
                      className={`inline-block h-5 w-5 transform rounded-full bg-white shadow transition ${
                        enabled ? 'translate-x-6' : 'translate-x-1'
                      }`}
                    />
                  </button>
                </div>
              );
            })}
          </div>
        </section>

        <section className="space-y-6">
          <h2 className="text-lg font-semibold text-slate-900 dark:text-white">
            Data retention & consent
          </h2>
          <p className="text-sm text-slate-500 dark:text-slate-400">
            Control whether we store personal insights for reuse across tools.
            Your choices apply immediately.
          </p>
          <div className="space-y-4">
            {DATA_FIELDS.map((field) => {
              const enabled = Boolean(settings[field.key]);
              return (
                <div
                  key={field.key}
                  className="flex items-start justify-between rounded-2xl border border-slate-200/60 bg-white/70 p-5 transition hover:border-emerald-300/60 dark:border-slate-700/40 dark:bg-slate-900/60"
                >
                  <div>
                    <p className="text-sm font-semibold text-slate-800 dark:text-slate-100">
                      {field.title}
                    </p>
                    <p className="mt-1 text-xs text-slate-500 dark:text-slate-400">
                      {field.description}
                    </p>
                  </div>
                  <button
                    type="button"
                    onClick={() => toggleSetting(field.key)}
                    className={`relative inline-flex h-6 w-12 items-center rounded-full transition focus:outline-none focus-visible:ring-2 focus-visible:ring-offset-2 focus-visible:ring-emerald-400 ${
                      enabled
                        ? 'bg-emerald-500/90 shadow-inner'
                        : 'bg-slate-300/80 dark:bg-slate-700'
                    }`}
                    aria-pressed={enabled}
                    aria-label={`Toggle ${field.title}`}
                  >
                    <span
                      className={`inline-block h-5 w-5 transform rounded-full bg-white shadow transition ${
                        enabled ? 'translate-x-6' : 'translate-x-1'
                      }`}
                    />
                  </button>
                </div>
              );
            })}
          </div>
        </section>

        <section className="space-y-6">
          <h2 className="text-lg font-semibold text-slate-900 dark:text-white">
            Appearance
          </h2>
          <div className="rounded-2xl border border-slate-200/60 bg-white/70 p-6 dark:border-slate-700/40 dark:bg-slate-900/60">
            <label
              className="text-sm font-semibold text-slate-800 dark:text-slate-100"
              htmlFor="theme"
            >
              Theme
            </label>
            <p className="mt-1 text-xs text-slate-500 dark:text-slate-400">
              Choose how the application adapts to your device theme or stick
              with a fixed mode.
            </p>
            <select
              id="theme"
              value={settings.theme}
              onChange={handleThemeChange}
              className="mt-4 w-full rounded-xl border border-slate-200/60 bg-white px-4 py-3 text-sm text-slate-700 shadow-inner focus:border-indigo-400 focus:outline-none focus:ring-2 focus:ring-indigo-100 dark:border-slate-700/40 dark:bg-slate-950/60 dark:text-slate-100"
            >
              {THEME_OPTIONS.map((option) => (
                <option key={option.value} value={option.value}>
                  {option.label}
                </option>
              ))}
            </select>
          </div>
        </section>

        <div className="flex justify-end gap-3">
          <button type="submit" className="pill-button" disabled={saving}>
            {saving ? <LoadingSpinner message="Saving" /> : 'Save preferences'}
          </button>
        </div>
      </form>

      {/* Account Management Section */}
      <section className="glass-card p-8 mt-6">
        <h2 className="text-xl font-semibold text-slate-900 dark:text-white mb-6">
          Account Management
        </h2>
        <div className="space-y-4">
          <div className="flex items-center justify-between p-4 rounded-lg bg-slate-50 dark:bg-slate-900/50 border border-slate-200 dark:border-slate-700">
            <div>
              <h3 className="font-medium text-slate-900 dark:text-white mb-1">
                Download Your Data
              </h3>
              <p className="text-sm text-slate-600 dark:text-slate-400">
                Export all your data in JSON format
              </p>
            </div>
            <a
              href="/account-data"
              className="px-4 py-2 text-sm font-medium text-blue-600 dark:text-blue-400 hover:text-blue-700 dark:hover:text-blue-300 transition-colors"
            >
              Manage Data →
            </a>
          </div>
          <div className="flex items-center justify-between p-4 rounded-lg bg-slate-50 dark:bg-slate-900/50 border border-slate-200 dark:border-slate-700">
            <div>
              <h3 className="font-medium text-slate-900 dark:text-white mb-1">
                Get Help
              </h3>
              <p className="text-sm text-slate-600 dark:text-slate-400">
                Find answers to common questions
              </p>
            </div>
            <a
              href="/help"
              className="px-4 py-2 text-sm font-medium text-blue-600 dark:text-blue-400 hover:text-blue-700 dark:hover:text-blue-300 transition-colors"
            >
              Help Center →
            </a>
          </div>
          <div className="flex items-center justify-between p-4 rounded-lg bg-red-50 dark:bg-red-950/20 border border-red-200 dark:border-red-900">
            <div>
              <h3 className="font-medium text-red-900 dark:text-red-100 mb-1">
                Delete Account
              </h3>
              <p className="text-sm text-red-700 dark:text-red-300">
                Permanently remove your account and data
              </p>
            </div>
            <a
              href="/account-data"
              className="px-4 py-2 text-sm font-medium text-red-600 dark:text-red-400 hover:text-red-700 dark:hover:text-red-300 transition-colors"
            >
              Delete Account →
            </a>
          </div>
        </div>
      </section>

      {feedback && (
        <div className="mt-6">
          <Notification
            type={feedback.type}
            message={feedback.message}
            onDismiss={() => setFeedback(null)}
          />
        </div>
      )}
    </div>
  );
}

export default SettingsPage;
