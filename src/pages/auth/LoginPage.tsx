import { Navigate, useLocation } from 'react-router';
import { useAuth } from '../../features/auth/model/auth-context';
import { Button } from '../../shared/ui/Button';

export function LoginPage() {
  const { user, signIn } = useAuth();
  const target: unknown = useLocation().state;
  const returnTo = typeof target === 'string' && /^\/(?![/\\])/.test(target) ? target : '/books';
  if (user) return <Navigate to={returnTo} replace />;

  return <main className="site-main">
    <h1 className="page-title">Вход</h1>
    <p>Войдите как учебный читатель, чтобы открыть свой список книг.</p>
    <div><Button variant="primary" onClick={signIn}>Войти как учебный читатель</Button></div>
  </main>;
}
