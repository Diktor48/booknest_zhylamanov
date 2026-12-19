import { useCallback, useMemo, useState, type ReactNode } from 'react';
import { AuthContext, type CurrentUser } from './auth-context';

const demoUser: CurrentUser = { id: 'demo-reader', name: 'Учебный читатель' };
const sessionKey = 'booknest:demo-session';

function readSession(): boolean {
  try {
    return sessionStorage.getItem(sessionKey) === 'active';
  } catch {
    return false;
  }
}

export function AuthProvider({ children }: { children: ReactNode }) {
  const [signedIn, setSignedIn] = useState(readSession);
  const updateSession = useCallback((active: boolean) => {
    setSignedIn(active);
    try {
      if (active) sessionStorage.setItem(sessionKey, 'active');
      else sessionStorage.removeItem(sessionKey);
    } catch {
      // Учебная сессия продолжает работать в памяти приложения.
    }
  }, []);
  const value = useMemo(() => ({
    user: signedIn ? demoUser : null,
    signIn: () => updateSession(true),
    signOut: () => updateSession(false),
  }), [signedIn, updateSession]);
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}
