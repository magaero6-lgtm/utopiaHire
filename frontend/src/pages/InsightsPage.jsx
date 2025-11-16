import { useEffect, useState } from 'react';
import LoadingSpinner from '../components/LoadingSpinner';
import Notification from '../components/Notification';
import apiClient from '../utils/apiClient';

function InsightsPage() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    let isMounted = true;
    const fetchData = async () => {
      try {
        const response = await apiClient.get('/insights/career');
        if (isMounted) setData(response.data);
      } catch (err) {
        setError('Unable to load career insights.');
      } finally {
        if (isMounted) setLoading(false);
      }
    };
    fetchData();
    return () => {
      isMounted = false;
    };
  }, []);

  if (loading) {
    return (
      <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-lg dark:border-slate-700 dark:bg-slate-800">
        <LoadingSpinner message="Compiling insights" />
      </div>
    );
  }

  if (error) {
    return (
      <Notification
        type="error"
        message={error}
        onDismiss={() => setError(null)}
      />
    );
  }

  return (
    <div className="space-y-8">
      <header className="space-y-3">
        <h1 className="text-3xl font-bold text-slate-900 dark:text-slate-100">
          Career Insights
        </h1>
        <p className="max-w-3xl text-base text-slate-600 dark:text-slate-300">
          Aggregate signal from resume performance, interview practice, and job
          matches. Use this dashboard to prioritise weekly actions.
        </p>
      </header>
      <section className="rounded-2xl border border-slate-200 bg-white p-8 shadow-lg dark:border-slate-700 dark:bg-slate-800">
        <h2 className="text-xl font-semibold text-slate-900 dark:text-slate-100">
          Summary
        </h2>
        <p className="mt-4 text-base text-slate-600 dark:text-slate-300 leading-relaxed">
          {data.summary}
        </p>
      </section>
      <section className="grid gap-6 md:grid-cols-3">
        {data.metrics.map((metric, index) => (
          <div
            key={metric.label}
            className="rounded-2xl border border-slate-200 bg-white p-8 shadow-lg dark:border-slate-700 dark:bg-slate-800"
          >
            <p className="text-sm text-slate-500 dark:text-slate-400">
              {metric.label}
            </p>
            <p
              className={`mt-2 text-2xl font-semibold ${
                index % 3 === 0
                  ? 'text-brand-600 dark:text-blue-400'
                  : index % 3 === 1
                    ? 'text-purple-600 dark:text-purple-400'
                    : 'text-accent-600 dark:text-green-400'
              }`}
            >
              {metric.value}
            </p>
            <p className="mt-1 text-xs text-slate-500 dark:text-slate-400">
              {metric.description}
            </p>
          </div>
        ))}
      </section>
      <section className="grid gap-6 md:grid-cols-2">
        <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-md dark:border-slate-700 dark:bg-slate-800">
          <h3 className="text-lg font-semibold text-slate-900 dark:text-slate-100">
            Recommendations
          </h3>
          <ul className="mt-3 space-y-2 text-sm text-slate-600 dark:text-slate-300">
            {data.recommendations.map((item) => (
              <li
                key={item.title}
                className="rounded-md bg-slate-50 px-3 py-2 dark:bg-slate-700/50"
              >
                <p className="font-medium text-slate-800 dark:text-slate-200">
                  {item.title}
                </p>
                <p className="text-xs text-slate-500 dark:text-slate-400">
                  {item.detail}
                </p>
              </li>
            ))}
          </ul>
        </div>
        <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-lg dark:border-slate-700 dark:bg-slate-800">
          <h3 className="text-lg font-semibold text-slate-900 dark:text-slate-100">
            Weekly plan
          </h3>
          <ul className="mt-3 space-y-2 text-sm text-slate-600 dark:text-slate-300">
            {data.weekly_plan.map((item) => (
              <li
                key={item}
                className="rounded-md bg-gradient-to-r from-brand-50 to-purple-50 px-3 py-2 text-brand-700 dark:from-blue-900/50 dark:to-purple-900/50 dark:text-blue-300"
              >
                {item}
              </li>
            ))}
          </ul>
          <h3 className="mt-6 text-lg font-semibold text-slate-900 dark:text-slate-100">
            Skill gaps
          </h3>
          <div className="mt-3 flex flex-wrap gap-2">
            {data.skill_gaps.map((gap) => (
              <span
                key={gap}
                className="rounded-full bg-gradient-to-r from-accent-100 to-accent-200 px-3 py-1 text-xs text-accent-700 dark:from-green-900/50 dark:to-green-800/50 dark:text-green-300"
              >
                {gap}
              </span>
            ))}
          </div>
        </div>
      </section>
    </div>
  );
}

export default InsightsPage;
