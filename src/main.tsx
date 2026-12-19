import { StrictMode } from 'react';
import { createRoot } from 'react-dom/client';
import { BrowserRouter } from 'react-router';
import App from './app/App';
import { AuthProvider } from './features/auth/model/AuthProvider';
import { ThemeProvider } from './app/providers/ThemeProvider';
import '../styles/tokens.css';
import '../styles/base.css';
import '../styles/layout.css';
import '../styles/components.css';

const root = document.getElementById('root');
if (!root) throw new Error('Не найден корневой элемент приложения.');
createRoot(root).render(<StrictMode>
  <ThemeProvider>
    <AuthProvider><BrowserRouter><App /></BrowserRouter></AuthProvider>
  </ThemeProvider>
</StrictMode>);
