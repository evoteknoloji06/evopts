import React, { useState, useEffect } from 'react';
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


const DoorManagement = () => {
  const [doors, setDoors] = useState([]);
  const [showModal, setShowModal] = useState(false);
  const [formData, setFormData] = useState({
    name: '',
    ip_address: '',
    endpoint: ''
  });

  useEffect(() => {
    fetchDoors();
  }, []);

  const fetchDoors = async () => {
    try {
      const res = await axios.get(`${API}/doors`);
      setDoors(res.data);
    } catch (err) {
      console.error(err);
    }
  };

  const handleSubmit = async () => {
    if (!formData.name || !formData.ip_address || !formData.endpoint) return;
    try {
      await axios.post(`${API}/doors`, formData);
      setShowModal(false);
      fetchDoors();
      resetForm();
    } catch (err) {
      console.error(err);
    }
  };

  const handleDelete = async (id) => {
    if (!window.confirm('Silmek istediğinizden emin misiniz?')) return;
    try {
      await axios.delete(`${API}/doors/${id}`);
      fetchDoors();
    } catch (err) {
      console.error(err);
    }
  };

  const resetForm = () => {
    setFormData({
      name: '',
      ip_address: '',
      endpoint: ''
    });
  };

  return (
    <div className="p-6">
      <div className="flex justify-between items-center mb-6">
        <h2 className="text-2xl font-bold" style={{ color: '#10b981' }}>Kapı Yönetimi</h2>
        <button
          onClick={() => setShowModal(true)}
          className="px-6 py-2 rounded-lg font-medium"
          style={{ backgroundColor: '#10b981', color: '#000' }}
        >
          <i className="fas fa-plus mr-2"></i>Yeni Kapı
        </button>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {doors.map(door => (
          <div key={door.id} className="p-4 rounded-lg border" style={{ backgroundColor: '#151a21', borderColor: '#1e252f' }}>
            <div className="flex justify-between items-start mb-3">
              <div>
                <h4 className="font-bold text-lg">{door.name}</h4>
                <p className="text-sm" style={{ color: '#9ca3af' }}>
                  <i className="fas fa-network-wired mr-2"></i>{door.ip_address}
                </p>
                <p className="text-sm" style={{ color: '#9ca3af' }}>
                  <i className="fas fa-link mr-2"></i>{door.endpoint}
                </p>
              </div>
              <button onClick={() => handleDelete(door.id)} className="text-red-500 hover:text-red-400">
                <i className="fas fa-trash"></i>
              </button>
            </div>
          </div>
        ))}
      </div>

      {showModal && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="p-6 rounded-xl w-[500px]" style={{ backgroundColor: '#151a21' }}>
            <h3 className="text-lg font-bold mb-4">Yeni Kapı Cihazı Ekle</h3>
            
            <div className="space-y-3">
              <input 
                type="text" 
                placeholder="Kapı Adı (ör: Ana Giriş)" 
                value={formData.name} 
                onChange={(e) => setFormData({...formData, name: e.target.value})} 
                className="w-full px-4 py-2 rounded-lg border" 
                style={{ backgroundColor: '#1e252f', borderColor: '#2d3748', color: '#e2e8f0' }} 
              />
              
              <input 
                type="text" 
                placeholder="IP Adresi (ör: 192.168.1.100)" 
                value={formData.ip_address} 
                onChange={(e) => setFormData({...formData, ip_address: e.target.value})} 
                className="w-full px-4 py-2 rounded-lg border" 
                style={{ backgroundColor: '#1e252f', borderColor: '#2d3748', color: '#e2e8f0' }} 
              />

              <input 
                type="text" 
                placeholder="API Endpoint (ör: /api/door/open)" 
                value={formData.endpoint} 
                onChange={(e) => setFormData({...formData, endpoint: e.target.value})} 
                className="w-full px-4 py-2 rounded-lg border" 
                style={{ backgroundColor: '#1e252f', borderColor: '#2d3748', color: '#e2e8f0' }} 
              />
            </div>

            <div className="flex gap-3 mt-6">
              <button 
                onClick={handleSubmit} 
                className="flex-1 px-4 py-2 rounded-lg" 
                style={{ backgroundColor: '#10b981', color: '#000' }}
              >
                Kaydet
              </button>
              <button 
                onClick={() => { setShowModal(false); resetForm(); }} 
                className="flex-1 px-4 py-2 rounded-lg" 
                style={{ backgroundColor: '#2d3748', color: '#e2e8f0' }}
              >
                İptal
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default DoorManagement;
