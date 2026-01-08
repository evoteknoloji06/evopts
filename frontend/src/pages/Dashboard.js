import React, { useEffect, useState, useRef } from 'react';
import axios from 'axios';


const getBackendURL = () => {
  // Önizleme ortamında
  if (window.location.hostname.includes('emergentagent.com') || window.location.hostname.includes('preview')) {
    return window.location.origin;
  }
  // Yerel geliştirme
  if (window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1') {
    return 'http://localhost:8001';
  }
  // Fallback
  return process.env.REACT_APP_BACKEND_URL || window.location.origin;
};

const API = `${getBackendURL()}/api`;


const Dashboard = () => {
  const [detections, setDetections] = useState([]);
  const [stats, setStats] = useState({
    total_entries: 0,
    authorized_vehicles: 0,
    guests: 0,
    banned_vehicles: 0
  });
  const [isLoading, setIsLoading] = useState(true);
  const [videoError, setVideoError] = useState(false);
  const gridRef = useRef(null);
  const videoRef = useRef(null);

  useEffect(() => {
    const script = document.createElement('script');
    script.src = 'https://cdnjs.cloudflare.com/ajax/libs/Sortable/1.15.0/Sortable.min.js';
    script.onload = () => {
      if (gridRef.current && window.Sortable) {
        new window.Sortable(gridRef.current, {
          animation: 200,
          ghostClass: 'sortable-ghost',
          dragClass: 'sortable-drag',
          easing: 'cubic-bezier(1, 0, 0, 1)',
          onStart: function () {
            document.body.style.cursor = 'grabbing';
            if (gridRef.current) gridRef.current.classList.add('dragging-active');
          },
          onEnd: function () {
            document.body.style.cursor = 'default';
            if (gridRef.current) gridRef.current.classList.remove('dragging-active');
          }
        });
      }
    };
    document.body.appendChild(script);

    fetchDetections();
    fetchStats();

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
    <div className="p-6">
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

      <div className="grid grid-cols-12 gap-6">
        <div className="col-span-12 lg:col-span-9">
          <div className="flex justify-between items-center mb-4">
            <h3 data-testid="camera-monitoring-title" className="text-lg font-semibold">Kamera İzleme</h3>
            <span className="text-sm" style={{ color: '#6b7280' }}>1 / 4 Kamera</span>
          </div>
          
          <div ref={gridRef} className="grid grid-cols-1 md:grid-cols-2 gap-4 select-none" style={{ height: '500px' }}>
            <div data-testid="camera-live-feed" className="camera-box bg-black rounded-xl border relative overflow-hidden group h-full cursor-grab" style={{ borderColor: '#2d3748' }}>
              <div className="absolute top-3 left-3 flex items-center space-x-2 z-10 pointer-events-none">
                <span className="w-2 h-2 rounded-full animate-pulse" style={{ backgroundColor: '#dc2626' }}></span>
                <span className="text-xs font-bold tracking-wider" style={{ color: '#ef4444' }}>CANLI</span>
              </div>
              <div className="absolute top-3 right-3 z-10 pointer-events-none">
                <i className="fas fa-grip-vertical" style={{ color: '#6b7280' }}></i>
              </div>
              
              {!videoError ? (
                <img 
                  ref={videoRef}
                  src={`${API}/video-feed`}
                  alt="Live Camera Feed" 
                  className="w-full h-full object-cover pointer-events-none"
                  style={{ backgroundColor: '#171717' }}
                  onError={() => setVideoError(true)}
                />
              ) : (
                <div className="w-full h-full flex items-center justify-center" style={{ backgroundColor: '#171717' }}>
                  <div className="text-center">
                    <i className="fas fa-video-slash text-6xl mb-4" style={{ color: '#ef4444', opacity: 0.3 }}></i>
                    <p className="text-sm" style={{ color: '#6b7280' }}>Kamera Bağlanamadı</p>
                    <p className="text-xs mt-2" style={{ color: '#4b5563' }}>Backend çalışıyor mu kontrol edin</p>
                    <button 
                      onClick={() => setVideoError(false)}
                      className="mt-4 px-4 py-2 rounded-lg text-sm"
                      style={{ backgroundColor: '#2d3748', color: '#10b981' }}
                    >
                      Tekrar Dene
                    </button>
                  </div>
                </div>
              )}
              
              <div className="absolute bottom-0 left-0 w-full p-2 text-xs border-t flex justify-between pointer-events-none" style={{ backgroundColor: 'rgba(0, 0, 0, 0.8)', color: '#9ca3af', borderColor: '#1e252f' }}>
                <span>Webcam</span>
                <span className="font-mono">LIVE</span>
              </div>
            </div>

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

        <div className="col-span-12 lg:col-span-3 flex flex-col">
          <h3 data-testid="recent-detections-title" className="text-lg font-semibold mb-4">Son Tespitler</h3>
          <div data-testid="detections-container" className="rounded-xl border flex-1 p-4 overflow-y-auto" style={{ backgroundColor: '#151a21', borderColor: '#1e252f', maxHeight: '500px' }}>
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
                      <span className="font-bold text-lg" style={{ color: detection.status === 'authorized' ? '#10b981' : detection.status === 'banned' ? '#ef4444' : '#f59e0b' }}>
                        {detection.plate_number}
                      </span>
                      <span className="text-xs px-2 py-1 rounded" style={{ backgroundColor: detection.status === 'authorized' ? '#10b981' : detection.status === 'banned' ? '#ef4444' : '#f59e0b', color: '#000' }}>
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
                    {detection.owner_info && (
                      <div className="mt-2 text-xs p-2 rounded" style={{ backgroundColor: '#0b0e11' }}>
                        <div style={{ color: '#10b981' }}>{detection.owner_info.name}</div>
                        <div style={{ color: '#6b7280' }}>{detection.owner_info.phone}</div>
                      </div>
                    )}
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Live Ticker - Son Hareketler */}
      <div className="mt-6" style={{ width: '100%' }}>
        <div className="rounded-xl border overflow-hidden" style={{ backgroundColor: '#151a21', borderColor: '#1e252f' }}>
          <div className="px-4 py-2 border-b flex items-center" style={{ borderColor: '#1e252f', backgroundColor: '#0b0e11' }}>
            <i className="fas fa-bell text-red-500 animate-pulse mr-2"></i>
            <span className="font-bold text-sm" style={{ color: '#ef4444' }}>CANLI HAREKETLER</span>
          </div>
          <div className="ticker-container" style={{ height: '50px', overflow: 'hidden', position: 'relative' }}>
            {detections.length > 0 ? (
              <div className="ticker-wrapper">
                <div className="ticker-content">
                  {[...detections, ...detections].map((detection, index) => {
                    const date = new Date(detection.timestamp);
                    const timeStr = date.toLocaleTimeString('tr-TR', { hour: '2-digit', minute: '2-digit' });
                    const dateStr = date.toLocaleDateString('tr-TR', { day: '2-digit', month: '2-digit' });
                    const statusColor = detection.status === 'authorized' ? '#10b981' : detection.status === 'banned' ? '#ef4444' : '#f59e0b';
                    const statusText = detection.status === 'authorized' ? 'İZİNLİ' : detection.status === 'banned' ? 'YASAKLI' : 'MİSAFİR';
                    const ownerName = detection.owner_info ? detection.owner_info.name : 'Bilinmeyen';
                    
                    return (
                      <span 
                        key={`${detection.id}-${index}`}
                        className="ticker-item"
                        style={{ color: '#e2e8f0' }}
                      >
                        <span className="font-bold" style={{ color: statusColor }}>{detection.plate_number}</span>
                        <span className="mx-2">•</span>
                        <span className="font-bold" style={{ color: statusColor }}>{statusText}</span>
                        <span className="mx-2">•</span>
                        <span style={{ color: '#9ca3af' }}>{timeStr} {dateStr}</span>
                        <span className="mx-2">•</span>
                        <span>{ownerName}</span>
                        <span className="mx-4" style={{ color: '#2d3748' }}>▪</span>
                      </span>
                    );
                  })}
                </div>
              </div>
            ) : (
              <div className="flex items-center justify-center h-full" style={{ color: '#6b7280' }}>
                <i className="fas fa-info-circle mr-2"></i>
                <span className="text-sm">Henüz hareket yok - sistem tespitleri bekliyor...</span>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

export default Dashboard;
