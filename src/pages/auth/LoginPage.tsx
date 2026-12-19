import { Link, Navigate, useLocation } from 'react-router';
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { z } from 'zod';
import { ApiError, booknest, fieldErrors, errorMessage } from '../../api/client';
import { useAuth } from '../../features/auth/model/auth-context';
import { Button } from '../../shared/ui/Button';

const credentials = z.object({
  email: z.string().trim().pipe(z.email('Введите корректный email.')),
  password: z.string().min(1, 'Введите пароль.'),
});
const registration = credentials.extend({
  password: z.string().refine(value => Array.from(value).length >= 8 && /\p{L}/u.test(value)
    && /\p{Nd}/u.test(value) && new TextEncoder().encode(value).length <= 72,
    'Нужны буквы и цифры, минимум 8 символов и не более 72 байт.'),
});

export function LoginPage({ signup = false }: { signup?: boolean }) {
  const { user, signIn } = useAuth();
  const target: unknown = useLocation().state;
  const returnTo = typeof target === 'string' && /^\/(?![/\\])/.test(target) ? target : '/loans';
  const { register, handleSubmit, setError, formState: { errors, isSubmitting } } =
    useForm<z.infer<typeof credentials>>({ resolver: zodResolver(signup ? registration : credentials) });
  if (user) return <Navigate to={returnTo} replace />;

  const submit = handleSubmit(async values => {
    try {
      if (signup) await booknest('/auth/register', { method: 'POST', body: JSON.stringify(values) });
      await signIn(values.email, values.password);
    } catch (error) {
      const code = error instanceof ApiError ? error.status : 0;
      for (const [field, message] of fieldErrors(error)) {
        if (field === 'email' || field === 'password') setError(field, { message });
      }
      const message = code === 409 ? 'Этот email уже зарегистрирован.'
        : code === 401 ? 'Неверный email или пароль.'
        : code === 422 ? 'Проверьте email и пароль.' : errorMessage(error);
      setError('root', { message });
    }
  });

  return <main className="site-main auth-page">
    <form className="form auth-card" onSubmit={submit} noValidate aria-busy={isSubmitting}>
      <h1 className="page-title">{signup ? 'Регистрация' : 'Вход'}</h1>
      <label className="form__field"><span className="form__label">Электронная почта</span>
        <input className="form__input" type="email" autoComplete="username" {...register('email')} />
      </label>
      {errors.email && <p className="form__error" role="alert">{errors.email.message}</p>}
      <label className="form__field"><span className="form__label">Пароль</span>
        <input className="form__input" type="password" autoComplete={signup ? 'new-password' : 'current-password'}
          {...register('password')} />
      </label>
      {signup && <small>От 8 символов, включая буквы и цифры. Максимум 72 байта.</small>}
      {(errors.password || errors.root) && <p className="form__error" role="alert">
        {errors.password?.message ?? errors.root?.message}</p>}
      <Button variant="primary" type="submit" disabled={isSubmitting}>
        {isSubmitting ? 'Подождите…' : signup ? 'Зарегистрироваться' : 'Войти'}
      </Button>
      <p>{signup ? 'Уже есть аккаунт? ' : 'Впервые здесь? '}
        <Link state={returnTo} to={signup ? '/login' : '/register'}>
          {signup ? 'Войти' : 'Создать аккаунт'}
        </Link>
      </p>
    </form>
  </main>;
}
