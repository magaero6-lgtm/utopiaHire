import { useState } from 'react';
import LoadingSpinner from '../components/LoadingSpinner';
import Notification from '../components/Notification';
import apiClient from '../utils/apiClient';

function FootprintPage() {
  const [targets, setTargets] = useState('https://github.com/sansan0');
  const [results, setResults] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const scan = async () => {
    setLoading(true);
    setError(null);
    try {
      const links = targets
        .split('\n')
        .map((item) => item.trim())
        .filter(Boolean);
      
      // Use enhanced scanner for better results
      const response = await apiClient.post('/footprint/scan/profiles', { links });
      setResults(response.data);
    } catch (err) {
      setError('Unable to scan digital footprint.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-8">
      <header className="space-y-3">
        <h1 className="text-3xl font-bold text-slate-900 dark:text-slate-100">
          Profile Scanner
        </h1>
        <p className="max-w-2xl text-base text-slate-600 dark:text-slate-300">
          Scan GitHub, LinkedIn, or portfolio links to extract professional information.
          Discover languages, projects, technologies, and get recommendations to improve your online presence.
        </p>
      </header>
      <div className="rounded-2xl border border-slate-200 bg-white p-8 shadow-lg dark:border-slate-700 dark:bg-slate-800">
        <textarea
          value={targets}
          onChange={(event) => setTargets(event.target.value)}
          rows={5}
          className="w-full rounded-md border border-slate-300 bg-white px-3 py-2 text-sm focus:border-brand-500 focus:outline-none focus:ring-1 focus:ring-brand-500 dark:border-slate-600 dark:bg-slate-700 dark:text-slate-100 dark:focus:border-purple-500 dark:focus:ring-purple-500"
          placeholder="Paste GitHub, LinkedIn, or portfolio URLs (one per line)&#10;e.g. https://github.com/username&#10;     https://linkedin.com/in/username&#10;     https://yourportfolio.com"
        />
        <div className="mt-6 flex justify-end">
          <button
            type="button"
            onClick={scan}
            className="rounded-md bg-gradient-to-r from-brand-600 to-purple-600 px-6 py-2 text-sm font-semibold text-white hover:from-brand-700 hover:to-purple-700 shadow-lg transition-all duration-300 dark:from-blue-600 dark:to-purple-600 dark:hover:from-blue-700 dark:hover:to-purple-700"
            disabled={loading}
          >
            {loading ? <LoadingSpinner message="Scanning" /> : 'Scan Profiles'}
          </button>
        </div>
      </div>
      {error && (
        <Notification
          type="error"
          message={error}
          onDismiss={() => setError(null)}
        />
      )}
      {loading && (
        <div className="rounded-2xl border border-slate-200 bg-white p-12 shadow-lg dark:border-slate-700 dark:bg-slate-800">
          <LoadingSpinner message="Reviewing content" />
        </div>
      )}
      {results && results.results && results.results.length > 0 && (
        <section className="space-y-6">
          {results.results.map((result, idx) => (
            <article
              key={idx}
              className="rounded-2xl border border-slate-200 bg-white p-8 shadow-lg dark:border-slate-700 dark:bg-slate-800"
            >
              <div className="flex items-start justify-between">
                <div className="flex-1">
                  <h2 className="text-xl font-bold text-slate-900 dark:text-slate-100">
                    {result.platform || 'Profile'} {result.username ? `(@${result.username})` : ''}
                  </h2>
                  {result.name && (
                    <p className="mt-1 text-sm font-medium text-slate-600 dark:text-slate-300">
                      {result.name}
                    </p>
                  )}
                  {result.bio && (
                    <p className="mt-2 text-sm text-slate-600 dark:text-slate-400">
                      {result.bio}
                    </p>
                  )}
                </div>
                <span
                  className={`rounded-full px-4 py-1.5 text-xs font-semibold ${
                    result.success
                      ? 'bg-emerald-100 text-emerald-700 dark:bg-emerald-900/50 dark:text-emerald-300'
                      : 'bg-red-100 text-red-700 dark:bg-red-900/50 dark:text-red-300'
                  }`}
                >
                  {result.success ? '✓ Success' : '✗ Failed'}
                </span>
              </div>

              {result.success && (
                <div className="mt-6 space-y-6">
                  {/* Languages */}
                  {result.languages && result.languages.length > 0 && (
                    <div>
                      <h3 className="mb-3 text-xs font-bold uppercase tracking-wide text-slate-500 dark:text-slate-400">
                        Programming Languages
                      </h3>
                      <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
                        {result.languages.map((lang, i) => (
                          <div
                            key={i}
                            className="rounded-xl border border-slate-200 bg-gradient-to-br from-blue-50 to-indigo-50 p-4 dark:border-slate-600 dark:from-blue-900/30 dark:to-indigo-900/30"
                          >
                            <div className="flex items-center justify-between">
                              <span className="font-semibold text-slate-900 dark:text-slate-100">
                                {lang.name}
                              </span>
                              <span className="text-sm font-bold text-blue-600 dark:text-blue-400">
                                {lang.percentage.toFixed(1)}%
                              </span>
                            </div>
                            <div className="mt-2 h-2 overflow-hidden rounded-full bg-slate-200 dark:bg-slate-700">
                              <div
                                className="h-full rounded-full bg-gradient-to-r from-blue-500 to-indigo-500"
                                style={{ width: `${lang.percentage}%` }}
                              />
                            </div>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}

                  {/* Technologies */}
                  {result.technologies && result.technologies.length > 0 && (
                    <div>
                      <h3 className="mb-3 text-xs font-bold uppercase tracking-wide text-slate-500 dark:text-slate-400">
                        Technologies & Tools
                      </h3>
                      <div className="flex flex-wrap gap-2">
                        {result.technologies.map((tech, i) => (
                          <span
                            key={i}
                            className="rounded-full bg-gradient-to-r from-purple-100 to-pink-100 px-4 py-1.5 text-sm font-semibold text-purple-700 dark:from-purple-900/50 dark:to-pink-900/50 dark:text-purple-300"
                          >
                            {tech}
                          </span>
                        ))}
                      </div>
                    </div>
                  )}

                  {/* Top Projects */}
                  {result.top_projects && result.top_projects.length > 0 && (
                    <div>
                      <h3 className="mb-3 text-xs font-bold uppercase tracking-wide text-slate-500 dark:text-slate-400">
                        Top Projects
                      </h3>
                      <div className="space-y-3">
                        {result.top_projects.slice(0, 5).map((project, i) => (
                          <div
                            key={i}
                            className="rounded-xl border border-slate-200 bg-slate-50 p-4 dark:border-slate-600 dark:bg-slate-700/50"
                          >
                            <div className="flex items-start justify-between">
                              <a
                                href={project.url}
                                target="_blank"
                                rel="noopener noreferrer"
                                className="font-bold text-blue-600 hover:text-blue-700 dark:text-blue-400 dark:hover:text-blue-300"
                              >
                                {project.name}
                              </a>
                              <div className="flex gap-3 text-sm">
                                {project.stars > 0 && (
                                  <span className="flex items-center gap-1 text-yellow-600 dark:text-yellow-400">
                                    <span>⭐</span>
                                    <span className="font-semibold">
                                      {project.stars.toLocaleString()}
                                    </span>
                                  </span>
                                )}
                                {project.forks > 0 && (
                                  <span className="text-slate-600 dark:text-slate-400">
                                    🔱 {project.forks.toLocaleString()}
                                  </span>
                                )}
                              </div>
                            </div>
                            {project.description && (
                              <p className="mt-2 text-sm text-slate-600 dark:text-slate-400">
                                {project.description}
                              </p>
                            )}
                            {project.language && (
                              <span className="mt-2 inline-block rounded-full bg-gradient-to-r from-emerald-100 to-teal-100 px-3 py-1 text-xs font-semibold text-emerald-700 dark:from-emerald-900/50 dark:to-teal-900/50 dark:text-emerald-300">
                                {project.language}
                              </span>
                            )}
                          </div>
                        ))}
                      </div>
                    </div>
                  )}

                  {/* Profile Stats */}
                  {(result.public_repos || result.followers || result.location) && (
                    <div className="flex flex-wrap gap-4 border-t border-slate-200 pt-4 text-sm text-slate-600 dark:border-slate-700 dark:text-slate-400">
                      {result.public_repos && (
                        <span className="flex items-center gap-1">
                          <span>📦</span>
                          <span className="font-semibold">{result.public_repos}</span> repos
                        </span>
                      )}
                      {result.followers && (
                        <span className="flex items-center gap-1">
                          <span>👥</span>
                          <span className="font-semibold">{result.followers.toLocaleString()}</span> followers
                        </span>
                      )}
                      {result.location && (
                        <span className="flex items-center gap-1">
                          <span>📍</span>
                          {result.location}
                        </span>
                      )}
                    </div>
                  )}

                  {/* Recommendations */}
                  {result.recommendations && result.recommendations.length > 0 && (
                    <div className="rounded-xl border border-amber-200 bg-amber-50 p-4 dark:border-amber-900/50 dark:bg-amber-900/20">
                      <h3 className="mb-2 text-sm font-bold text-amber-900 dark:text-amber-200">
                        💡 Recommendations
                      </h3>
                      <ul className="space-y-1 text-sm text-amber-800 dark:text-amber-300">
                        {result.recommendations.map((rec, i) => (
                          <li key={i} className="flex items-start gap-2">
                            <span className="mt-0.5">•</span>
                            <span>{rec}</span>
                          </li>
                        ))}
                      </ul>
                    </div>
                  )}
                </div>
              )}

              {!result.success && result.message && (
                <div className="mt-4 rounded-xl border border-red-200 bg-red-50 p-4 text-sm text-red-700 dark:border-red-900/50 dark:bg-red-900/20 dark:text-red-300">
                  {result.message}
                </div>
              )}
            </article>
          ))}
        </section>
      )}
    </div>
  );
}

export default FootprintPage;
