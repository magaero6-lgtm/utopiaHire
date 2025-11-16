import { useEffect, useMemo, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import Notification from '../../components/Notification';
import { useFairLaunch } from '../../context/FairLaunchContext';
import apiClient from '../../utils/apiClient';

const INTERVIEW_HEALTH_OPTIONS = [
  'No traction yet',
  'Getting screens',
  'Mid funnel active',
  'Final rounds',
];
const SUPPORT_NEED_OPTIONS = [
  'Resume refresh',
  'Portfolio polish',
  'Interview coaching',
  'Negotiation prep',
  'Networking strategy',
];

function ReadinessSnapshotStage() {
  const navigate = useNavigate();
  const { submitStage, routeForStage, progress } = useFairLaunch();
  const [status, setStatus] = useState(null);
  const [scanning, setScanning] = useState(false);
  const [scanResults, setScanResults] = useState(null);
  const defaults = useMemo(
    () => ({
      confidence_rating: 3,
      applications_last_month: '',
      interview_funnel_health: '',
      top_blockers: '',
      support_needs: [],
      portfolio_links: '',
      scanned_skills: [],
      scanned_projects: [],
    }),
    []
  );
  const [formState, setFormState] = useState(defaults);

  useEffect(() => {
    const payload = progress?.responses?.readiness_snapshot;
    if (payload) {
      setFormState({ ...defaults, ...payload });
    }
  }, [defaults, progress]);

  const updateField = (field) => (event) => {
    const value =
      event.target.type === 'number'
        ? Number(event.target.value)
        : event.target.value;
    setFormState((prev) => ({ ...prev, [field]: value }));
  };

  const toggleSupportNeed = (need) => {
    setFormState((prev) => {
      const current = new Set(prev.support_needs || []);
      if (current.has(need)) {
        current.delete(need);
      } else {
        current.add(need);
      }
      return { ...prev, support_needs: Array.from(current) };
    });
  };

  const handleSubmit = async (event) => {
    event.preventDefault();
    setStatus(null);
    try {
      const response = await submitStage('readiness_snapshot', formState, {
        completed: true,
      });
      const nextStage = response?.progress?.next_stage;
      if (nextStage) {
        navigate(routeForStage(nextStage), { replace: true });
      }
      setStatus({
        type: 'success',
        message: 'Readiness snapshot captured. One last step!',
      });
    } catch (err) {
      setStatus({
        type: 'error',
        message:
          err?.response?.data?.detail ?? 'Unable to save readiness snapshot.',
      });
    }
  };

  const handleSave = async () => {
    setStatus(null);
    try {
      await submitStage('readiness_snapshot', formState, { completed: false });
      setStatus({ type: 'success', message: 'Readiness insights saved.' });
    } catch (err) {
      setStatus({
        type: 'error',
        message:
          err?.response?.data?.detail ?? 'Unable to save readiness snapshot.',
      });
    }
  };

  const handleScanLinks = async () => {
    const links = formState.portfolio_links
      .split('\n')
      .map((link) => link.trim())
      .filter((link) => link && (link.startsWith('http://') || link.startsWith('https://')));

    if (links.length === 0) {
      setStatus({
        type: 'error',
        message: 'Please enter at least one valid URL (GitHub, LinkedIn, or portfolio)',
      });
      return;
    }

    setScanning(true);
    setStatus(null);
    setScanResults(null);

    try {
      const response = await apiClient.post('/footprint/scan/profiles', { links });
      setScanResults(response.data.results);

      // Extract skills and projects from results
      const allLanguages = [];
      const allTechnologies = [];
      const allProjects = [];

      response.data.results.forEach((result) => {
        if (result.success) {
          // Collect languages
          if (result.languages && Array.isArray(result.languages)) {
            result.languages.forEach((lang) => {
              if (!allLanguages.includes(lang.name)) {
                allLanguages.push(lang.name);
              }
            });
          }

          // Collect technologies
          if (result.technologies && Array.isArray(result.technologies)) {
            result.technologies.forEach((tech) => {
              if (!allTechnologies.includes(tech)) {
                allTechnologies.push(tech);
              }
            });
          }

          // Collect projects
          if (result.top_projects && Array.isArray(result.top_projects)) {
            result.top_projects.slice(0, 3).forEach((project) => {
              allProjects.push({
                name: project.name,
                description: project.description,
                stars: project.stars,
                url: project.url,
              });
            });
          }
        }
      });

      // Update form state with extracted data
      setFormState((prev) => ({
        ...prev,
        scanned_skills: [...allLanguages, ...allTechnologies],
        scanned_projects: allProjects,
      }));

      setStatus({
        type: 'success',
        message: `Scanned ${links.length} link(s) - found ${allLanguages.length + allTechnologies.length} skills and ${allProjects.length} projects!`,
      });
    } catch (err) {
      setStatus({
        type: 'error',
        message: err?.response?.data?.detail ?? 'Failed to scan profile links',
      });
    } finally {
      setScanning(false);
    }
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-8">
      {status && (
        <Notification
          type={status.type}
          message={status.message}
          onDismiss={() => setStatus(null)}
        />
      )}

      <div className="space-y-2">
        <span className="text-sm font-semibold text-slate-200">
          How confident do you feel about landing your target role?
        </span>
        <div className="flex flex-wrap gap-3">
          {[1, 2, 3, 4, 5].map((score) => (
            <button
              type="button"
              key={score}
              onClick={() =>
                setFormState((prev) => ({ ...prev, confidence_rating: score }))
              }
              className={`flex h-12 w-12 items-center justify-center rounded-full text-sm font-semibold transition ${
                formState.confidence_rating === score
                  ? 'bg-gradient-to-r from-emerald-500 to-sky-500 text-white shadow-lg'
                  : 'bg-slate-900/60 text-slate-300 hover:bg-slate-800'
              }`}
            >
              {score}
            </button>
          ))}
        </div>
      </div>

      <label className="space-y-2">
        <span className="text-sm font-semibold text-slate-200">
          Applications submitted in the past 30 days
        </span>
        <input
          type="number"
          min={0}
          value={formState.applications_last_month}
          onChange={updateField('applications_last_month')}
          className="w-full rounded-xl border border-white/10 bg-slate-900/60 px-4 py-3 text-slate-100 focus:border-sky-500 focus:outline-none"
          placeholder="e.g. 12"
        />
      </label>

      <div className="space-y-3">
        <p className="text-sm font-semibold text-slate-200">
          Where is your interview funnel today?
        </p>
        <div className="flex flex-wrap gap-3">
          {INTERVIEW_HEALTH_OPTIONS.map((option) => (
            <button
              key={option}
              type="button"
              onClick={() =>
                setFormState((prev) => ({
                  ...prev,
                  interview_funnel_health: option,
                }))
              }
              className={`rounded-full px-4 py-2 text-sm font-semibold transition ${
                formState.interview_funnel_health === option
                  ? 'bg-indigo-500/20 text-indigo-100'
                  : 'bg-slate-900/60 text-slate-300 hover:bg-slate-800'
              }`}
            >
              {option}
            </button>
          ))}
        </div>
      </div>

      <label className="space-y-2">
        <span className="text-sm font-semibold text-slate-200">
          Biggest blockers right now
        </span>
        <textarea
          value={formState.top_blockers}
          onChange={updateField('top_blockers')}
          rows={3}
          className="w-full rounded-2xl border border-white/10 bg-slate-900/60 px-4 py-3 text-slate-100 focus:border-indigo-500 focus:outline-none"
          placeholder="e.g. Not getting past recruiter screens, need stronger portfolio examples..."
        />
      </label>

      <div className="space-y-3">
        <p className="text-sm font-semibold text-slate-200">
          Where do you want the FairLaunch team to focus?
        </p>
        <div className="flex flex-wrap gap-3">
          {SUPPORT_NEED_OPTIONS.map((option) => {
            const selected = formState.support_needs?.includes(option);
            return (
              <button
                key={option}
                type="button"
                onClick={() => toggleSupportNeed(option)}
                className={`rounded-full px-4 py-2 text-sm font-semibold transition ${
                  selected
                    ? 'bg-sky-500/20 text-sky-100'
                    : 'bg-slate-900/60 text-slate-300 hover:bg-slate-800'
                }`}
              >
                {option}
              </button>
            );
          })}
        </div>
      </div>

      <label className="space-y-2">
        <span className="text-sm font-semibold text-slate-200">
          Portfolio, GitHub, or case study links
        </span>
        <textarea
          value={formState.portfolio_links}
          onChange={updateField('portfolio_links')}
          rows={3}
          className="w-full rounded-2xl border border-white/10 bg-slate-900/60 px-4 py-3 text-slate-100 focus:border-indigo-500 focus:outline-none"
          placeholder="Paste GitHub, LinkedIn, or portfolio URLs (one per line)&#10;e.g. https://github.com/yourname&#10;     https://linkedin.com/in/yourname&#10;     https://yourportfolio.com"
        />
        <button
          type="button"
          onClick={handleScanLinks}
          disabled={scanning || !formState.portfolio_links.trim()}
          className="mt-2 inline-flex items-center justify-center rounded-full bg-gradient-to-r from-emerald-500 to-teal-500 px-6 py-2 text-sm font-semibold text-white shadow-md transition hover:opacity-90 disabled:opacity-50 disabled:cursor-not-allowed"
        >
          {scanning ? (
            <>
              <svg className="mr-2 h-4 w-4 animate-spin" viewBox="0 0 24 24">
                <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" fill="none" />
                <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z" />
              </svg>
              Scanning...
            </>
          ) : (
            <>
              <svg className="mr-2 h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
              </svg>
              Scan Links for Skills & Projects
            </>
          )}
        </button>
      </label>

      {/* Scan Results Display */}
      {scanResults && scanResults.length > 0 && (
        <div className="space-y-4 rounded-2xl border border-emerald-500/30 bg-emerald-500/5 p-6">
          <h3 className="text-lg font-bold text-emerald-100">
            🎯 Profile Scan Results
          </h3>
          
          {scanResults.map((result, idx) => (
            <div key={idx} className="space-y-3 rounded-xl border border-white/10 bg-slate-900/60 p-4">
              <div className="flex items-start justify-between">
                <div>
                  <p className="font-semibold text-slate-100">
                    {result.platform || 'Profile'} {result.username ? `(@${result.username})` : ''}
                  </p>
                  {result.name && <p className="text-sm text-slate-300">{result.name}</p>}
                  {result.bio && <p className="mt-1 text-xs text-slate-400">{result.bio}</p>}
                </div>
                <span className={`rounded-full px-3 py-1 text-xs font-semibold ${
                  result.success ? 'bg-emerald-500/20 text-emerald-200' : 'bg-red-500/20 text-red-200'
                }`}>
                  {result.success ? 'Success' : 'Failed'}
                </span>
              </div>

              {result.success && (
                <>
                  {/* Languages */}
                  {result.languages && result.languages.length > 0 && (
                    <div>
                      <p className="mb-2 text-xs font-semibold uppercase tracking-wide text-slate-400">
                        Languages
                      </p>
                      <div className="flex flex-wrap gap-2">
                        {result.languages.slice(0, 5).map((lang, i) => (
                          <span
                            key={i}
                            className="rounded-full bg-sky-500/20 px-3 py-1 text-xs font-medium text-sky-200"
                          >
                            {lang.name} ({lang.percentage.toFixed(1)}%)
                          </span>
                        ))}
                      </div>
                    </div>
                  )}

                  {/* Technologies */}
                  {result.technologies && result.technologies.length > 0 && (
                    <div>
                      <p className="mb-2 text-xs font-semibold uppercase tracking-wide text-slate-400">
                        Technologies
                      </p>
                      <div className="flex flex-wrap gap-2">
                        {result.technologies.map((tech, i) => (
                          <span
                            key={i}
                            className="rounded-full bg-indigo-500/20 px-3 py-1 text-xs font-medium text-indigo-200"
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
                      <p className="mb-2 text-xs font-semibold uppercase tracking-wide text-slate-400">
                        Top Projects
                      </p>
                      <div className="space-y-2">
                        {result.top_projects.slice(0, 3).map((project, i) => (
                          <div key={i} className="rounded-lg border border-white/5 bg-slate-800/40 p-3">
                            <div className="flex items-start justify-between">
                              <a
                                href={project.url}
                                target="_blank"
                                rel="noopener noreferrer"
                                className="font-semibold text-sky-300 hover:text-sky-200"
                              >
                                {project.name}
                              </a>
                              {project.stars > 0 && (
                                <span className="text-xs text-yellow-400">
                                  ⭐ {project.stars.toLocaleString()}
                                </span>
                              )}
                            </div>
                            {project.description && (
                              <p className="mt-1 text-xs text-slate-400 line-clamp-2">
                                {project.description}
                              </p>
                            )}
                            {project.language && (
                              <span className="mt-2 inline-block rounded-full bg-purple-500/20 px-2 py-0.5 text-xs text-purple-200">
                                {project.language}
                              </span>
                            )}
                          </div>
                        ))}
                      </div>
                    </div>
                  )}

                  {/* Stats */}
                  <div className="flex gap-4 text-xs text-slate-400">
                    {result.public_repos && <span>📦 {result.public_repos} repos</span>}
                    {result.followers && <span>👥 {result.followers} followers</span>}
                    {result.location && <span>📍 {result.location}</span>}
                  </div>
                </>
              )}

              {!result.success && result.message && (
                <p className="text-sm text-red-300">{result.message}</p>
              )}
            </div>
          ))}

          {/* Extracted Skills Summary */}
          {formState.scanned_skills && formState.scanned_skills.length > 0 && (
            <div className="rounded-xl border border-emerald-500/30 bg-emerald-500/10 p-4">
              <p className="mb-2 font-semibold text-emerald-100">
                ✨ Extracted Skills ({formState.scanned_skills.length})
              </p>
              <div className="flex flex-wrap gap-2">
                {formState.scanned_skills.map((skill, i) => (
                  <span
                    key={i}
                    className="rounded-full bg-emerald-500/20 px-3 py-1 text-xs font-medium text-emerald-200"
                  >
                    {skill}
                  </span>
                ))}
              </div>
            </div>
          )}
        </div>
      )}

      <div className="flex flex-col gap-4 pt-4 sm:flex-row sm:items-center sm:justify-between">
        <button
          type="button"
          onClick={handleSave}
          className="inline-flex items-center justify-center rounded-full border border-white/20 px-6 py-3 text-sm font-semibold text-slate-100 transition hover:border-sky-400 hover:text-sky-200"
        >
          Save progress
        </button>
        <button
          type="submit"
          className="inline-flex items-center justify-center rounded-full bg-gradient-to-r from-sky-500 to-indigo-500 px-8 py-3 text-sm font-semibold text-white shadow-lg transition hover:opacity-90"
        >
          Continue to Launch Consent
        </button>
      </div>
    </form>
  );
}

export default ReadinessSnapshotStage;
