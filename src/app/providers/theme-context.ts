import { createContext, useContext } from 'react';
import type { Theme } from './theme-settings';

interface ThemeValue {
  theme: Theme;
  setTheme: (theme: Theme) => void;
}

export const ThemeContext = createContext<ThemeValue | null>(null);

export function useTheme(): ThemeValue {
  const value = useContext(ThemeContext);
  if (!value) throw new Error('useTheme требует ThemeProvider.');
  return value;
}
