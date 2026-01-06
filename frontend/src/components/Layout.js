import React from 'react';
import { useNavigate, useLocation } from 'react-router-dom';

const Layout = ({ children }) => {
  const navigate = useNavigate();
  const location = useLocation();

  const isActive = (path) => location.pathname === path;

  return (
    <div className="flex h-screen overflow-hidden" style={{ backgroundColor: '#0b0e11', color: '#e2e8f0' }}>
      {/* Sidebar */}
      <aside className="w-64 flex flex-col border-r" style={{ backgroundColor: '#151a21', borderColor: '#1e252f' }}>
        <div className="p-6">
          <h1 className="text-2xl font-bold" style={{ color: '#10b981' }}>Evo Teknoloji</h1>
          <p className="text-xs mt-1" style={{ color: '#9ca3af' }}>Plaka Tanıma Sistemi</p>
        </div>
        <nav className="flex-1 px-4 space-y-2 mt-2 overflow-y-auto">
          <button
            onClick={() => navigate('/')}
            data-testid="nav-home"
            className={`w-full flex items-center space-x-3 px-4 py-3 rounded-lg border transition ${isActive('/') ? 'bg-opacity-10' : ''}`}
            style={isActive('/') ? { backgroundColor: 'rgba(16, 185, 129, 0.1)', color: '#10b981', borderColor: 'rgba(16, 185, 129, 0.2)' } : { color: '#9ca3af', borderColor: 'transparent' }}
          >
            <i className="fas fa-home"></i>
            <span className="font-medium">Ana Ekran</span>
          </button>
          <button
            onClick={() => navigate('/sites')}
            data-testid="nav-site"
            className={`w-full flex items-center space-x-3 px-4 py-3 rounded-lg transition ${isActive('/sites') ? 'bg-opacity-10' : ''}`}
            style={isActive('/sites') ? { backgroundColor: 'rgba(16, 185, 129, 0.1)', color: '#10b981', borderColor: 'rgba(16, 185, 129, 0.2)' } : { color: '#9ca3af' }}
          >
            <i className="fas fa-city"></i>
            <span>Site Tanımlama</span>
          </button>
          <button
            onClick={() => navigate('/plates')}
            data-testid="nav-plates"
            className={`w-full flex items-center space-x-3 px-4 py-3 rounded-lg transition ${isActive('/plates') ? 'bg-opacity-10' : ''}`}
            style={isActive('/plates') ? { backgroundColor: 'rgba(16, 185, 129, 0.1)', color: '#10b981', borderColor: 'rgba(16, 185, 129, 0.2)' } : { color: '#9ca3af' }}
          >
            <i className="fas fa-file-alt"></i>
            <span>Plaka Yönetimi</span>
          </button>
          <button
            onClick={() => navigate('/cameras')}
            data-testid="nav-cameras"
            className={`w-full flex items-center space-x-3 px-4 py-3 rounded-lg transition ${isActive('/cameras') ? 'bg-opacity-10' : ''}`}
            style={isActive('/cameras') ? { backgroundColor: 'rgba(16, 185, 129, 0.1)', color: '#10b981', borderColor: 'rgba(16, 185, 129, 0.2)' } : { color: '#9ca3af' }}
          >
            <i className="fas fa-camera"></i>
            <span>Kamera Yönetimi</span>
          </button>
          <button
            onClick={() => navigate('/doors')}
            data-testid="nav-doors"
            className={`w-full flex items-center space-x-3 px-4 py-3 rounded-lg transition ${isActive('/doors') ? 'bg-opacity-10' : ''}`}
            style={isActive('/doors') ? { backgroundColor: 'rgba(16, 185, 129, 0.1)', color: '#10b981', borderColor: 'rgba(16, 185, 129, 0.2)' } : { color: '#9ca3af' }}
          >
            <i className="fas fa-door-open"></i>
            <span>Kapı Yönetimi</span>
          </button>
        </nav>
        <div className="p-4 border-t" style={{ borderColor: '#1e252f' }}>
          <div className="flex items-center space-x-2">
            <span className="w-3 h-3 rounded-full animate-pulse" style={{ backgroundColor: '#10b981' }}></span>
            <span className="text-sm" style={{ color: '#d1d5db' }}>Sistem Aktif</span>
          </div>
        </div>
      </aside>

      {/* Main Content */}
      <main className="flex-1 flex flex-col overflow-hidden">
        {/* Header */}
        <header className="h-16 border-b flex items-center px-8 justify-between" style={{ backgroundColor: '#151a21', borderColor: '#1e252f' }}>
          <h2 data-testid="header-title" className="text-lg font-semibold" style={{ color: '#e5e7eb' }}>Plaka Tanıma İzleme Sistemi</h2>
          <div className="flex space-x-4" style={{ color: '#9ca3af' }}>
            <i className="fas fa-bell cursor-pointer hover:text-white" data-testid="bell-icon"></i>
            <i className="fas fa-user-circle cursor-pointer hover:text-white" data-testid="user-icon"></i>
          </div>
        </header>

        {/* Page Content */}
        <div className="flex-1 overflow-y-auto">
          {children}
        </div>
      </main>

      {/* Font Awesome */}
      <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css" />
    </div>
  );
};

export default Layout;
