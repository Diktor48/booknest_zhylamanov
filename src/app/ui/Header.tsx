import { useAuth } from '../providers/auth-context';
import { useTheme } from '../providers/theme-context';
import { isTheme } from '../providers/theme-settings';

interface HeaderProps { wishlistCount: number }

export function Header({ wishlistCount }: HeaderProps) {
  const { theme, setTheme } = useTheme();
  const user = useAuth();

  return <header className="site-header">
    <Link className="site-logo" to="/books" aria-label="BookNest, на главную">BookNest</Link>
    <nav className="site-nav" aria-label="Основная навигация"><ul className="site-nav__list">
      <li><NavLink className="site-nav__link" to="/books" end>Каталог</NavLink></li>
      <li><NavLink className="site-nav__link" to="/books/new">Выдача книги</NavLink></li>
      <li><NavLink className="site-nav__link" to="/wishlist">Мой список ({wishlistCount})</NavLink></li>
    </ul></nav>
    <div className="site-preferences">
      {user && <span>{user.name}</span>}
      <label className="site-preferences__theme">
        Тема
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
import { Link, NavLink } from 'react-router';
