import { useEffect, useMemo, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import Notification from '../../components/Notification';
import { useFairLaunch } from '../../context/FairLaunchContext';

const COMPANY_SIZE_OPTIONS = [
  '1-10',
  '10-50',
  '50-200',
  '200-500',
  '500-1000',
  '1000+',
];
const CULTURE_VALUES = [
  'Human-first',
  'Data-obsessed',
  'Mission-driven',
  'Fast iteration',
  'Remote native',
];
const CONTRACT_TYPES = ['Full-time', 'Contract', 'Fractional', 'Consulting'];

function MarketTargetingStage() {
  const navigate = useNavigate();
  const { progress, submitStage, routeForStage } = useFairLaunch();
  const [status, setStatus] = useState(null);
  const defaults = useMemo(
    () => ({
      target_titles: '',
      salary_range_min: '',
      salary_range_max: '',
      preferred_company_sizes: [],
      culture_signals: [],
      regions_priority: '',
      contract_preferences: [],
      must_have_keywords: '',
    }),
    []
  );
  const [formState, setFormState] = useState(defaults);

  useEffect(() => {
    const payload = progress?.responses?.market_targeting;
    if (payload) {
      setFormState({ ...defaults, ...payload });
    }
  }, [defaults, progress]);

  const updateField = (field) => (event) => {
    setFormState((prev) => ({ ...prev, [field]: event.target.value }));
  };

  const toggleCollectionValue = (field, value) => {
    setFormState((prev) => {
      const current = new Set(prev[field] || []);
      if (current.has(value)) {
        current.delete(value);
      } else {
        current.add(value);
      }
      return { ...prev, [field]: Array.from(current) };
    });
  };

  const handleSubmit = async (event) => {
    event.preventDefault();
    setStatus(null);
    try {
      const response = await submitStage('market_targeting', formState, {
        completed: true,
      });
      const nextStage = response?.progress?.next_stage;
      if (nextStage) {
        navigate(routeForStage(nextStage), { replace: true });
      }
      setStatus({
        type: 'success',
        message: 'Target markets framed. Let’s capture readiness signals.',
      });
    } catch (err) {
      setStatus({
        type: 'error',
        message:
          err?.response?.data?.detail ?? 'Unable to save market targeting.',
      });
    }
  };

  const handleSave = async () => {
    setStatus(null);
    try {
      await submitStage('market_targeting', formState, { completed: false });
      setStatus({
        type: 'success',
        message: 'Market targeting preferences saved.',
      });
    } catch (err) {
      setStatus({
        type: 'error',
        message:
          err?.response?.data?.detail ?? 'Unable to save market targeting.',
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
            Target job titles
          </span>
          <input
            type="text"
            value={formState.target_titles}
            onChange={updateField('target_titles')}
            className="w-full rounded-xl border border-white/10 bg-slate-900/60 px-4 py-3 text-slate-100 focus:border-sky-500 focus:outline-none"
            placeholder="Staff Product Manager, Head of Data, Platform Engineer..."
            required
          />
        </label>
        <label className="space-y-2">
          <span className="text-sm font-semibold text-slate-200">
            Regions or markets you want to focus on
          </span>
          <input
            type="text"
            value={formState.regions_priority}
            onChange={updateField('regions_priority')}
            className="w-full rounded-xl border border-white/10 bg-slate-900/60 px-4 py-3 text-slate-100 focus:border-indigo-500 focus:outline-none"
            placeholder="Global remote, Nairobi, Lagos, Berlin..."
          />
        </label>
      </div>

      <div className="grid gap-6 md:grid-cols-2">
        <label className="space-y-2">
          <span className="text-sm font-semibold text-slate-200">
            Salary range (minimum)
          </span>
          <input
            type="number"
            value={formState.salary_range_min}
            onChange={updateField('salary_range_min')}
            className="w-full rounded-xl border border-white/10 bg-slate-900/60 px-4 py-3 text-slate-100 focus:border-sky-500 focus:outline-none"
            placeholder="e.g. 45000"
            min={0}
          />
        </label>
        <label className="space-y-2">
          <span className="text-sm font-semibold text-slate-200">
            Salary range (maximum)
          </span>
          <input
            type="number"
            value={formState.salary_range_max}
            onChange={updateField('salary_range_max')}
            className="w-full rounded-xl border border-white/10 bg-slate-900/60 px-4 py-3 text-slate-100 focus:border-sky-500 focus:outline-none"
            placeholder="e.g. 85000"
            min={0}
          />
        </label>
      </div>

      <div className="space-y-3">
        <p className="text-sm font-semibold text-slate-200">
          Company sizes that excite you
        </p>
        <div className="flex flex-wrap gap-3">
          {COMPANY_SIZE_OPTIONS.map((size) => {
            const selected = formState.preferred_company_sizes?.includes(size);
            return (
              <button
                key={size}
                type="button"
                onClick={() =>
                  toggleCollectionValue('preferred_company_sizes', size)
                }
                className={`rounded-full px-4 py-2 text-sm font-semibold transition ${
                  selected
                    ? 'bg-gradient-to-r from-sky-500 to-indigo-500 text-white shadow'
                    : 'bg-slate-900/60 text-slate-300 hover:bg-slate-800'
                }`}
              >
                {size}
              </button>
            );
          })}
        </div>
      </div>

      <div className="space-y-3">
        <p className="text-sm font-semibold text-slate-200">
          Culture signals you care about
        </p>
        <div className="flex flex-wrap gap-3">
          {CULTURE_VALUES.map((value) => {
            const selected = formState.culture_signals?.includes(value);
            return (
              <button
                key={value}
                type="button"
                onClick={() => toggleCollectionValue('culture_signals', value)}
                className={`rounded-full px-4 py-2 text-sm font-semibold transition ${
                  selected
                    ? 'bg-emerald-500/20 text-emerald-100'
                    : 'bg-slate-900/60 text-slate-300 hover:bg-slate-800'
                }`}
              >
                {value}
              </button>
            );
          })}
        </div>
      </div>

      <div className="space-y-3">
        <p className="text-sm font-semibold text-slate-200">
          Engagement preference
        </p>
        <div className="flex flex-wrap gap-3">
          {CONTRACT_TYPES.map((type) => {
            const selected = formState.contract_preferences?.includes(type);
            return (
              <button
                key={type}
                type="button"
                onClick={() =>
                  toggleCollectionValue('contract_preferences', type)
                }
                className={`rounded-full px-4 py-2 text-sm font-semibold transition ${
                  selected
                    ? 'bg-sky-500/20 text-sky-100'
                    : 'bg-slate-900/60 text-slate-300 hover:bg-slate-800'
                }`}
              >
                {type}
              </button>
            );
          })}
        </div>
      </div>

      <label className="space-y-2">
        <span className="text-sm font-semibold text-slate-200">
          Must-have keywords or missions
        </span>
        <textarea
          value={formState.must_have_keywords}
          onChange={updateField('must_have_keywords')}
          rows={3}
          className="w-full rounded-2xl border border-white/10 bg-slate-900/60 px-4 py-3 text-slate-100 focus:border-indigo-500 focus:outline-none"
          placeholder="Carbon metrics, Ethical AI, public health, youth empowerment..."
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
          Continue to Readiness Snapshot
        </button>
      </div>
    </form>
  );
}

export default MarketTargetingStage;
