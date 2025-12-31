import { Link, useLocation } from 'react-router-dom';
import { ReactNode } from 'react';

interface LayoutProps {
  children: ReactNode;
}

export default function Layout({ children }: LayoutProps) {
  const location = useLocation();
  
  const isActive = (path: string) => {
    if (path === '/') return location.pathname === '/';
    return location.pathname.startsWith(path);
  };
  
  return (
    <>
      <nav className="nav">
        <div className="nav-content">
          <Link to="/" className="nav-logo">
            LenderMatch
          </Link>
          <div className="nav-links">
            <Link 
              to="/" 
              className={`nav-link ${isActive('/') && location.pathname === '/' ? 'active' : ''}`}
            >
              Home
            </Link>
            <Link 
              to="/applications" 
              className={`nav-link ${isActive('/applications') ? 'active' : ''}`}
            >
              Applications
            </Link>
            <Link 
              to="/lenders" 
              className={`nav-link ${isActive('/lenders') ? 'active' : ''}`}
            >
              Lenders
            </Link>
          </div>
        </div>
      </nav>
      <main className="page">
        <div className="container">
          {children}
        </div>
      </main>
    </>
  );
}
