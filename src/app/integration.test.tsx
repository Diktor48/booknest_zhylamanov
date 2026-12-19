// @vitest-environment jsdom
import '@testing-library/jest-dom/vitest';
import { afterEach, expect, it, vi } from 'vitest';
import { cleanup, render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { MemoryRouter, Route, Routes } from 'react-router';
import { LoginPage } from '../pages/auth/LoginPage';
import { AuthProvider } from '../features/auth/model/AuthProvider';
import { CatalogPage } from '../pages/catalog/CatalogPage';
import { booknest, setSession } from '../api/client';
import { RequireAuth } from './ui/RequireAuth';

afterEach(() => {
  cleanup();
  setSession(null);
  vi.unstubAllGlobals();
});

it('rejects a weak password without sending credentials', async () => {
  const user = userEvent.setup();
  const net = vi.fn();
  vi.stubGlobal('fetch', net);
  render(<MemoryRouter><AuthProvider><LoginPage signup /></AuthProvider></MemoryRouter>);
  await user.type(screen.getByRole('textbox', { name: 'Электронная почта' }), 'user@example.org');
  await user.type(screen.getByLabelText('Пароль'), 'abc');
  await user.click(screen.getByRole('button', { name: 'Зарегистрироваться' }));
  expect(await screen.findByRole('alert')).toHaveTextContent('Нужны буквы и цифры');
  expect(net).not.toHaveBeenCalled();
});

it('returns to a protected page after login and profile loading', async () => {
  const user = userEvent.setup();
  const net = vi.fn()
    .mockResolvedValueOnce(Response.json({ access_token: 'first', refresh_token: 'second' }))
    .mockResolvedValueOnce(Response.json({ id: 1, role: 'member', email: 'user@example.org' }));
  vi.stubGlobal('fetch', net);
  render(<MemoryRouter initialEntries={['/wishlist']}><AuthProvider><Routes>
    <Route path="/login" element={<LoginPage />} />
    <Route element={<RequireAuth />}><Route path="/wishlist" element={<h1>Мой список</h1>} /></Route>
  </Routes></AuthProvider></MemoryRouter>);
  await user.type(await screen.findByLabelText('Электронная почта'), 'user@example.org');
  await user.type(screen.getByLabelText('Пароль'), 'password1');
  await user.click(screen.getByRole('button', { name: 'Войти' }));
  expect(await screen.findByRole('heading', { name: 'Мой список' })).toBeVisible();
  expect(net).toHaveBeenCalledTimes(2);
});

it('retries a failed catalog request and renders book titles as text', async () => {
  const user = userEvent.setup();
  const title = '<strong>Книга</strong>';
  const net = vi.fn().mockRejectedValueOnce(new TypeError('offline'))
    .mockResolvedValueOnce(Response.json({ total: 1, items: [{
      id: 42, title, author_id: 1, author_name: 'Wells', year: null, rating: null, isbn: '9780142437230',
      available: true, enabled: true, genre: 'classic', genres: ['classic'], description: null,
    }] }));
  vi.stubGlobal('fetch', net);
  render(<MemoryRouter><CatalogPage wishlist={[]} onToggle={vi.fn()} /></MemoryRouter>);
  expect(await screen.findByRole('alert')).toHaveTextContent('Сервер BookNest недоступен');
  await user.click(screen.getByRole('button', { name: 'Повторить' }));
  const link = await screen.findByRole('link', { name: title });
  expect(link).toHaveAttribute('href', '/books/42');
  expect(link.children).toHaveLength(0);
});

it('shares a single refresh between simultaneous requests and retries once', async () => {
  setSession({ access: 'expired', refresh: 'valid' });
  let refreshes = 0;
  const net = vi.fn(async (url: URL, options: RequestInit) => {
    if (url.pathname === '/auth/refresh') {
      refreshes++;
      return Response.json({ access_token: 'fresh' });
    }
    const updated = new Headers(options.headers).get('Authorization') === 'Bearer fresh';
    return Response.json({}, { status: updated ? 200 : 401 });
  });
  vi.stubGlobal('fetch', net);
  await Promise.all([booknest('/auth/me'), booknest('/api/v1/loans')]);
  expect(refreshes).toBe(1);
  expect(net).toHaveBeenCalledTimes(5);
});

it('stops on a rejected refresh and never forwards a token off-site', async () => {
  const net = vi.fn(async () => Response.json({}, { status: 401 }));
  vi.stubGlobal('fetch', net);
  setSession({ access: 'expired', refresh: 'invalid' });
  await expect(booknest('https://invalid.example/api/v1/books')).rejects.toThrow();
  expect(net).not.toHaveBeenCalled();
  await expect(booknest('/auth/me')).rejects.toMatchObject({ status: 401 });
  expect(net).toHaveBeenCalledTimes(2);
});
