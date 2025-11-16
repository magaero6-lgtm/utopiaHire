import { useEffect, useMemo, useRef, useState } from 'react';
import LoadingSpinner from '../components/LoadingSpinner';
import Notification from '../components/Notification';
import apiClient from '../utils/apiClient';

const MODE_OPTIONS = [
  {
    value: 'enhance',
    title: 'Strengthen your core',
    description:
      'Build signature projects that elevate what you already know and translate directly into resume wins.',
  },
  {
    value: 'explore',
    title: 'Discover something new',
    description:
      'Prototype in emerging spaces to show range, adaptability, and an appetite for market-defining problems.',
  },
];

const SKILL_OPTIONS = [
  'Python',
  'TypeScript',
  'React',
  'Go',
  'Rust',
  'Data Engineering',
  'Machine Learning',
  'DevOps',
  'Product Strategy',
  'UI/UX',
];

const ROLE_OPTIONS = [
  'Full-stack Engineer',
  'AI Engineer',
  'Platform Engineer',
  'Product Manager',
  'Data Scientist',
  'Growth Engineer',
  'Solutions Architect',
];

function ProjectsPage() {
  const [mode, setMode] = useState('enhance');
  const [selectedSkills, setSelectedSkills] = useState([]);
  const [selectedRoles, setSelectedRoles] = useState([]);
  const [industry, setIndustry] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [result, setResult] = useState(null);
  const [supportMap, setSupportMap] = useState({});
  const [supportLoading, setSupportLoading] = useState({});
  const [supportError, setSupportError] = useState({});
  const [savingProjects, setSavingProjects] = useState({});
  const [savedProjects, setSavedProjects] = useState(new Set());
  const requestController = useRef(null);

  const hasSelections = useMemo(
    () =>
      selectedSkills.length > 0 ||
      selectedRoles.length > 0 ||
      industry.trim() !== '',
    [selectedRoles.length, selectedSkills.length, industry]
  );

  const toggleSkill = (skill) => {
    setSelectedSkills((prev) =>
      prev.includes(skill)
        ? prev.filter((item) => item !== skill)
        : [...prev, skill]
    );
  };

  const toggleRole = (role) => {
    setSelectedRoles((prev) =>
      prev.includes(role)
        ? prev.filter((item) => item !== role)
        : [...prev, role]
    );
  };

  const handleSubmit = async (event) => {
    event.preventDefault();
    if (requestController.current) {
      requestController.current.abort();
    }
    setLoading(true);
    setError(null);
    try {
      const controller = new AbortController();
      requestController.current = controller;
      const response = await apiClient.post(
        '/projects/suggest',
        {
          mode,
          primary_skills: selectedSkills,
          target_roles: selectedRoles,
          industry_focus: industry.trim() || null,
        },
        { signal: controller.signal }
      );
      setResult(response.data);
      setSupportMap({});
      setSupportError({});
    } catch (err) {
      if (err.code === 'ERR_CANCELED') {
        return;
      }
      setError(
        err.response?.data?.detail ||
          'Unable to fetch project suggestions right now.'
      );
      setResult(null);
      setSupportMap({});
      setSupportError({});
    } finally {
      setLoading(false);
    }
  };

  const handleProjectHelp = async (project) => {
    const key = project.title;
    setSupportLoading((prev) => ({ ...prev, [key]: true }));
    setSupportError((prev) => ({ ...prev, [key]: null }));
    try {
      const response = await apiClient.post('/projects/help', {
        mode,
        title: project.title,
        description: project.description,
        tech_stack: project.tech_stack,
        difficulty: project.difficulty,
        outcome: project.outcome,
      });
      setSupportMap((prev) => ({ ...prev, [key]: response.data }));
    } catch (err) {
      if (err.code === 'ERR_CANCELED') {
        return;
      }
      setSupportError((prev) => ({
        ...prev,
        [key]:
          err.response?.data?.detail ||
          'Unable to gather execution steps right now.',
      }));
    } finally {
      setSupportLoading((prev) => ({ ...prev, [key]: false }));
    }
  };

  const saveProject = async (project) => {
    const key = project.title;
    setSavingProjects((prev) => ({ ...prev, [key]: true }));
    try {
      await apiClient.post('/saved-projects', {
        mode,
        title: project.title,
        description: project.description,
        tech_stack: project.tech_stack,
        difficulty: project.difficulty,
        outcome: project.outcome,
        steps: supportMap[key]?.steps || [],
        tips: supportMap[key]?.tips || [],
      });
      setSavedProjects((prev) => new Set([...prev, key]));
    } catch (err) {
      setError('Failed to save project.');
    } finally {
      setSavingProjects((prev) => ({ ...prev, [key]: false }));
    }
  };

  useEffect(
    () => () => {
      if (requestController.current) {
        requestController.current.abort();
      }
    },
    []
  );

  return (
    <div className="page-shell">
      <section className="page-header">
        <div className="max-w-4xl space-y-4">
          <span className="chip bg-emerald-500/15 text-emerald-600 dark:bg-emerald-500/25 dark:text-emerald-200">
            Portfolio accelerator
          </span>
          <h1 className="text-4xl font-black text-slate-900 dark:text-white">
            Market-aligned Project Coach
          </h1>
          <p className="text-base leading-relaxed text-slate-600 dark:text-slate-300">
            Pair your next build with measurable impact. We blend market data,
            AI guidance, and your focus areas to recommend projects that
            recruiters want to see in 2025 portfolios.
          </p>
        </div>
      </section>

      <form onSubmit={handleSubmit} className="glass-card space-y-10 p-10">
        <div className="grid gap-4 md:grid-cols-2">
          {MODE_OPTIONS.map((option) => {
            const isActive = option.value === mode;
            return (
              <button
                key={option.value}
                type="button"
                onClick={() => setMode(option.value)}
                className={`flex w-full flex-col rounded-3xl border px-6 py-5 text-left transition-all duration-300 focus:outline-none focus:ring-2 focus:ring-emerald-500/60 ${
                  isActive
                    ? 'border-emerald-500/70 bg-emerald-500/10 text-emerald-700 shadow-lg dark:border-emerald-400/40 dark:bg-emerald-400/10 dark:text-emerald-100'
                    : 'border-slate-200/60 bg-white/70 text-slate-600 hover:border-emerald-300/60 hover:text-emerald-600 dark:border-slate-700/40 dark:bg-slate-900/70 dark:text-slate-300 dark:hover:border-emerald-400/40'
                }`}
              >
                <span className="text-sm font-semibold uppercase tracking-wide">
                  {option.title}
                </span>
                <span className="mt-3 text-sm leading-relaxed">
                  {option.description}
                </span>
              </button>
            );
          })}
        </div>

        <div className="grid gap-10 lg:grid-cols-[1.1fr_0.9fr]">
          <div className="space-y-6">
            <div>
              <h2 className="text-sm font-semibold uppercase tracking-wide text-slate-500 dark:text-slate-400">
                Skills to spotlight
              </h2>
              <div className="mt-3 flex flex-wrap gap-2">
                {SKILL_OPTIONS.map((skill) => {
                  const active = selectedSkills.includes(skill);
                  return (
                    <button
                      type="button"
                      key={skill}
                      onClick={() => toggleSkill(skill)}
                      className={`rounded-full px-4 py-2 text-sm font-medium transition-all ${
                        active
                          ? 'bg-indigo-500 text-white shadow-lg'
                          : 'bg-white/70 text-slate-600 shadow-inner hover:bg-indigo-500/10 hover:text-indigo-600 dark:bg-slate-900/70 dark:text-slate-300'
                      }`}
                    >
                      {skill}
                    </button>
                  );
                })}
              </div>
            </div>

            <div>
              <h2 className="text-sm font-semibold uppercase tracking-wide text-slate-500 dark:text-slate-400">
                Roles you want to target
              </h2>
              <div className="mt-3 flex flex-wrap gap-2">
                {ROLE_OPTIONS.map((role) => {
                  const active = selectedRoles.includes(role);
                  return (
                    <button
                      type="button"
                      key={role}
                      onClick={() => toggleRole(role)}
                      className={`rounded-full px-4 py-2 text-sm font-medium transition-all ${
                        active
                          ? 'bg-sky-500 text-white shadow-lg'
                          : 'bg-white/70 text-slate-600 shadow-inner hover:bg-sky-500/10 hover:text-sky-600 dark:bg-slate-900/70 dark:text-slate-300'
                      }`}
                    >
                      {role}
                    </button>
                  );
                })}
              </div>
            </div>
          </div>

          <div className="space-y-6">
            <div className="glass-card border border-slate-200/60 p-6 dark:border-slate-700/50 dark:bg-slate-900/60">
              <h3 className="text-sm font-semibold uppercase tracking-wide text-slate-500 dark:text-slate-400">
                Industry lens (optional)
              </h3>
              <p className="mt-2 text-sm text-slate-600 dark:text-slate-300">
                Tell us the sector you care about – fintech, climate, health,
                public sector – and we will tune the narrative.
              </p>
              <input
                value={industry}
                onChange={(event) => setIndustry(event.target.value)}
                placeholder="e.g. Climate tech, Generative AI, SaaS platform ops"
                className="mt-4 w-full rounded-2xl border border-slate-200/60 bg-white/80 px-4 py-3 text-sm text-slate-700 shadow-inner focus:border-emerald-400 focus:outline-none focus:ring-2 focus:ring-emerald-200 dark:border-slate-700/40 dark:bg-slate-950/60 dark:text-slate-100"
              />
            </div>
            <button
              type="submit"
              className="pill-button w-full"
              disabled={loading}
            >
              {loading ? (
                <LoadingSpinner message="Scouting projects" />
              ) : (
                'Generate project roadmap'
              )}
            </button>
            {!hasSelections && (
              <p className="text-xs italic text-slate-500 dark:text-slate-400">
                Tip: selecting skills or roles sharpens the recommendations.
              </p>
            )}
          </div>
        </div>
      </form>

      {error && (
        <Notification
          type="error"
          message={error}
          onDismiss={() => setError(null)}
        />
      )}

      {result && (
        <section className="space-y-8">
          <div className="glass-card border border-emerald-400/40 p-8 text-emerald-700 dark:border-emerald-400/30 dark:text-emerald-200">
            <h2 className="text-lg font-semibold">
              How to pitch these projects
            </h2>
            <p className="mt-3 text-sm leading-relaxed text-emerald-700/90 dark:text-emerald-200/90">
              {result.coaching}
            </p>
          </div>

          <div className="grid gap-6 md:grid-cols-2 xl:grid-cols-3">
            {result.suggestions.map((project) => (
              <div
                key={project.title}
                className="glass-card flex h-full flex-col justify-between border border-slate-200/60 p-6 dark:border-slate-700/50"
              >
                <div className="space-y-4">
                  <div>
                    <h3 className="text-lg font-semibold text-slate-900 dark:text-white">
                      {project.title}
                    </h3>
                    <p className="mt-2 text-sm leading-relaxed text-slate-600 dark:text-slate-300">
                      {project.description}
                    </p>
                  </div>
                  <div>
                    <p className="text-xs font-semibold uppercase tracking-wide text-slate-500 dark:text-slate-400">
                      Tech stack
                    </p>
                    <div className="mt-2 flex flex-wrap gap-2">
                      {project.tech_stack.map((tech) => (
                        <span
                          key={tech}
                          className="rounded-full bg-slate-100 px-3 py-1 text-xs font-medium text-slate-600 dark:bg-slate-800 dark:text-slate-200"
                        >
                          {tech}
                        </span>
                      ))}
                    </div>
                  </div>
                </div>
                <div className="mt-6 space-y-2 text-sm text-slate-600 dark:text-slate-300">
                  <p>
                    <span className="font-semibold text-slate-700 dark:text-slate-200">
                      Difficulty:
                    </span>{' '}
                    {project.difficulty}
                  </p>
                  <p>
                    <span className="font-semibold text-slate-700 dark:text-slate-200">
                      Outcome:
                    </span>{' '}
                    {project.outcome}
                  </p>
                  <p className="text-xs italic text-slate-500 dark:text-slate-400">
                    {project.why_market_relevant}
                  </p>
                  <div className="mt-4 flex gap-3">
                    <button
                      type="button"
                      onClick={() => handleProjectHelp(project)}
                      className="inline-flex items-center rounded-full border border-emerald-500/70 px-4 py-2 text-xs font-semibold uppercase tracking-wide text-emerald-600 transition hover:bg-emerald-500/10 focus:outline-none focus:ring-2 focus:ring-emerald-400 dark:border-emerald-400/50 dark:text-emerald-200"
                      disabled={supportLoading[project.title]}
                    >
                      {supportLoading[project.title]
                        ? 'Preparing guidance…'
                        : 'Get help'}
                    </button>
                    <button
                      type="button"
                      onClick={() => saveProject(project)}
                      disabled={savingProjects[project.title] || savedProjects.has(project.title)}
                      className="inline-flex items-center rounded-full border border-blue-500/70 px-4 py-2 text-xs font-semibold uppercase tracking-wide text-blue-600 transition hover:bg-blue-500/10 focus:outline-none focus:ring-2 focus:ring-blue-400 disabled:opacity-50 disabled:cursor-not-allowed dark:border-blue-400/50 dark:text-blue-200"
                    >
                      {savedProjects.has(project.title) ? '✓ Saved' : savingProjects[project.title] ? 'Saving...' : 'Save'}
                    </button>
                  </div>
                  {supportError[project.title] && (
                    <p className="mt-2 text-xs text-rose-500">
                      {supportError[project.title]}
                    </p>
                  )}
                  {supportMap[project.title] && (
                    <div className="mt-4 space-y-4 border-t border-slate-200/60 pt-4 text-xs leading-relaxed dark:border-slate-700/60">
                      <div>
                        <p className="font-semibold uppercase tracking-wide text-slate-500 dark:text-slate-400">
                          Execution steps
                        </p>
                        <ol className="mt-2 list-decimal space-y-1 pl-5 text-slate-600 dark:text-slate-300">
                          {supportMap[project.title].steps.map((step) => (
                            <li key={step}>{step}</li>
                          ))}
                        </ol>
                      </div>
                      <div>
                        <p className="font-semibold uppercase tracking-wide text-slate-500 dark:text-slate-400">
                          Tips to stand out
                        </p>
                        <ul className="mt-2 list-disc space-y-1 pl-5 text-slate-600 dark:text-slate-300">
                          {supportMap[project.title].tips.map((tip) => (
                            <li key={tip}>{tip}</li>
                          ))}
                        </ul>
                      </div>
                    </div>
                  )}
                </div>
              </div>
            ))}
          </div>
        </section>
      )}
    </div>
  );
}

export default ProjectsPage;
