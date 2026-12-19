import { createContext, useContext } from 'react';

export interface CurrentUser {
  readonly id: number;
  readonly email: string;
  readonly role: 'member' | 'librarian';
}

interface AuthValue {
  user: CurrentUser | null;
  signIn: (email: string, password: string) => Promise<void>;
  signOut: () => void;
}

export const AuthContext = createContext<AuthValue | null>(null);

export function useAuth(): AuthValue {
  const value = useContext(AuthContext);
  if (!value) throw new Error('useAuth требует AuthProvider.');
  return value;
}
