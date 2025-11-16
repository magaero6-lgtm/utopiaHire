import { useEffect, useMemo, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import Notification from '../../components/Notification';
import { useFairLaunch } from '../../context/FairLaunchContext';

const REGION_OPTIONS = [
  'Africa',
  'MENA',
  'Europe',
  'Asia',
  'North America',
  'South America',
  'Oceania',
  'Remote / Global',
];

function FoundationsStage() {
  const navigate = useNavigate();
  const { progress, submitStage, routeForStage } = useFairLaunch();
  const [status, setStatus] = useState(null);
  const defaults = useMemo(
    () => ({
      full_name: '',
      preferred_name: '',
      pronouns: '',
      location: '',
      work_eligibility: '',
      job_regions: [],
      accessibility_needs: '',
      consent_data_retention: true,
      contact_email: '',
      mobility_notes: '',
    }),
    []
  );
  const [formState, setFormState] = useState(defaults);

  useEffect(() => {
    const payload = progress?.responses?.foundations;
    if (payload) {
      setFormState({ ...defaults, ...payload });
    }
  }, [defaults, progress]);

  const updateField = (field) => (event) => {
    const value =
      event.target.type === 'checkbox'
        ? event.target.checked
        : event.target.value;
    setFormState((prev) => ({ ...prev, [field]: value }));
  };

  const toggleRegion = (region) => {
    setFormState((prev) => {
      const current = new Set(prev.job_regions || []);
      if (current.has(region)) {
        current.delete(region);
      } else {
        current.add(region);
      }
      return { ...prev, job_regions: Array.from(current) };
    });
  };

  const handleSubmit = async (event) => {
    event.preventDefault();
    setStatus(null);
    try {
      const response = await submitStage('foundations', formState, {
        completed: true,
      });
      const nextStage = response?.progress?.next_stage;
      if (nextStage) {
        navigate(routeForStage(nextStage), { replace: true });
      }
      setStatus({
        type: 'success',
        message: 'Foundations saved. Moving forward!',
      });
    } catch (err) {
      setStatus({
        type: 'error',
        message: err?.response?.data?.detail ?? 'Unable to save foundations.',
      });
    }
  };

  const handleSave = async () => {
    setStatus(null);
    try {
      await submitStage('foundations', formState, { completed: false });
      setStatus({ type: 'success', message: 'Foundations data saved.' });
    } catch (err) {
      setStatus({
        type: 'error',
        message: err?.response?.data?.detail ?? 'Unable to save foundations.',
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
      <div className="grid gap-6 md:grid-cols-2">
        <label className="space-y-2">
          <span className="text-sm font-semibold text-slate-200">
            Full name
          </span>
          <input
            type="text"
            value={formState.full_name}
            onChange={updateField('full_name')}
            className="w-full rounded-xl border border-white/10 bg-slate-900/60 px-4 py-3 text-slate-100 focus:border-sky-500 focus:outline-none"
            placeholder="e.g. Ama Mensah"
            required
          />
        </label>
        <label className="space-y-2">
          <span className="text-sm font-semibold text-slate-200">
            Preferred name
          </span>
          <input
            type="text"
            value={formState.preferred_name}
            onChange={updateField('preferred_name')}
            className="w-full rounded-xl border border-white/10 bg-slate-900/60 px-4 py-3 text-slate-100 focus:border-indigo-500 focus:outline-none"
            placeholder="What should we call you?"
          />
        </label>
        <label className="space-y-2">
          <span className="text-sm font-semibold text-slate-200">Pronouns</span>
          <input
            type="text"
            value={formState.pronouns}
            onChange={updateField('pronouns')}
            className="w-full rounded-xl border border-white/10 bg-slate-900/60 px-4 py-3 text-slate-100 focus:border-indigo-500 focus:outline-none"
            placeholder="she/her, he/him, they/them..."
          />
        </label>
        <label className="space-y-2">
          <span className="text-sm font-semibold text-slate-200">
            Current location
          </span>
          <input
            type="text"
            value={formState.location}
            onChange={updateField('location')}
            className="w-full rounded-xl border border-white/10 bg-slate-900/60 px-4 py-3 text-slate-100 focus:border-sky-500 focus:outline-none"
            placeholder="City, Country"
            required
          />
        </label>
      </div>

      <div className="grid gap-6 md:grid-cols-2">
        <label className="space-y-2">
          <span className="text-sm font-semibold text-slate-200">
            Work eligibility
          </span>
          <input
            type="text"
            value={formState.work_eligibility}
            onChange={updateField('work_eligibility')}
            className="w-full rounded-xl border border-white/10 bg-slate-900/60 px-4 py-3 text-slate-100 focus:border-sky-500 focus:outline-none"
            placeholder="Eligible regions or visa status"
          />
        </label>
        <label className="space-y-2">
          <span className="text-sm font-semibold text-slate-200">
            Preferred contact email
          </span>
          <input
            type="email"
            value={formState.contact_email}
            onChange={updateField('contact_email')}
            className="w-full rounded-xl border border-white/10 bg-slate-900/60 px-4 py-3 text-slate-100 focus:border-sky-500 focus:outline-none"
            placeholder="hello@utopiahire.com"
          />
        </label>
      </div>

      <div className="space-y-3">
        <p className="text-sm font-semibold text-slate-200">
          Regions you want to target
        </p>
        <div className="flex flex-wrap gap-3">
          {REGION_OPTIONS.map((region) => {
            const selected = formState.job_regions?.includes(region);
            return (
              <button
                key={region}
                type="button"
                onClick={() => toggleRegion(region)}
                className={`rounded-full px-4 py-2 text-sm font-semibold transition ${
                  selected
                    ? 'bg-gradient-to-r from-sky-500 to-indigo-500 text-white shadow'
                    : 'bg-slate-900/60 text-slate-300 hover:bg-slate-800'
                }`}
              >
                {region}
              </button>
            );
          })}
        </div>
      </div>

      <label className="space-y-2">
        <span className="text-sm font-semibold text-slate-200">
          Accessibility and support notes
        </span>
        <textarea
          value={formState.accessibility_needs}
          onChange={updateField('accessibility_needs')}
          rows={4}
          className="w-full rounded-2xl border border-white/10 bg-slate-900/60 px-4 py-3 text-slate-100 focus:border-indigo-500 focus:outline-none"
          placeholder="Share any accommodations, schedules, or tools that help you thrive."
        />
      </label>

      <label className="space-y-2">
        <span className="text-sm font-semibold text-slate-200">
          Mobility or relocation notes
        </span>
        <textarea
          value={formState.mobility_notes}
          onChange={updateField('mobility_notes')}
          rows={3}
          className="w-full rounded-2xl border border-white/10 bg-slate-900/60 px-4 py-3 text-slate-100 focus:border-sky-500 focus:outline-none"
          placeholder="Tell us if you can relocate, travel, or prefer hybrid setups."
        />
      </label>

      <label className="flex items-center gap-3 rounded-2xl border border-white/10 bg-slate-900/60 px-5 py-4">
        <input
          type="checkbox"
          checked={Boolean(formState.consent_data_retention)}
          onChange={updateField('consent_data_retention')}
          className="h-5 w-5 rounded border-slate-700 text-sky-500 focus:ring-sky-400"
        />
        <span className="text-sm text-slate-200">
          I consent to storing these answers so FairLaunch can tailor resume
          rewrites, interview drills, and job matches. I understand I can update
          or delete this data in my privacy settings anytime.
        </span>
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
          Continue to Story & Strengths
        </button>
      </div>
    </form>
  );
}

export default FoundationsStage;
