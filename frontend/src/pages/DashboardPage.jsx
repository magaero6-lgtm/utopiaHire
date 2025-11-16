import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import apiClient from '../utils/apiClient';
import LoadingSpinner from '../components/LoadingSpinner';
import Avatar from '../components/Avatar';
import { CheckCircleIcon, UserIcon } from '../components/icons.jsx';

const quickLinks = [
  {
    href: '/resume',
    label: 'Upload resume',
    description: 'Analyze strengths and receive rewrite tips.',
  },
  {
    href: '/interview',
    label: 'Start mock interview',
    description: 'Practice responses with deterministic scoring.',
  },
  {
    href: '/jobs',
    label: 'Find matching roles',
    description: 'Discover curated opportunities by region.',
  },
];

function DashboardPage() {
  const { user } = useAuth();
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let isMounted = true;

    const fetchInsights = async () => {
      try {
        const response = await apiClient.get('/insights/career');
        if (isMounted) {
          setStats(response.data);
        }
      } catch (error) {
        console.error('Failed to load insights', error);
        if (isMounted) {
          // Provide minimal fallback only if API fails
          setStats({
            summary:
              'Start your career journey by uploading your resume and completing a mock interview.',
            metrics: [
              {
                label: 'Resume Strength',
                value: 0.0,
                description:
                  'Upload your resume to get instant AI-powered analysis.',
              },
              {
                label: 'Interview Readiness',
                value: 0.0,
                description: 'Complete a mock interview to assess your skills.',
              },
              {
                label: 'Market Alignment',
                value: 0.0,
                description: 'Complete your profile and save relevant jobs.',
              },
            ],
            weekly_plan: [
              'Upload your resume for AI analysis.',
              'Complete your first mock interview.',
              'Explore job opportunities in your region.',
            ],
            skill_gaps: [],
            recent_activity: ['Created your account. Welcome!'],
          });
        }
      } finally {
        if (isMounted) setLoading(false);
      }
    };
    fetchInsights();
    return () => {
      isMounted = false;
    };
  }, []);

  if (loading) {
    return (
      <div className="flex h-full items-center justify-center">
        <LoadingSpinner message="Loading dashboard" />
      </div>
    );
  }

  return (
    <div className="page-shell">
      <section className="page-header">
        <div className="flex flex-col gap-6 sm:flex-row sm:items-center sm:justify-between">
          <div className="flex items-center gap-4">
            <Avatar user={user} size="lg" />
            <div className="min-w-0">
              <h1 className="text-2xl font-black text-slate-900 dark:text-white">
                Welcome back, {user?.first_name}! 👋
              </h1>
              <p className="mt-2 text-sm font-medium text-slate-600 dark:text-slate-300">
                Keep momentum with curated next steps for your journey.
              </p>
            </div>
          </div>
          <div className="grid gap-3 rounded-3xl bg-white/60 px-5 py-4 text-sm shadow-inner backdrop-blur sm:text-right dark:bg-slate-900/50">
            <span className="font-semibold text-slate-700 dark:text-slate-200">
              Weekly focus: Sharpen storytelling and quantify wins.
            </span>
            <span className="text-xs uppercase tracking-wide text-slate-500 dark:text-slate-400">
              Updated {new Date().toLocaleDateString()}
            </span>
          </div>
        </div>
      </section>

      <section>
        <h2 className="mb-5 text-sm font-semibold uppercase tracking-[0.3em] text-slate-500 dark:text-slate-300">
          At a glance
        </h2>
        <div className="grid gap-6 md:grid-cols-3">
          {(stats?.metrics ?? []).map((metric) => (
            <div key={metric.label} className="glass-card p-6">
              <p className="text-xs font-semibold uppercase tracking-wide text-slate-500 dark:text-slate-300">
                {metric.label}
              </p>
              <p className="mt-4 text-4xl font-black text-sky-600 dark:text-sky-300">
                {Math.round(metric.value * 100)}%
              </p>
              <p className="mt-3 text-sm text-slate-600 dark:text-slate-300">
                {metric.description}
              </p>
            </div>
          ))}
        </div>
      </section>

      <section className="grid gap-8 lg:grid-cols-[2fr,1fr]">
        <div className="space-y-8">
          <div className="glass-card p-8">
            <div className="flex items-center justify-between">
              <h3 className="text-xl font-bold text-slate-900 dark:text-white">
                Next steps
              </h3>
              <span className="chip bg-sky-100/80 text-sky-600 dark:bg-sky-500/30 dark:text-sky-200">
                Action plan
              </span>
            </div>
            <ul className="mt-6 grid gap-5 md:grid-cols-2">
              {quickLinks.map((link) => (
                <li
                  key={link.href}
                  className="rounded-2xl border border-slate-200/70 bg-white p-6 shadow-sm transition hover:-translate-y-1 hover:shadow-xl dark:border-slate-700/60 dark:bg-slate-900"
                >
                  <Link
                    to={link.href}
                    className="text-lg font-semibold text-sky-600 transition hover:text-indigo-500 dark:text-sky-300 dark:hover:text-indigo-200"
                  >
                    {link.label}
                  </Link>
                  <p className="mt-3 text-sm text-slate-600 dark:text-slate-300">
                    {link.description}
                  </p>
                </li>
              ))}
            </ul>
          </div>

          <div className="glass-card p-8">
            <h3 className="text-lg font-semibold text-slate-900 dark:text-white">
              Recent activity
            </h3>
            <ul className="mt-5 space-y-4 text-sm text-slate-600 dark:text-slate-300">
              {(stats?.recent_activity || []).length > 0 ? (
                (stats?.recent_activity || []).map((activity, index) => (
                  <li key={index} className="flex items-start gap-3">
                    <span className="mt-1 flex h-6 w-6 items-center justify-center rounded-full bg-sky-500/20 text-sky-600 dark:bg-sky-500/30 dark:text-sky-200">
                      <CheckCircleIcon size={14} strokeWidth={1.8} />
                    </span>
                    {activity}
                  </li>
                ))
              ) : (
                <li className="flex items-start gap-3">
                  <span className="mt-1 flex h-6 w-6 items-center justify-center rounded-full bg-slate-500/20 text-slate-600 dark:bg-slate-500/30 dark:text-slate-200">
                    <CheckCircleIcon size={14} strokeWidth={1.8} />
                  </span>
                  No recent activity yet. Start by uploading your resume!
                </li>
              )}
            </ul>
          </div>
        </div>

        <div className="space-y-6">
          <div className="glass-card p-6">
            <div className="flex items-center justify-between">
              <h3 className="text-lg font-semibold text-slate-900 dark:text-white">
                Weekly plan
              </h3>
              <span className="chip bg-indigo-100/70 text-indigo-600 dark:bg-indigo-500/30 dark:text-indigo-200">
                3 tasks
              </span>
            </div>
            <ul className="mt-5 space-y-4 text-sm text-slate-600 dark:text-slate-300">
              {(stats?.weekly_plan ?? []).map((item) => (
                <li key={item} className="flex items-start gap-3">
                  <span className="mt-1 flex h-6 w-6 items-center justify-center rounded-full bg-indigo-500/15 text-indigo-600 dark:bg-indigo-500/25 dark:text-indigo-200">
                    <UserIcon size={14} strokeWidth={1.7} />
                  </span>
                  {item}
                </li>
              ))}
            </ul>
          </div>

          <div className="glass-card p-6">
            <h3 className="text-lg font-semibold text-slate-900 dark:text-white">
              Skill gaps
            </h3>
            <div className="mt-4 flex flex-wrap gap-3">
              {(stats?.skill_gaps ?? []).map((gap) => (
                <span
                  key={gap}
                  className="chip bg-gradient-to-r from-rose-500/20 to-amber-500/20 text-rose-600 dark:text-rose-200"
                >
                  {gap}
                </span>
              ))}
            </div>
          </div>
        </div>
      </section>
    </div>
  );
}

export default DashboardPage;
