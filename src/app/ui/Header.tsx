import { useAuth } from '../providers/auth-context';
import { useTheme } from '../providers/theme-context';
import { isTheme } from '../providers/theme-settings';

interface HeaderProps { wishlistCount: number; details: boolean }

export function Header({ wishlistCount, details }: HeaderProps) {
  const { theme, setTheme } = useTheme();
  const user = useAuth();

  return <header className="site-header">
    <a className="site-logo" href="index.html" aria-label="BookNest, на главную">BookNest</a>
    <nav className="site-nav" aria-label="Основная навигация"><ul className="site-nav__list">
      <li><a className="site-nav__link" href="index.html" aria-current={!details ? 'page' : undefined}>Каталог</a></li>
      <li><a className="site-nav__link" href="book.html" aria-current={details ? 'page' : undefined}>Карточка книги</a></li>
      <li><a className="site-nav__link" href="loan.html">Выдача книги</a></li>
      <li><a className="site-nav__link" href={details ? 'index.html#wishlist' : '#wishlist'}>Мой список ({wishlistCount})</a></li>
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
