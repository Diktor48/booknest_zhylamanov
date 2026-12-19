import { Outlet } from 'react-router';
import { Footer } from './Footer';
import { Header } from './Header';

interface LayoutProps {
  wishlistCount: number;
  storageError: string;
}

export function Layout({ wishlistCount, storageError }: LayoutProps) {
  return <div className="page">
    <Header wishlistCount={wishlistCount} />
    {storageError && <p className="storage-notice" role="status">{storageError}</p>}
    <Outlet />
    <Footer />
  </div>;
}
