import React, { useEffect, useState, useRef } from 'react';
import axios from 'axios';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const Dashboard = () => {
  const [detections, setDetections] = useState([]);
  const [stats, setStats] = useState({
    total_entries: 0,
    authorized_vehicles: 98,
    guests: 24,
    banned_vehicles: 2
  });
  const [isLoading, setIsLoading] = useState(true);
  const gridRef = useRef(null);
  const videoRef = useRef(null);

  useEffect(() => {
    // Initialize Sortable.js
    const script = document.createElement('script');
    script.src = 'https://cdnjs.cloudflare.com/ajax/libs/Sortable/1.15.0/Sortable.min.js';
    script.onload = () => {
      if (gridRef.current && window.Sortable) {
        new window.Sortable(gridRef.current, {
          animation: 200,
          ghostClass: 'sortable-ghost',
          dragClass: 'sortable-drag',
          easing: 'cubic-bezier(1, 0, 0, 1)',
          onStart: function (evt) {
            document.body.style.cursor = 'grabbing';
            gridRef.current.classList.add('dragging-active');
          },
          onEnd: function (evt) {
            document.body.style.cursor = 'default';
            gridRef.current.classList.remove('dragging-active');
          }
        });
      }
    };
    document.body.appendChild(script);

    // Fetch initial data
    fetchDetections();
    fetchStats();

    // Set up polling for new detections
    const interval = setInterval(() => {
      fetchDetections();
      fetchStats();
    }, 3000);

    return () => {
      clearInterval(interval);
      if (script.parentNode) {
        document.body.removeChild(script);
      }
    };
  }, []);

  const fetchDetections = async () => {
    try {
      const response = await axios.get(`${API}/detections?limit=20`);
      setDetections(response.data);
      setIsLoading(false);
    } catch (error) {
      console.error('Error fetching detections:', error);
      setIsLoading(false);
    }
  };

  const fetchStats = async () => {
    try {
      const response = await axios.get(`${API}/stats`);
      setStats(response.data);
    } catch (error) {
      console.error('Error fetching stats:', error);
    }
  };

  const formatDate = (timestamp) => {
    const date = new Date(timestamp);
    return date.toLocaleString('tr-TR', {
      hour: '2-digit',
      minute: '2-digit',
      second: '2-digit'
    });
  };

  return (
    <div className="flex h-screen overflow-hidden" style={{ backgroundColor: '#0b0e11', color: '#e2e8f0' }}>
      {/* Sidebar */}
      <aside className="w-64 flex flex-col border-r" style={{ backgroundColor: '#151a21', borderColor: '#1e252f' }}>
        <div className="p-6">
          <h1 className="text-2xl font-bold" style={{ color: '#10b981' }}>Evo Teknoloji</h1>
          <p className="text-xs mt-1" style={{ color: '#9ca3af' }}>Plaka Tanıma Sistemi</p>
        </div>
        <nav className="flex-1 px-4 space-y-2 mt-2 overflow-y-auto">
          <a href="#" data-testid="nav-home" className="flex items-center space-x-3 px-4 py-3 rounded-lg border" style={{ backgroundColor: 'rgba(16, 185, 129, 0.1)', color: '#10b981', borderColor: 'rgba(16, 185, 129, 0.2)' }}>
            <i className="fas fa-home"></i>
            <span className="font-medium">Ana Ekran</span>
          </a>
          <a href="#" data-testid="nav-site" className="flex items-center space-x-3 px-4 py-3 rounded-lg transition" style={{ color: '#9ca3af' }}>
            <i className="fas fa-city"></i>
            <span>Site Tanımlama</span>
          </a>
          <a href="#" data-testid="nav-plates" className="flex items-center space-x-3 px-4 py-3 rounded-lg transition" style={{ color: '#9ca3af' }}>
            <i className="fas fa-file-alt"></i>
            <span>Plaka Yönetimi</span>
          </a>
          <a href="#" data-testid="nav-cameras" className="flex items-center space-x-3 px-4 py-3 rounded-lg transition" style={{ color: '#9ca3af' }}>
            <i className="fas fa-camera"></i>
            <span>Kamera Yönetimi</span>
          </a>
          <a href="#" data-testid="nav-doors" className="flex items-center space-x-3 px-4 py-3 rounded-lg transition" style={{ color: '#9ca3af' }}>
            <i className="fas fa-door-open"></i>
            <span>Kapı Yönetimi</span>
          </a>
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

        {/* Dashboard Content */}
        <div className="flex-1 overflow-y-auto p-6">
          {/* Statistics Cards */}
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
            <div data-testid="stat-total" className="p-5 rounded-xl border flex justify-between items-center" style={{ backgroundColor: '#151a21', borderColor: '#1e252f' }}>
              <div>
                <p className="text-sm mb-1" style={{ color: '#9ca3af' }}>Toplam Giriş</p>
                <h3 className="text-2xl font-bold text-white">{stats.total_entries}</h3>
              </div>
              <div className="w-12 h-12 rounded-lg flex items-center justify-center" style={{ backgroundColor: '#1e252f', color: '#3b82f6' }}>
                <i className="fas fa-wave-square text-xl"></i>
              </div>
            </div>
            <div data-testid="stat-authorized" className="p-5 rounded-xl border flex justify-between items-center" style={{ backgroundColor: '#151a21', borderColor: '#1e252f' }}>
              <div>
                <p className="text-sm mb-1" style={{ color: '#9ca3af' }}>İzinli Araçlar</p>
                <h3 className="text-2xl font-bold" style={{ color: '#10b981' }}>{stats.authorized_vehicles}</h3>
              </div>
              <div className="w-12 h-12 rounded-lg flex items-center justify-center" style={{ backgroundColor: '#1e252f', color: '#10b981' }}>
                <i className="fas fa-car text-xl"></i>
              </div>
            </div>
            <div data-testid="stat-guests" className="p-5 rounded-xl border flex justify-between items-center" style={{ backgroundColor: '#151a21', borderColor: '#1e252f' }}>
              <div>
                <p className="text-sm mb-1" style={{ color: '#9ca3af' }}>Misafirler</p>
                <h3 className="text-2xl font-bold" style={{ color: '#f59e0b' }}>{stats.guests}</h3>
              </div>
              <div className="w-12 h-12 rounded-lg flex items-center justify-center" style={{ backgroundColor: '#1e252f', color: '#f59e0b' }}>
                <i className="fas fa-user-friends text-xl"></i>
              </div>
            </div>
            <div data-testid="stat-banned" className="p-5 rounded-xl border flex justify-between items-center" style={{ backgroundColor: '#151a21', borderColor: '#1e252f' }}>
              <div>
                <p className="text-sm mb-1" style={{ color: '#9ca3af' }}>Yasaklı Araçlar</p>
                <h3 className="text-2xl font-bold" style={{ color: '#ef4444' }}>{stats.banned_vehicles}</h3>
              </div>
              <div className="w-12 h-12 rounded-lg flex items-center justify-center" style={{ backgroundColor: '#1e252f', color: '#ef4444' }}>
                <i className="fas fa-exclamation-triangle text-xl"></i>
              </div>
            </div>
          </div>

          {/* Camera Grid and Recent Detections */}
          <div className="grid grid-cols-12 gap-6">
            {/* Camera Grid */}
            <div className="col-span-12 lg:col-span-9">
              <div className="flex justify-between items-center mb-4">
                <h3 data-testid="camera-monitoring-title" className="text-lg font-semibold">Kamera İzleme</h3>
                <span className="text-sm" style={{ color: '#6b7280' }}>1 / 4 Kamera</span>
              </div>
              
              <div ref={gridRef} className="grid grid-cols-1 md:grid-cols-2 gap-4 select-none" style={{ height: '500px' }}>
                {/* Live Camera Feed */}
                <div data-testid="camera-live-feed" className="camera-box bg-black rounded-xl border relative overflow-hidden group h-full cursor-grab" style={{ borderColor: '#2d3748' }}>
                  <div className="absolute top-3 left-3 flex items-center space-x-2 z-10 pointer-events-none">
                    <span className="w-2 h-2 rounded-full animate-pulse" style={{ backgroundColor: '#dc2626' }}></span>
                    <span className="text-xs font-bold tracking-wider" style={{ color: '#ef4444' }}>CANLI</span>
                  </div>
                  <div className="absolute top-3 right-3 z-10 pointer-events-none">
                    <i className="fas fa-grip-vertical" style={{ color: '#6b7280' }}></i>
                  </div>
                  <img 
                    ref={videoRef}
                    src={`${API}/video-feed`} 
                    alt="Live Camera Feed" 
                    className="w-full h-full object-cover pointer-events-none"
                    style={{ backgroundColor: '#171717' }}
                  />
                  <div className="absolute bottom-0 left-0 w-full p-2 text-xs border-t flex justify-between pointer-events-none" style={{ backgroundColor: 'rgba(0, 0, 0, 0.8)', color: '#9ca3af', borderColor: '#1e252f' }}>
                    <span>Webcam</span>
                    <span className="font-mono">LIVE</span>
                  </div>
                </div>

                {/* Empty Camera Slots */}
                {[2, 3, 4].map((slot) => (
                  <div key={slot} data-testid={`camera-slot-${slot}`} className="camera-box rounded-xl border border-dashed flex flex-col items-center justify-center h-full cursor-grab" style={{ backgroundColor: '#151a21', borderColor: '#2d3748', color: '#6b7280' }}>
                    <div className="absolute top-3 right-3 pointer-events-none">
                      <i className="fas fa-grip-vertical" style={{ color: '#4b5563' }}></i>
                    </div>
                    <i className="fas fa-camera text-3xl mb-2 pointer-events-none"></i>
                    <span className="text-sm pointer-events-none">Kamera Eklenmedi</span>
                    <span className="text-xs mt-1 pointer-events-none" style={{ color: '#4b5563' }}>Slot {slot}</span>
                  </div>
                ))}
              </div>
            </div>

            {/* Recent Detections */}
            <div className="col-span-12 lg:col-span-3 flex flex-col">
              <h3 data-testid="recent-detections-title" className="text-lg font-semibold mb-4">Son Tespitler</h3>
              <div data-testid="detections-container" className="rounded-xl border flex-1 p-4 overflow-y-auto" style={{ backgroundColor: '#151a21', borderColor: '#1e252f' }}>
                {isLoading ? (
                  <div className="flex flex-col items-center justify-center h-full text-center">
                    <div className="opacity-50 mb-3">
                      <i className="fas fa-spinner fa-spin text-4xl" style={{ color: '#2d3748' }}></i>
                    </div>
                    <p className="text-sm" style={{ color: '#6b7280' }}>Yükleniyor...</p>
                  </div>
                ) : detections.length === 0 ? (
                  <div className="flex flex-col items-center justify-center h-full text-center">
                    <div className="opacity-50 mb-3">
                      <i className="fas fa-list-ul text-4xl" style={{ color: '#2d3748' }}></i>
                    </div>
                    <p className="text-sm" style={{ color: '#6b7280' }}>Henüz tespit yok</p>
                  </div>
                ) : (
                  <div className="space-y-3">
                    {detections.map((detection, index) => (
                      <div 
                        key={detection.id || index} 
                        data-testid={`detection-item-${index}`}
                        className="detection-item p-3 rounded-lg border cursor-pointer" 
                        style={{ backgroundColor: '#1e252f', borderColor: '#2d3748' }}
                      >
                        <div className="flex items-center justify-between mb-2">
                          <span className="font-bold text-lg" style={{ color: '#10b981' }}>
                            {detection.plate_number}
                          </span>
                          <span className="text-xs px-2 py-1 rounded" style={{ backgroundColor: '#10b981', color: '#000' }}>
                            {Math.round(detection.confidence * 100)}%
                          </span>
                        </div>
                        <div className="flex items-center justify-between text-xs" style={{ color: '#9ca3af' }}>
                          <span>
                            <i className="fas fa-clock mr-1"></i>
                            {formatDate(detection.timestamp)}
                          </span>
                        </div>
                        <div className="mt-1 text-xs" style={{ color: '#6b7280' }}>
                          <i className="fas fa-video mr-1"></i>
                          {detection.camera_name}
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            </div>
          </div>
        </div>
      </main>

      {/* Font Awesome */}
      <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css" />
    </div>
  );
};

export default Dashboard;
