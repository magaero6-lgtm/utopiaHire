import { useState } from 'react';
import LoadingSpinner from '../components/LoadingSpinner';
import Notification from '../components/Notification';
import apiClient from '../utils/apiClient';

const regions = [
  'Africa',
  'MENA',
  'Europe',
  'Asia',
  'North America',
  'South America',
  'Oceania',
];

function JobsPage() {
  const [skills, setSkills] = useState(['Python', 'SQL']);
  const [skillInput, setSkillInput] = useState('');
  const [region, setRegion] = useState('Africa');
  const [results, setResults] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [savingJobs, setSavingJobs] = useState({});
  const [savedJobs, setSavedJobs] = useState(new Set());

  const addSkill = () => {
    const trimmed = skillInput.trim();
    if (trimmed && !skills.includes(trimmed)) {
      setSkills((prev) => [...prev, trimmed]);
    }
    setSkillInput('');
  };

  const removeSkill = (skill) => {
    setSkills((prev) => prev.filter((item) => item !== skill));
  };

  const handleSearch = async () => {
    setLoading(true);
    setError(null);
    try {
      const response = await apiClient.post('/jobs/match', { skills, region });
      setResults(response.data);
    } catch (err) {
      setError('Unable to compute job matches.');
    } finally {
      setLoading(false);
    }
  };

  const saveJob = async (job) => {
    const jobId = job.job_id;
    setSavingJobs((prev) => ({ ...prev, [jobId]: true }));
    try {
      await apiClient.post('/saved-jobs', {
        job_id: jobId,
        title: job.title,
        company: job.company,
        location: job.location,
        description: job.description,
        required_skills: job.required_skills || [],
        nice_to_have_skills: job.nice_to_have_skills || [],
        apply_url: job.apply_url,
        source_url: job.source_url,
        metadata: {}
      });
      setSavedJobs((prev) => new Set([...prev, jobId]));
    } catch (err) {
      setError('Failed to save job.');
    } finally {
      setSavingJobs((prev) => ({ ...prev, [jobId]: false }));
    }
  };

  return (
    <div className="space-y-8">
      <header className="space-y-3">
        <h1 className="text-3xl font-bold text-slate-900 dark:text-slate-100">
          Job Matcher
        </h1>
        <p className="max-w-2xl text-base text-slate-600 dark:text-slate-300">
          Compare your skills against curated opportunities. Scoring prioritizes
          core skill overlap (70%) and complementary skills (30%) to highlight
          realistic pathways.
        </p>
      </header>

      <div className="rounded-2xl border border-slate-200 bg-white p-8 shadow-lg dark:border-slate-700 dark:bg-slate-800">
        <div className="flex flex-wrap items-center gap-3">
          <div className="flex flex-1 flex-wrap items-center gap-2">
            {skills.map((skill) => (
              <span
                key={skill}
                className="inline-flex items-center gap-2 rounded-full bg-gradient-to-r from-brand-100 to-purple-100 px-3 py-1 text-xs text-brand-700 dark:from-blue-900/50 dark:to-purple-900/50 dark:text-blue-300"
              >
                {skill}
                <button
                  type="button"
                  onClick={() => removeSkill(skill)}
                  className="text-brand-500 hover:text-brand-700 dark:text-purple-400 dark:hover:text-purple-300"
                >
                  ×
                </button>
              </span>
            ))}
            <input
              type="text"
              value={skillInput}
              onChange={(event) => setSkillInput(event.target.value)}
              onKeyDown={(event) => {
                if (event.key === 'Enter') {
                  event.preventDefault();
                  addSkill();
                }
              }}
              placeholder="Add skill"
              className="rounded-md border border-slate-300 bg-white px-3 py-2 text-sm focus:border-brand-500 focus:outline-none focus:ring-1 focus:ring-brand-500 dark:border-slate-600 dark:bg-slate-700 dark:text-slate-100 dark:focus:border-purple-500 dark:focus:ring-purple-500"
            />
          </div>
          <select
            value={region}
            onChange={(event) => setRegion(event.target.value)}
            className="rounded-md border border-slate-300 bg-white px-3 py-2 text-sm focus:border-brand-500 focus:outline-none focus:ring-1 focus:ring-brand-500 dark:border-slate-600 dark:bg-slate-700 dark:text-slate-100 dark:focus:border-purple-500 dark:focus:ring-purple-500"
          >
            {regions.map((item) => (
              <option key={item}>{item}</option>
            ))}
          </select>
          <button
            type="button"
            onClick={handleSearch}
            className="rounded-md bg-gradient-to-r from-brand-600 to-purple-600 px-4 py-2 text-sm font-semibold text-white hover:from-brand-700 hover:to-purple-700 shadow-lg transition-all duration-300 dark:from-blue-600 dark:to-purple-600 dark:hover:from-blue-700 dark:hover:to-purple-700"
            disabled={loading}
          >
            {loading ? <LoadingSpinner message="Matching" /> : 'Find matches'}
          </button>
        </div>
        <p className="mt-4 text-xs text-slate-500 dark:text-slate-400">
          💡 Tip: include both technical and soft skills to surface broader
          matches.
        </p>
      </div>

      {error && (
        <Notification
          type="error"
          message={error}
          onDismiss={() => setError(null)}
        />
      )}

      <section className="grid gap-4">
        {loading && (
          <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-lg dark:border-slate-700 dark:bg-slate-800">
            <LoadingSpinner message="Calculating overlaps" />
          </div>
        )}
        {!loading && results.length === 0 && (
          <div className="rounded-xl border border-dashed border-slate-300 bg-white p-6 text-sm text-slate-500 shadow-lg dark:border-slate-600 dark:bg-slate-800 dark:text-slate-400">
            No matches yet. Add skills and search to view opportunities tailored
            to your region.
          </div>
        )}
        {results.map((match) => (
          <article
            key={match.job.job_id}
            className="rounded-xl border border-slate-200 bg-white p-6 shadow-lg dark:border-slate-700 dark:bg-slate-800"
          >
            <div className="flex flex-wrap items-center justify-between gap-4">
              <div>
                <h2 className="text-lg font-semibold text-slate-900 dark:text-slate-100">
                  {match.job.title}
                </h2>
                <p className="text-sm text-slate-600 dark:text-slate-300">
                  {match.job.company} · {match.job.location}
                </p>
              </div>
              <p className="rounded-full bg-gradient-to-r from-brand-50 to-purple-50 px-3 py-1 text-sm font-medium text-brand-700 dark:from-blue-900/50 dark:to-purple-900/50 dark:text-blue-300">
                Match score: {Math.round(match.match_score * 100)}%
              </p>
            </div>
            <p className="mt-3 text-sm text-slate-600 dark:text-slate-300">
              {match.job.description}
            </p>
            <div className="mt-4 grid gap-4 md:grid-cols-2">
              <div>
                <h3 className="text-xs font-semibold uppercase tracking-wide text-slate-500 dark:text-slate-400">
                  Matched skills
                </h3>
                <div className="mt-2 flex flex-wrap gap-2">
                  {match.matched_skills.map((skill) => (
                    <span
                      key={skill}
                      className="rounded-full bg-gradient-to-r from-accent-100 to-accent-200 px-3 py-1 text-xs text-accent-700 dark:from-green-900/50 dark:to-green-800/50 dark:text-green-300"
                    >
                      {skill}
                    </span>
                  ))}
                </div>
              </div>
              <div>
                <h3 className="text-xs font-semibold uppercase tracking-wide text-slate-500 dark:text-slate-400">
                  Missing skills
                </h3>
                <div className="mt-2 flex flex-wrap gap-2">
                  {match.missing_skills.map((skill) => (
                    <span
                      key={skill}
                      className="rounded-full bg-yellow-100 px-3 py-1 text-xs text-yellow-700 dark:bg-yellow-900/50 dark:text-yellow-300"
                    >
                      {skill}
                    </span>
                  ))}
                </div>
              </div>
            </div>
            <p className="mt-4 text-xs text-slate-500 dark:text-slate-400">
              {match.explanation}
            </p>
            <div className="mt-6 flex flex-wrap items-center gap-3">
              {match.job.apply_url && (
                <a
                  href={match.job.apply_url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="inline-flex items-center justify-center rounded-md bg-gradient-to-r from-brand-600 to-purple-600 px-4 py-2 text-sm font-semibold text-white shadow-md transition-all duration-300 hover:from-brand-700 hover:to-purple-700 focus:outline-none focus:ring-2 focus:ring-brand-400 focus:ring-offset-2 dark:from-blue-600 dark:to-purple-600 dark:hover:from-blue-700 dark:hover:to-purple-700"
                >
                  Apply now
                </a>
              )}
              {match.job.source_url && (
                <a
                  href={match.job.source_url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="inline-flex items-center justify-center rounded-md border border-slate-300 px-4 py-2 text-sm font-medium text-slate-600 transition-all duration-200 hover:border-brand-300 hover:text-brand-700 dark:border-slate-600 dark:text-slate-200 dark:hover:border-purple-400 dark:hover:text-purple-300"
                >
                  View posting
                </a>
              )}
              <button
                type="button"
                onClick={() => saveJob(match.job)}
                disabled={savingJobs[match.job.job_id] || savedJobs.has(match.job.job_id)}
                className="inline-flex items-center justify-center rounded-md border border-emerald-500 px-4 py-2 text-sm font-medium text-emerald-600 transition-all duration-200 hover:bg-emerald-50 disabled:opacity-50 disabled:cursor-not-allowed dark:border-emerald-400 dark:text-emerald-400 dark:hover:bg-emerald-900/20"
              >
                {savedJobs.has(match.job.job_id) ? '✓ Saved' : savingJobs[match.job.job_id] ? 'Saving...' : 'Save Job'}
              </button>
            </div>
          </article>
        ))}
      </section>
    </div>
  );
}

export default JobsPage;
