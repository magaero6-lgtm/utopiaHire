import { useEffect, useState } from 'react';
import LoadingSpinner from '../components/LoadingSpinner';
import Notification from '../components/Notification';
import apiClient from '../utils/apiClient';

function SavedJobsPage() {
  const [jobs, setJobs] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const loadJobs = async () => {
    setLoading(true);
    setError(null);
    try {
      const response = await apiClient.get('/saved-jobs');
      setJobs(response.data);
    } catch (err) {
      setError('Unable to load saved jobs.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadJobs();
  }, []);

  const removeJob = async (id) => {
    try {
      await apiClient.delete(`/saved-jobs/${id}`);
      setJobs((prev) => prev.filter((job) => job.id !== id));
    } catch (err) {
      setError('Unable to remove job.');
    }
  };

  if (loading) {
    return (
      <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-lg dark:border-slate-700 dark:bg-slate-800">
        <LoadingSpinner message="Loading saved jobs" />
      </div>
    );
  }

  return (
    <div className="space-y-8">
      <header className="space-y-3">
        <h1 className="text-3xl font-bold text-slate-900 dark:text-slate-100">
          Saved Jobs
        </h1>
        <p className="text-base text-slate-600 dark:text-slate-300">
          Track opportunities you plan to revisit. Use the apply shortcut to
          open external listings.
        </p>
      </header>
      {error && (
        <Notification
          type="error"
          message={error}
          onDismiss={() => setError(null)}
        />
      )}
      <section className="rounded-2xl border border-slate-200 bg-white p-8 shadow-lg dark:border-slate-700 dark:bg-slate-800">
        {jobs.length === 0 ? (
          <p className="text-sm text-slate-500 dark:text-slate-400">
            No saved jobs yet. Use the Job Matcher to add opportunities.
          </p>
        ) : (
          <div className="overflow-x-auto">
            <table className="min-w-full divide-y divide-slate-200 dark:divide-slate-600 text-sm">
              <thead className="bg-slate-50 dark:bg-slate-700/50 text-left text-xs font-medium uppercase tracking-wide text-slate-500 dark:text-slate-400">
                <tr>
                  <th className="px-4 py-3">Role</th>
                  <th className="px-4 py-3">Company</th>
                  <th className="px-4 py-3">Location</th>
                  <th className="px-4 py-3">Link</th>
                  <th className="px-4 py-3">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-200 dark:divide-slate-600 text-slate-600 dark:text-slate-300">
                {jobs.map((job) => (
                  <tr key={job.id}>
                    <td className="px-4 py-3 font-medium text-slate-900 dark:text-slate-100">
                      {job.title}
                    </td>
                    <td className="px-4 py-3">{job.company}</td>
                    <td className="px-4 py-3">{job.location || 'Remote'}</td>
                    <td className="px-4 py-3">
                      {job.url ? (
                        <a
                          href={job.url}
                          target="_blank"
                          rel="noreferrer"
                          className="text-brand-600 hover:text-purple-600 dark:text-blue-400 dark:hover:text-purple-400"
                        >
                          View listing
                        </a>
                      ) : (
                        <span className="text-xs text-slate-400 dark:text-slate-500">
                          Not provided
                        </span>
                      )}
                    </td>
                    <td className="px-4 py-3">
                      <div className="flex gap-2">
                        <button
                          type="button"
                          onClick={() => removeJob(job.id)}
                          className="rounded-md border border-slate-300 bg-white px-3 py-1 text-xs text-slate-600 hover:bg-slate-100 dark:border-slate-600 dark:bg-slate-700 dark:text-slate-300 dark:hover:bg-slate-600"
                        >
                          Remove
                        </button>
                        <button
                          type="button"
                          className="rounded-md bg-gradient-to-r from-brand-600 to-purple-600 px-3 py-1 text-xs font-semibold text-white hover:from-brand-700 hover:to-purple-700 shadow-lg transition-all duration-300 dark:from-blue-600 dark:to-purple-600 dark:hover:from-blue-700 dark:hover:to-purple-700"
                          onClick={() => {
                            if (job.url) window.open(job.url, '_blank');
                          }}
                        >
                          Apply
                        </button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </div>
  );
}

export default SavedJobsPage;
