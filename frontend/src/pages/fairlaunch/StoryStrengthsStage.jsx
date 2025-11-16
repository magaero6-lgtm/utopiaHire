import { useEffect, useMemo, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import Notification from '../../components/Notification';
import { useFairLaunch } from '../../context/FairLaunchContext';

const SENIORITY_OPTIONS = [
  'Intern',
  'Junior',
  'Mid-level',
  'Senior',
  'Lead',
  'Director',
];
const WORK_MODELS = ['Remote', 'Hybrid', 'On-site', 'Flexible'];
const WORKING_STYLES = [
  'Strategic',
  'Hands-on builder',
  'Collaborative facilitator',
  'Analytical',
];

function StoryStrengthsStage() {
  const navigate = useNavigate();
  const { progress, submitStage, routeForStage } = useFairLaunch();
  const [status, setStatus] = useState(null);
  const defaults = useMemo(
    () => ({
      career_goal_statement: '',
      target_roles: '',
      industries_of_interest: '',
      seniority_target: 'Mid-level',
      work_model: 'Remote',
      working_style: 'Collaborative facilitator',
      motivators: '',
      skill_focus: '',
      confidence_index: 65,
      adaptability_index: 65,
    }),
    []
  );
  const [formState, setFormState] = useState(defaults);

  useEffect(() => {
    const payload = progress?.responses?.story_strengths;
    if (payload) {
      setFormState({ ...defaults, ...payload });
    }
  }, [defaults, progress]);

  const updateField = (field) => (event) => {
    const value =
      event.target.type === 'range'
        ? Number(event.target.value)
        : event.target.value;
    setFormState((prev) => ({ ...prev, [field]: value }));
  };

  const handleSubmit = async (event) => {
    event.preventDefault();
    setStatus(null);
    try {
      const response = await submitStage('story_strengths', formState, {
        completed: true,
      });
      const nextStage = response?.progress?.next_stage;
      if (nextStage) {
        navigate(routeForStage(nextStage), { replace: true });
      }
      setStatus({
        type: 'success',
        message:
          'Story & strengths locked in. Let’s shape your experience next.',
      });
    } catch (err) {
      setStatus({
        type: 'error',
        message:
          err?.response?.data?.detail ?? 'Unable to save story & strengths.',
      });
    }
  };

  const handleSave = async () => {
    setStatus(null);
    try {
      await submitStage('story_strengths', formState, { completed: false });
      setStatus({
        type: 'success',
        message: 'Story & strengths saved for later.',
      });
    } catch (err) {
      setStatus({
        type: 'error',
        message:
          err?.response?.data?.detail ?? 'Unable to save story & strengths.',
      });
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

      <label className="space-y-2">
        <span className="text-sm font-semibold text-slate-200">
          Where do you want your work to go?
        </span>
        <textarea
          value={formState.career_goal_statement}
          onChange={updateField('career_goal_statement')}
          rows={4}
          className="w-full rounded-2xl border border-white/10 bg-slate-900/60 px-4 py-3 text-slate-100 focus:border-sky-500 focus:outline-none"
          placeholder="Describe the impact, roles, or missions you want next."
        />
      </label>

      <div className="grid gap-6 md:grid-cols-2">
        <label className="space-y-2">
          <span className="text-sm font-semibold text-slate-200">
            Target roles or titles
          </span>
          <input
            type="text"
            value={formState.target_roles}
            onChange={updateField('target_roles')}
            className="w-full rounded-xl border border-white/10 bg-slate-900/60 px-4 py-3 text-slate-100 focus:border-indigo-500 focus:outline-none"
            placeholder="Product Manager, Data Scientist, Growth Engineer..."
          />
        </label>
        <label className="space-y-2">
          <span className="text-sm font-semibold text-slate-200">
            Industries that energize you
          </span>
          <input
            type="text"
            value={formState.industries_of_interest}
            onChange={updateField('industries_of_interest')}
            className="w-full rounded-xl border border-white/10 bg-slate-900/60 px-4 py-3 text-slate-100 focus:border-indigo-500 focus:outline-none"
            placeholder="Climate tech, fintech, AI tooling, public impact..."
          />
        </label>
      </div>

      <div className="grid gap-6 md:grid-cols-3">
        <label className="space-y-2">
          <span className="text-sm font-semibold text-slate-200">
            Seniority target
          </span>
          <select
            value={formState.seniority_target}
            onChange={updateField('seniority_target')}
            className="w-full rounded-xl border border-white/10 bg-slate-900/60 px-4 py-3 text-slate-100 focus:border-sky-500 focus:outline-none"
          >
            {SENIORITY_OPTIONS.map((option) => (
              <option key={option} value={option}>
                {option}
              </option>
            ))}
          </select>
        </label>
        <label className="space-y-2">
          <span className="text-sm font-semibold text-slate-200">
            Preferred work model
          </span>
          <select
            value={formState.work_model}
            onChange={updateField('work_model')}
            className="w-full rounded-xl border border-white/10 bg-slate-900/60 px-4 py-3 text-slate-100 focus:border-sky-500 focus:outline-none"
          >
            {WORK_MODELS.map((option) => (
              <option key={option} value={option}>
                {option}
              </option>
            ))}
          </select>
        </label>
        <label className="space-y-2">
          <span className="text-sm font-semibold text-slate-200">
            Working style
          </span>
          <select
            value={formState.working_style}
            onChange={updateField('working_style')}
            className="w-full rounded-xl border border-white/10 bg-slate-900/60 px-4 py-3 text-slate-100 focus:border-sky-500 focus:outline-none"
          >
            {WORKING_STYLES.map((option) => (
              <option key={option} value={option}>
                {option}
              </option>
            ))}
          </select>
        </label>
      </div>

      <label className="space-y-2">
        <span className="text-sm font-semibold text-slate-200">
          What keeps you motivated?
        </span>
        <textarea
          value={formState.motivators}
          onChange={updateField('motivators')}
          rows={3}
          className="w-full rounded-2xl border border-white/10 bg-slate-900/60 px-4 py-3 text-slate-100 focus:border-indigo-500 focus:outline-none"
          placeholder="Winning trust, building communities, designing for equity..."
        />
      </label>

      <label className="space-y-2">
        <span className="text-sm font-semibold text-slate-200">
          Skill focus areas (comma separated)
        </span>
        <input
          type="text"
          value={formState.skill_focus}
          onChange={updateField('skill_focus')}
          className="w-full rounded-xl border border-white/10 bg-slate-900/60 px-4 py-3 text-slate-100 focus:border-indigo-500 focus:outline-none"
          placeholder="e.g. Customer discovery, Applied ML, GTM strategy"
        />
      </label>

      <div className="grid gap-6 md:grid-cols-2">
        <div className="rounded-2xl border border-white/10 bg-slate-900/60 p-5">
          <div className="flex items-center justify-between text-xs font-semibold uppercase tracking-wide text-slate-400">
            <span>Story confidence</span>
            <span>{formState.confidence_index}%</span>
          </div>
          <input
            type="range"
            min={0}
            max={100}
            value={formState.confidence_index}
            onChange={updateField('confidence_index')}
            className="mt-3 w-full accent-sky-500"
          />
          <p className="mt-2 text-xs text-slate-400">
            We use this to calibrate interview difficulty and resume rewrite
            tone.
          </p>
        </div>
        <div className="rounded-2xl border border-white/10 bg-slate-900/60 p-5">
          <div className="flex items-center justify-between text-xs font-semibold uppercase tracking-wide text-slate-400">
            <span>Adaptability & appetite for change</span>
            <span>{formState.adaptability_index}%</span>
          </div>
          <input
            type="range"
            min={0}
            max={100}
            value={formState.adaptability_index}
            onChange={updateField('adaptability_index')}
            className="mt-3 w-full accent-indigo-500"
          />
          <p className="mt-2 text-xs text-slate-400">
            Helps tailor project ideas and interview drills to your pace.
          </p>
        </div>
      </div>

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
          Continue to Experience Builder
        </button>
      </div>
    </form>
  );
}

export default StoryStrengthsStage;
