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

const ThemeContext = createContext(undefined);
const THEME_STORAGE_KEY = 'utopiahire_theme_mode';

function getInitialMode() {
  const stored = localStorage.getItem(THEME_STORAGE_KEY);
  if (stored) {
    try {
      return JSON.parse(stored);
    } catch (error) {
      return stored;
    }
  }
  return 'auto';
}

export function ThemeProvider({ children }) {
  const { token } = useAuth();
  const [themeMode, setThemeMode] = useState(getInitialMode);
  const [systemPrefersDark, setSystemPrefersDark] = useState(() => {
    if (typeof window === 'undefined' || !window.matchMedia) return false;
    return window.matchMedia('(prefers-color-scheme: dark)').matches;
  });
  const [hydratedFromServer, setHydratedFromServer] = useState(false);

  const isDark = useMemo(() => {
    if (themeMode === 'dark') return true;
    if (themeMode === 'light') return false;
    return systemPrefersDark;
  }, [themeMode, systemPrefersDark]);

  useEffect(() => {
    if (typeof window === 'undefined' || !window.matchMedia) return undefined;
    const media = window.matchMedia('(prefers-color-scheme: dark)');
    const listener = (event) => setSystemPrefersDark(event.matches);
    media.addEventListener('change', listener);
    return () => media.removeEventListener('change', listener);
  }, []);

  useEffect(() => {
    document.documentElement.classList.toggle('dark', isDark);
  }, [isDark]);

  useEffect(() => {
    localStorage.setItem(THEME_STORAGE_KEY, JSON.stringify(themeMode));
  }, [themeMode]);

  useEffect(() => {
    if (!token || hydratedFromServer) {
      return;
    }

    const controller = new AbortController();

    const hydrateSettings = async () => {
      try {
        const response = await apiClient.get('/settings', {
          signal: controller.signal,
        });
        const serverMode = response?.data?.theme;
        if (serverMode && typeof serverMode === 'string') {
          setThemeMode(serverMode);
        }
      } catch (error) {
        // Silently ignore—settings API may be unavailable during bootstrap
        console.warn('Unable to hydrate theme preferences', error);
      } finally {
        setHydratedFromServer(true);
      }
    };

    hydrateSettings();
    return () => controller.abort();
  }, [token, hydratedFromServer]);

  useEffect(() => {
    if (!token) {
      setHydratedFromServer(false);
    }
  }, [token]);

  const persistTheme = useCallback(
    async (nextMode) => {
      setThemeMode(nextMode);
      if (!token) return;
      try {
        await apiClient.put('/settings', { theme: nextMode });
      } catch (error) {
        console.warn('Unable to persist theme preference', error);
      }
    },
    [token]
  );

  const toggleTheme = useCallback(() => {
    const next = isDark ? 'light' : 'dark';
    persistTheme(next);
  }, [isDark, persistTheme]);

  const value = useMemo(
    () => ({
      isDark,
      themeMode,
      setThemeMode: persistTheme,
      toggleTheme,
    }),
    [isDark, themeMode, persistTheme, toggleTheme]
  );

  return (
    <ThemeContext.Provider value={value}>{children}</ThemeContext.Provider>
  );
}

export function useTheme() {
  const context = useContext(ThemeContext);
  if (!context) {
    throw new Error('useTheme must be used within a ThemeProvider');
  }
  return context;
}
