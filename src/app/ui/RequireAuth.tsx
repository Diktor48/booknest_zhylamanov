import { Navigate, Outlet, useLocation } from 'react-router';
import { useAuth } from '../../features/auth/model/auth-context';

export function RequireAuth() {
  const { user } = useAuth();
  const { pathname, search, hash } = useLocation();
  return user ? <Outlet /> : <Navigate to="/login" replace state={pathname + search + hash} />;
}
