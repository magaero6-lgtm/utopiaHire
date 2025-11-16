import { useEffect, useMemo, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import Notification from '../../components/Notification';
import { useFairLaunch } from '../../context/FairLaunchContext';

function ConsentLaunchStage() {
  const navigate = useNavigate();
  const { submitStage, routeForStage, progress } = useFairLaunch();
  const [status, setStatus] = useState(null);
  const defaults = useMemo(
    () => ({
      launch_consent: false,
      terms_acknowledged: false,
      availability_start_date: '',
      launch_notes: '',
    }),
    []
  );
  const [formState, setFormState] = useState(defaults);

  useEffect(() => {
    const payload = progress?.responses?.consent_launch;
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

  const canSubmit = formState.launch_consent && formState.terms_acknowledged;

  const handleSubmit = async (event) => {
    event.preventDefault();
    if (!canSubmit) {
      return;
    }
    setStatus(null);
    try {
      const response = await submitStage('consent_launch', formState, {
        completed: true,
      });
      const nextStage = response?.progress?.next_stage;
      if (nextStage) {
        navigate(routeForStage(nextStage), { replace: true });
      } else {
        navigate('/dashboard', { replace: true });
      }
      setStatus({
        type: 'success',
        message: 'You are cleared for launch! Preparing your dashboard...',
      });
    } catch (err) {
      setStatus({
        type: 'error',
        message:
          err?.response?.data?.detail ?? 'Unable to finalize launch consent.',
      });
    }
  };

  const handleSave = async () => {
    setStatus(null);
    try {
      await submitStage('consent_launch', formState, { completed: false });
      setStatus({ type: 'success', message: 'Launch declaration saved.' });
    } catch (err) {
      setStatus({
        type: 'error',
        message:
          err?.response?.data?.detail ?? 'Unable to save launch declaration.',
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

      <div className="rounded-3xl border border-white/10 bg-slate-900/60 p-6">
        <h3 className="text-xl font-semibold text-white">
          FairLaunch declaration
        </h3>
        <p className="mt-3 text-sm text-slate-300">
          We will generate your personal launch plan, seed resume rewrites, and
          activate targeted job discovery as soon as you consent. Review the
          summary and confirm when you are ready.
        </p>
      </div>

      <label className="space-y-2">
        <span className="text-sm font-semibold text-slate-200">
          When can you start interviews?
        </span>
        <input
          type="date"
          value={formState.availability_start_date}
          onChange={updateField('availability_start_date')}
          className="w-full rounded-xl border border-white/10 bg-slate-900/60 px-4 py-3 text-slate-100 focus:border-indigo-500 focus:outline-none"
        />
      </label>

      <label className="space-y-2">
        <span className="text-sm font-semibold text-slate-200">
          Anything the launch team should know before we go live?
        </span>
        <textarea
          value={formState.launch_notes}
          onChange={updateField('launch_notes')}
          rows={4}
          className="w-full rounded-2xl border border-white/10 bg-slate-900/60 px-4 py-3 text-slate-100 focus:border-sky-500 focus:outline-none"
          placeholder="Share timing constraints, sensitive info, or partner expectations."
        />
      </label>

      <label className="flex items-start gap-4 rounded-2xl border border-white/10 bg-slate-900/60 px-5 py-4">
        <input
          type="checkbox"
          checked={Boolean(formState.launch_consent)}
          onChange={updateField('launch_consent')}
          className="mt-1 h-5 w-5 rounded border-slate-700 text-sky-500 focus:ring-sky-400"
        />
        <span className="text-sm text-slate-200">
          I consent to transition into launch mode. FairLaunch can activate
          outbound sourcing, share my profile with trusted employers, and notify
          me of matched opportunities that align with the data captured above.
        </span>
      </label>

      <label className="flex items-start gap-4 rounded-2xl border border-white/10 bg-slate-900/60 px-5 py-4">
        <input
          type="checkbox"
          checked={Boolean(formState.terms_acknowledged)}
          onChange={updateField('terms_acknowledged')}
          className="mt-1 h-5 w-5 rounded border-slate-700 text-sky-500 focus:ring-sky-400"
        />
        <span className="text-sm text-slate-200">
          I acknowledge FairLaunch&apos;s privacy terms and understand I can
          pause or revoke access at any time from account settings.
        </span>
      </label>

      <div className="flex flex-col gap-4 pt-4 sm:flex-row sm:items-center sm:justify-between">
        <button
          type="button"
          onClick={handleSave}
          className="inline-flex items-center justify-center rounded-full border border-white/20 px-6 py-3 text-sm font-semibold text-slate-100 transition hover:border-sky-400 hover:text-sky-200"
        >
          Save declaration
        </button>
        <button
          type="submit"
          disabled={!canSubmit}
          className={`inline-flex items-center justify-center rounded-full px-8 py-3 text-sm font-semibold text-white shadow-lg transition ${
            canSubmit
              ? 'bg-gradient-to-r from-emerald-500 to-sky-500 hover:opacity-90'
              : 'bg-slate-700 text-slate-300 opacity-60'
          }`}
        >
          Launch my Fair search
        </button>
      </div>
    </form>
  );
}

export default ConsentLaunchStage;
