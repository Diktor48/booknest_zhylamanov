import { createContext, useContext } from 'react';

export interface CurrentUser {
  readonly id: string;
  readonly name: string;
}

export const AuthContext = createContext<CurrentUser | null>(null);

export function useAuth(): CurrentUser | null {
  return useContext(AuthContext);
}
