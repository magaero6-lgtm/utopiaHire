import { useEffect, useMemo } from 'react';
import { Navigate, Outlet, useLocation, useNavigate } from 'react-router-dom';
import LoadingSpinner from '../components/LoadingSpinner';
import { useFairLaunch } from '../context/FairLaunchContext';

function ProgressBar({ progress }) {
  return (
    <div className="h-2 w-full overflow-hidden rounded-full bg-slate-800/60">
      <div
        className="h-full rounded-full bg-gradient-to-r from-sky-500 via-indigo-500 to-purple-500 transition-all duration-500"
        style={{ width: `${progress}%` }}
      />
    </div>
  );
}

function OnboardingLayout() {
  const navigate = useNavigate();
  const location = useLocation();
  const {
    progress,
    definitions,
    loading,
    routeForStage,
    stageOrder,
    allowedStages,
  } = useFairLaunch();

  const currentSlug = useMemo(() => {
    const segments = location.pathname.split('/').filter(Boolean);
    return segments.length > 1 ? segments[1] : null;
  }, [location.pathname]);

  useEffect(() => {
    if (loading || !progress) {
      return;
    }

    if (progress.is_complete) {
      navigate('/dashboard', { replace: true });
      return;
    }

    const targetStage = progress.current_stage;
    if (!currentSlug) {
      navigate(routeForStage(targetStage), { replace: true });
      return;
    }

    if (!allowedStages.has(currentSlug)) {
      navigate(routeForStage(targetStage), { replace: true });
    }
  }, [allowedStages, currentSlug, loading, navigate, progress, routeForStage]);

  if (loading) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-slate-950 text-slate-100">
        <LoadingSpinner message="Loading FairLaunch Pathway" />
      </div>
    );
  }

  if (!progress) {
    return <Navigate to="/dashboard" replace />;
  }

  if (progress.is_complete) {
    return <Navigate to="/dashboard" replace />;
  }

  const completedCount = Array.isArray(progress.completed_stages)
    ? progress.completed_stages.length
    : 0;
  const totalStages = stageOrder.length > 0 ? stageOrder.length : 1;
  const completionFraction = completedCount / totalStages;
  const clamped = Math.max(0, Math.min(1, completionFraction));
  const progressPercent = Math.round(clamped * 100);

  const activeDefinition = definitions.find((def) => def.key === currentSlug);

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-950 via-slate-900 to-slate-950 text-slate-100 overflow-y-auto">
      <div className="mx-auto flex min-h-screen w-full max-w-6xl flex-col gap-8 px-6 py-10">
        <header className="rounded-3xl border border-white/10 bg-white/5 p-8 shadow-2xl backdrop-blur">
          <div className="flex flex-col gap-6 lg:flex-row lg:items-center lg:justify-between">
            <div>
              <p className="text-sm font-semibold uppercase tracking-[0.3em] text-slate-300">
                FairLaunch Pathway
              </p>
              <h1 className="mt-3 text-3xl font-extrabold text-white">
                {activeDefinition?.title ?? 'Progress'}
              </h1>
              <p className="mt-3 max-w-2xl text-sm text-slate-300">
                {activeDefinition?.headline ??
                  'We are assembling a fair, data-rich launchpad tailored to your job search.'}
              </p>
            </div>
            <div className="w-full max-w-sm space-y-4 rounded-2xl border border-white/10 bg-slate-900/60 p-5">
              <div className="flex items-center justify-between text-xs font-semibold uppercase tracking-wide text-slate-400">
                <span>Journey Progress</span>
                <span>{progressPercent}%</span>
              </div>
              <ProgressBar progress={progressPercent} />
              <div className="flex flex-wrap gap-2 text-xs text-slate-400">
                {definitions.map((definition) => {
                  const isComplete = progress.completed_stages.includes(
                    definition.key
                  );
                  const isActive = definition.key === currentSlug;
                  return (
                    <span
                      key={definition.key}
                      className={`rounded-full px-3 py-1 font-semibold ${
                        isActive
                          ? 'bg-gradient-to-r from-sky-500 to-indigo-500 text-white shadow'
                          : isComplete
                            ? 'bg-emerald-500/20 text-emerald-200'
                            : 'bg-slate-800/60 text-slate-400'
                      }`}
                    >
                      {definition.title}
                    </span>
                  );
                })}
              </div>
            </div>
          </div>
        </header>
        <main className="flex-1">
          <div className="rounded-3xl border border-white/10 bg-white/5 p-8 shadow-2xl backdrop-blur">
            {activeDefinition && (
              <div className="mb-8 space-y-2">
                <h2 className="text-2xl font-bold text-white">
                  {activeDefinition.title}
                </h2>
                <p className="text-sm text-slate-300">
                  {activeDefinition.description}
                </p>
              </div>
            )}
            <Outlet />
          </div>
        </main>
      </div>
    </div>
  );
}

export default OnboardingLayout;
