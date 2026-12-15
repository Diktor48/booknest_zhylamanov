import { createContext, useContext } from 'react';

export interface CurrentUser {
  readonly id: string;
  readonly name: string;
}

interface AuthValue {
  user: CurrentUser | null;
  signIn: () => void;
  signOut: () => void;
}

export const AuthContext = createContext<AuthValue | null>(null);

export function useAuth(): AuthValue {
  const value = useContext(AuthContext);
  if (!value) throw new Error('useAuth требует AuthProvider.');
  return value;
}
