import { useCallback, useEffect, useMemo, useState, type ReactNode } from 'react';
import { z } from 'zod';
import { booknest, setSession } from '../../../api/client';
import { AuthContext, type CurrentUser } from './auth-context';

const profile = z.object({ id: z.number(), email: z.string(), role: z.enum(['member', 'librarian']) });

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<CurrentUser | null>(null);
  const signOut = useCallback(() => {
    setSession(null);
    setUser(null);
  }, []);
  useEffect(() => {
    window.addEventListener('booknest:expired', signOut);
    return () => window.removeEventListener('booknest:expired', signOut);
  }, [signOut]);

  const signIn = useCallback(async (email: string, password: string) => {
    const body = new URLSearchParams({ username: email, password });
    const result = await booknest('/auth/token', { method: 'POST', body });
    const tokens = z.object({ access_token: z.string(), refresh_token: z.string() }).parse(result);
    setSession({ access: tokens.access_token, refresh: tokens.refresh_token });
    try {
      setUser(profile.parse(await booknest('/auth/me')));
    } catch (error) {
      signOut();
      throw error;
    }
  }, [signOut]);

  const value = useMemo(() => ({ user, signIn, signOut }), [user, signIn, signOut]);
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}
