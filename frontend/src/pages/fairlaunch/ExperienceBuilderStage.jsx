import { useEffect, useMemo, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import Notification from '../../components/Notification';
import { useFairLaunch } from '../../context/FairLaunchContext';

const RESUME_SOURCES = [
  {
    value: 'upload',
    label: 'I will upload an existing résumé or portfolio PDF',
  },
  { value: 'guided', label: 'Help me build it step by step inside FairLaunch' },
  {
    value: 'hybrid',
    label: 'I have notes and voice memos — blend them for me',
  },
];

function ExperienceBuilderStage() {
  const navigate = useNavigate();
  const { progress, submitStage, routeForStage } = useFairLaunch();
  const [status, setStatus] = useState(null);
  const defaults = useMemo(
    () => ({
      resume_source: 'guided',
      resume_url: '',
      experience_summary: '',
      key_achievements: '',
      education_highlights: '',
      certifications: '',
      preferred_tools: '',
      audio_note_url: '',
      narrative_voice: 'impact-first',
    }),
    []
  );
  const [formState, setFormState] = useState(defaults);

  useEffect(() => {
    const payload = progress?.responses?.experience_builder;
    if (payload) {
      setFormState({ ...defaults, ...payload });
    }
  }, [defaults, progress]);

  const updateField = (field) => (event) => {
    const value = event.target.value;
    setFormState((prev) => ({ ...prev, [field]: value }));
  };

  const handleSubmit = async (event) => {
    event.preventDefault();
    setStatus(null);
    try {
      const response = await submitStage('experience_builder', formState, {
        completed: true,
      });
      const nextStage = response?.progress?.next_stage;
      if (nextStage) {
        navigate(routeForStage(nextStage), { replace: true });
      }
      setStatus({
        type: 'success',
        message: 'Experience captured. Ready to target the market.',
      });
    } catch (err) {
      setStatus({
        type: 'error',
        message:
          err?.response?.data?.detail ?? 'Unable to save experience details.',
      });
    }
  };

  const handleSave = async () => {
    setStatus(null);
    try {
      await submitStage('experience_builder', formState, { completed: false });
      setStatus({ type: 'success', message: 'Experience details saved.' });
    } catch (err) {
      setStatus({
        type: 'error',
        message:
          err?.response?.data?.detail ?? 'Unable to save experience details.',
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

      <fieldset className="space-y-4">
        <legend className="text-sm font-semibold uppercase tracking-[0.2em] text-slate-300">
          How should we ingest your experience?
        </legend>
        <div className="grid gap-3 md:grid-cols-3">
          {RESUME_SOURCES.map((option) => {
            const selected = formState.resume_source === option.value;
            return (
              <label
                key={option.value}
                className={`flex h-full cursor-pointer flex-col justify-between rounded-2xl border px-5 py-4 transition ${
                  selected
                    ? 'border-sky-500 bg-sky-500/10 text-sky-100 shadow'
                    : 'border-white/10 bg-slate-900/60 text-slate-200 hover:border-sky-400/60'
                }`}
              >
                <span className="text-sm font-semibold">{option.label}</span>
                <input
                  type="radio"
                  name="resume_source"
                  className="sr-only"
                  value={option.value}
                  checked={selected}
                  onChange={updateField('resume_source')}
                />
              </label>
            );
          })}
        </div>
      </fieldset>

      <div className="grid gap-6 md:grid-cols-2">
        <label className="space-y-2">
          <span className="text-sm font-semibold text-slate-200">
            Résumé or portfolio link
          </span>
          <input
            type="url"
            value={formState.resume_url}
            onChange={updateField('resume_url')}
            className="w-full rounded-xl border border-white/10 bg-slate-900/60 px-4 py-3 text-slate-100 focus:border-indigo-500 focus:outline-none"
            placeholder="https://drive.google.com/..."
          />
        </label>
        <label className="space-y-2">
          <span className="text-sm font-semibold text-slate-200">
            Preferred narrative voice
          </span>
          <select
            value={formState.narrative_voice}
            onChange={updateField('narrative_voice')}
            className="w-full rounded-xl border border-white/10 bg-slate-900/60 px-4 py-3 text-slate-100 focus:border-sky-500 focus:outline-none"
          >
            <option value="impact-first">Impact-first and metrics heavy</option>
            <option value="story-driven">Story-driven with context</option>
            <option value="concise">Concise and punchy</option>
            <option value="experimental">Experimental and creative</option>
          </select>
        </label>
      </div>

      <label className="space-y-2">
        <span className="text-sm font-semibold text-slate-200">
          Experience summary
        </span>
        <textarea
          value={formState.experience_summary}
          onChange={updateField('experience_summary')}
          rows={4}
          className="w-full rounded-2xl border border-white/10 bg-slate-900/60 px-4 py-3 text-slate-100 focus:border-sky-500 focus:outline-none"
          placeholder="List recent roles, teams, or contexts we should know about."
        />
      </label>

      <label className="space-y-2">
        <span className="text-sm font-semibold text-slate-200">
          Key achievements to spotlight
        </span>
        <textarea
          value={formState.key_achievements}
          onChange={updateField('key_achievements')}
          rows={4}
          className="w-full rounded-2xl border border-white/10 bg-slate-900/60 px-4 py-3 text-slate-100 focus:border-indigo-500 focus:outline-none"
          placeholder="Share measurable wins, shipped outcomes, or transformations."
        />
      </label>

      <div className="grid gap-6 md:grid-cols-2">
        <label className="space-y-2">
          <span className="text-sm font-semibold text-slate-200">
            Education highlights
          </span>
          <textarea
            value={formState.education_highlights}
            onChange={updateField('education_highlights')}
            rows={3}
            className="w-full rounded-2xl border border-white/10 bg-slate-900/60 px-4 py-3 text-slate-100 focus:border-indigo-500 focus:outline-none"
            placeholder="Degrees, programs, or self-directed learning."
          />
        </label>
        <label className="space-y-2">
          <span className="text-sm font-semibold text-slate-200">
            Certifications or badges
          </span>
          <textarea
            value={formState.certifications}
            onChange={updateField('certifications')}
            rows={3}
            className="w-full rounded-2xl border border-white/10 bg-slate-900/60 px-4 py-3 text-slate-100 focus:border-indigo-500 focus:outline-none"
            placeholder="AWS SA, Google UX, Scrum Master, DataCamp..."
          />
        </label>
      </div>

      <label className="space-y-2">
        <span className="text-sm font-semibold text-slate-200">
          Tools or environments you love
        </span>
        <input
          type="text"
          value={formState.preferred_tools}
          onChange={updateField('preferred_tools')}
          className="w-full rounded-xl border border-white/10 bg-slate-900/60 px-4 py-3 text-slate-100 focus:border-indigo-500 focus:outline-none"
          placeholder="Figma, LangChain, Terraform, HubSpot..."
        />
      </label>

      <label className="space-y-2">
        <span className="text-sm font-semibold text-slate-200">
          Optional audio note (URL)
        </span>
        <input
          type="url"
          value={formState.audio_note_url}
          onChange={updateField('audio_note_url')}
          className="w-full rounded-xl border border-white/10 bg-slate-900/60 px-4 py-3 text-slate-100 focus:border-indigo-500 focus:outline-none"
          placeholder="Share a Loom, Voice Note, or drive link if you narrated your story."
        />
      </label>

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
          Continue to Market Targeting
        </button>
      </div>
    </form>
  );
}

export default ExperienceBuilderStage;
