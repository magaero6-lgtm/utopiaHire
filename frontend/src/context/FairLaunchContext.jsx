import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useState,
} from 'react';
import apiClient from '../utils/apiClient';
import { useAuth } from './AuthContext';

const FairLaunchContext = createContext(undefined);

export function FairLaunchProvider({ children }) {
  const { setUser } = useAuth();
  const [definitions, setDefinitions] = useState([]);
  const [progress, setProgress] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const fetchDefinitions = useCallback(async () => {
    const response = await apiClient.get('/onboarding/stages');
    return response.data;
  }, []);

  const fetchProgress = useCallback(async () => {
    const response = await apiClient.get('/onboarding/progress');
    return response.data;
  }, []);

  const bootstrap = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const [stageDefs, progressPayload] = await Promise.all([
        fetchDefinitions(),
        fetchProgress(),
      ]);
      setDefinitions(stageDefs ?? []);
      setProgress(progressPayload ?? null);
    } catch (err) {
      console.error('FairLaunch bootstrap failed', err);
      setError(err);
    } finally {
      setLoading(false);
    }
  }, [fetchDefinitions, fetchProgress]);

  useEffect(() => {
    bootstrap();
  }, [bootstrap]);

  const stageOrder = useMemo(
    () => definitions.map((definition) => definition.key),
    [definitions]
  );

  const routeForStage = useCallback((stage) => {
    if (!stage) {
      return '/launch';
    }
    return `/launch/${stage}`;
  }, []);

  const submitStage = useCallback(
    async (stage, data, options = {}) => {
      const payload = {
        stage,
        data,
        completed: options.completed ?? true,
      };
      const response = await apiClient.put('/onboarding/stage', payload);
      if (response?.data?.progress) {
        setProgress(response.data.progress);
      }
      if (response?.data?.user) {
        setUser(response.data.user);
      }
      return response.data;
    },
    [setUser]
  );

  const refreshProgress = useCallback(async () => {
    const latest = await fetchProgress();
    setProgress(latest);
    return latest;
  }, [fetchProgress]);

  const allowedStages = useMemo(() => {
    if (!progress) {
      return new Set();
    }
    const stages = new Set(progress.completed_stages ?? []);
    if (progress.current_stage) {
      stages.add(progress.current_stage);
    }
    return stages;
  }, [progress]);

  const value = useMemo(
    () => ({
      definitions,
      progress,
      loading,
      error,
      stageOrder,
      routeForStage,
      submitStage,
      refreshProgress,
      allowedStages,
    }),
    [
      definitions,
      progress,
      loading,
      error,
      stageOrder,
      routeForStage,
      submitStage,
      refreshProgress,
      allowedStages,
    ]
  );

  return (
    <FairLaunchContext.Provider value={value}>
      {children}
    </FairLaunchContext.Provider>
  );
}

export function useFairLaunch() {
  const context = useContext(FairLaunchContext);
  if (!context) {
    throw new Error('useFairLaunch must be used within a FairLaunchProvider');
  }
  return context;
}
