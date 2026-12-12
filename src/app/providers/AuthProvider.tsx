import type { ReactNode } from 'react';
import { AuthContext, type CurrentUser } from './auth-context';

const demoUser: CurrentUser = { id: 'demo-reader', name: 'Учебный читатель' };

export function AuthProvider({ children }: { children: ReactNode }) {
  return <AuthContext.Provider value={demoUser}>{children}</AuthContext.Provider>;
}
