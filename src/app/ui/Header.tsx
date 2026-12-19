import { Link, NavLink } from 'react-router';
import { useAuth } from '../../features/auth/model/auth-context';
import { Button } from '../../shared/ui/Button';
import { useTheme } from '../providers/theme-context';
import { isTheme } from '../providers/theme-settings';

interface HeaderProps { wishlistCount: number }

export function Header({ wishlistCount }: HeaderProps) {
  const { theme, setTheme } = useTheme();
  const { user, signOut } = useAuth();

  return <header className="site-header">
    <Link className="site-logo" to="/books" aria-label="BookNest, на главную">BookNest</Link>
    <nav className="site-nav" aria-label="Основная навигация"><ul className="site-nav__list">
      <li><NavLink className="site-nav__link" to="/books" end>Каталог</NavLink></li>
      {user?.role === 'librarian' && <>
        <li><NavLink className="site-nav__link" to="/authors">Авторы</NavLink></li>
        <li><NavLink className="site-nav__link" to="/books/new">Добавить книгу</NavLink></li>
      </>}
      {user && <li><NavLink className="site-nav__link" to="/loans">
        {user.role === 'librarian' ? 'Все выдачи' : 'Мои выдачи'}
      </NavLink></li>}
      <li><NavLink className="site-nav__link" to="/wishlist">Мой список ({wishlistCount})</NavLink></li>
    </ul></nav>
    <div className="site-preferences">
      <div className="site-preferences__auth">
        {user ? <><span>{user.email} · {user.role}</span><Button onClick={signOut}>Выйти</Button></>
          : <NavLink className="site-nav__link" to="/login">Войти</NavLink>}
      </div>
      <label className="site-preferences__theme">
        <span>Тема</span>
        <select className="form__select" value={theme} onChange={event => {
          if (isTheme(event.target.value)) setTheme(event.target.value);
        }}>
          <option value="system">Системная</option>
          <option value="light">Светлая</option>
          <option value="dark">Тёмная</option>
        </select>
      </label>
    </div>
  </header>;
}
